"""Extra tools: reference/backdrop images, textured image cards, magnets (sculpt figures/props), wave deformers,
strand hair, cloth / bullet simulation runners."""
import math
import os

import poser

import api_scene
from api_util import ToolError, scene, find_actor, find_figure, rnd, find_parm, resolve_path


def _set(actor, parm, value):
    p = actor.Parameter(parm)
    if p is None:
        return False
    p.SetValue(float(value))
    return True


def _new_names(before):
    return [a.Name() for a in scene().Actors() if a.Name() not in before]


# ---------------------------------------------------------------------------------------------
# reference / backdrop images
# ---------------------------------------------------------------------------------------------

_BG = None

def background_image(path=None, color=None, clear=False):
    """Set (or clear) the scene background image shown behind the viewport/render, e.g. a reference picture to
    line a camera up against.  color: [r,g,b] 0-1 background colour."""
    global _BG
    sc = scene()
    if clear:
        sc.SetBackgroundImage("")
        _BG = None
    elif path:
        p = resolve_path(path)
        if not os.path.exists(p):
            raise ToolError("no such image: %s" % p)
        sc.SetBackgroundImage(p)
        _BG = p
    if color is not None:
        sc.SetBackgroundColor(*[float(c) for c in color[:3]])
    sc.DrawAll()
    return {"background_image": sc.BackgroundImage() or _BG, "background_color": rnd(list(sc.BackgroundColor()), 3)}


def _image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        pass
    import struct
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        f.seek(0)
        data = f.read()
    i = 2
    while i < len(data):                       # JPEG SOFn scan
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    raise ToolError("cannot read image size of %s" % path)


def image_card(path, name="ImageCard", height=1.0, translate=None, rotate=None, emissive=True, strength=1.0,
               double_sided=True):
    """Create a flat card textured with an image, sized to the image's aspect ratio (height in PNU, standing in
    the XY plane facing +Z).  emissive=True makes it self-lit (an exact backdrop / matte painting / screen);
    otherwise it is a diffuse card."""
    p = resolve_path(path)
    if not os.path.exists(p):
        raise ToolError("no such image: %s" % p)
    w, h = _image_size(p)
    hh = float(height)
    ww = hh * w / float(h)
    verts = [[-ww / 2, 0, 0], [ww / 2, 0, 0], [ww / 2, hh, 0], [-ww / 2, hh, 0]]
    faces = [[0, 1, 2, 3]]
    if double_sided:
        faces.append([3, 2, 1, 0])
    uvs = [[0, 0], [1, 0], [1, 1], [0, 1]]
    import api_mesh
    import api_materials
    res = api_mesh.mesh_create(name=name, vertices=verts, faces=faces, uvs=uvs, materials=["Card"],
                               face_materials=[0] * len(faces), translate=translate, rotate=rotate, smooth=False)
    nm = res.get("name", name) if isinstance(res, dict) else name
    if emissive:
        api_materials.material_set(target=nm, color=[0, 0, 0], diffuse=0.0, specular=0.0, roughness=1.0,
                                   emission_texture=p, emission_strength=float(strength), emission_color=[1, 1, 1])
    else:
        api_materials.material_set(target=nm, texture=p, specular=0.0, roughness=0.8)
    return {"name": nm, "width": rnd(ww, 4), "height": rnd(hh, 4), "image_px": [w, h]}


# ---------------------------------------------------------------------------------------------
# deformers: magnets & waves
# ---------------------------------------------------------------------------------------------

def magnet_create(target, figure=None, base=None, zone_radius=None, move=None, scale=None, rotate=None,
                  affect=None, name=None):
    """Sculpt a figure part or prop with a Poser magnet.

    target: actor (body part / prop) the magnet is created on.  base: [x,y,z] world position of the magnet base &
    zone (defaults to the target's centre).  zone_radius: falloff radius (PNU).  move: [dx,dy,dz] magnet
    translation (pulls geometry in the zone);  scale: uniform or [sx,sy,sz] magnet scale (inflates/deflates);
    rotate: [rx,ry,rz] degrees.  affect: extra actor names (same figure) the magnet should also deform.
    Returns the created magnet / base / zone actor names (use actor_set / actor_delete on them later)."""
    sc = scene()
    a = find_actor(target, figure)
    before = {x.Name() for x in sc.Actors()}
    sc.SelectActor(a)
    mag = sc.CreateMagnet()
    new = _new_names(before)
    if mag is None:
        raise ToolError("CreateMagnet failed on %s" % a.Name())
    magn = mag.Name()
    base_a = next((sc.Actor(n) for n in new if "base" in n.lower()), None)
    zone_a = next((sc.Actor(n) for n in new if "zone" in n.lower()), None)
    if base is None:
        b = api_scene._bounds(a)
        if b:
            base = b["center"]
    if base is not None:
        for act in (mag, base_a, zone_a):
            if act is None:
                continue
            # magnet parts may be parented; set world translation via their own trans parms
            for k, ax in enumerate(("xTran", "yTran", "zTran")):
                _set(act, ax, base[k])
    if zone_a is not None and zone_radius is not None:
        # default zone is ~unit sized relative to its geometry; scale uniformly
        g = zone_a.Geometry()
        r0 = 0.1
        if g is not None and g.NumVertices():
            ys = [v.Y() for v in g.Vertices()]
            r0 = max(1e-6, (max(ys) - min(ys)) / 2)
        _set(zone_a, "scale", float(zone_radius) / r0)
    if move is not None:
        for k, ax in enumerate(("xTran", "yTran", "zTran")):
            p = mag.Parameter(ax)
            if p is not None:
                p.SetValue(p.Value() + float(move[k]))
    if scale is not None:
        if isinstance(scale, (int, float)):
            _set(mag, "scale", scale)
        else:
            for k, ax in enumerate(("xScale", "yScale", "zScale")):
                _set(mag, ax, scale[k])
    if rotate is not None:
        for k, ax in enumerate(("xRotate", "yRotate", "zRotate")):
            _set(mag, ax, rotate[k])
    if affect:
        objs = [find_actor(n, figure) for n in affect]
        try:
            mag.SetMagnetAffectedObjects([a] + objs)
        except Exception as e:
            raise ToolError("SetMagnetAffectedObjects: %s" % e)
    if name:
        mag.SetName(name)
        magn = mag.Name()
    sc.DrawAll()
    return {"magnet": magn, "base": base_a.Name() if base_a else None, "zone": zone_a.Name() if zone_a else None,
            "created": _new_names(before)}


def wave_create(target, figure=None, amplitude=None, wavelength=None, phase=None, name=None):
    """Add a Poser wave deformer to an actor (ripples / water / flags).  Parameter values are set when given;
    animate `phase` with keyframes_set for motion.  Returns created actor names and the wave's parameters."""
    sc = scene()
    a = find_actor(target, figure)
    before = {x.Name() for x in sc.Actors()}
    sc.SelectActor(a)
    w = sc.CreateWave()
    if w is None:
        raise ToolError("CreateWave failed on %s" % a.Name())
    vals = {"Amplitude": amplitude, "Wavelength": wavelength, "Phase": phase}
    for p in w.Parameters():
        for k, v in vals.items():
            if v is not None and k.lower() in p.Name().lower():
                p.SetValue(float(v))
    if name:
        w.SetName(name)
    sc.DrawAll()
    return {"wave": w.Name(), "created": _new_names(before),
            "parameters": {p.Name(): rnd(p.Value(), 4) for p in w.Parameters()}}


# ---------------------------------------------------------------------------------------------
# strand hair
# ---------------------------------------------------------------------------------------------

_HAIR_SETTERS = {
    "length_min": "SetLengthMin", "length_max": "SetLengthMax", "density": "SetDensity",
    "root_width": "SetRootWidth", "tip_width": "SetTipWidth", "verts_per_hair": "SetNumbVertsPerHair",
    "pull_back": "SetPullBack", "pull_down": "SetPullDown", "pull_left": "SetPullLeft",
    "clumpiness": "SetClumpiness", "kink_strength": "SetKinkStrength", "kink_scale": "SetKinkScale",
    "kink_delay": "SetKinkDelay", "gravity": "SetGravity", "bend_resistance": "SetBendResistance",
    "root_stiffness": "SetRootStiffness", "spring_strength": "SetSpringStrength", "air_damping": "SetAirDamping",
    "position_force": "SetPositionForce", "collisions": "SetCollisionsOn",
}
_HAIR_GETTERS = {k: v[3:] for k, v in _HAIR_SETTERS.items()}
_HAIR_GETTERS["verts_per_hair"] = "NumbVertsPerHair"
_HAIR_GETTERS["collisions"] = "CollisionsOn"


def _hair_info(g):
    out = {"name": g.Name()}
    for k, getter in _HAIR_GETTERS.items():
        try:
            out[k] = rnd(getattr(g, getter)(), 5)
        except Exception:
            pass
    try:
        hp = g.HairProp()
        out["hair_prop"] = hp.Name() if hp else None
    except Exception:
        pass
    return out


def hair_grow(target, name="Hair", figure=None, color=None, tip_color=None, simulate_frames=0, **settings):
    """Grow Poser strand (dynamic) hair from a PROP (e.g. a skull-cap made with mesh_primitive kind='sphere'
    and parented to the head).  Growing on figure body parts directly can crash Poser, so this is prop-only.

    settings (PNU / Poser units): length_min, length_max, density (hairs per unit area, e.g. 20000-200000),
    root_width, tip_width (pixels), verts_per_hair, pull_back, pull_down, pull_left, clumpiness,
    kink_strength, kink_scale, kink_delay, gravity, bend_resistance, root_stiffness, spring_strength,
    air_damping, position_force, collisions (bool).
    color / tip_color: [r,g,b] for a Cycles hair shader (root->tip).  simulate_frames>0 runs the dynamics."""
    sc = scene()
    a = find_actor(target, figure)
    if a.IsBodyPart():
        raise ToolError("hair_grow needs a prop growth surface (create a cap prop and parent it to the head)")
    unknown = [k for k in settings if k not in _HAIR_SETTERS]
    if unknown:
        raise ToolError("unknown hair settings %s; valid: %s" % (unknown, sorted(_HAIR_SETTERS)))
    before = {x.Name() for x in sc.Actors()}
    sc.SelectActor(a)
    g = a.CreateHairGroup(name)
    for k, v in settings.items():
        getattr(g, _HAIR_SETTERS[k])(int(v) if k in ("verts_per_hair", "collisions") else float(v))
    g.GrowHair()
    g.SetShowPopulated(1)
    new = _new_names(before)
    hp = None
    try:
        hp = g.HairProp()
    except Exception:
        pass
    if hp is None:
        hp = next((sc.Actor(n) for n in new if sc.Actor(n).IsHairProp()), None)
    shaded = False
    if hp is not None and (color or tip_color):
        shaded = _hair_shader(hp, color or tip_color, tip_color or color)
    if simulate_frames:
        try:
            g.CalculateDynamics()
        except Exception as e:
            raise ToolError("hair dynamics failed: %s" % e)
    sc.DrawAll()
    info = _hair_info(g)
    info["created"] = new
    if (color or tip_color) and not shaded:
        info["note"] = "hair prop exposes no materials to Python yet; colour not applied (set it in the Hair room)"
    return info


def _hair_shader(hp, root, tip):
    ok = False
    for m in hp.Materials() or []:
        tree = m.ShaderTree()
        try:
            out = None
            for n in tree.Nodes():
                if n.Type() in ("ccl_OutputMaterial", "ccl_output"):
                    out = n
            if out is None:
                continue
            h = tree.CreateNode(poser.kNodeTypeCodeCyclesHAIRBSDF) if hasattr(poser, "kNodeTypeCodeCyclesHAIRBSDF") \
                else None
            if h is None:
                continue
            c = h.InputByInternalName("Color") or h.Inputs()[0]
            c.SetColor(*[float(x) for x in root[:3]])
            h.ConnectToInput(out.Inputs()[0])
            tree.UpdatePreview()
            ok = True
        except Exception:
            pass
    return ok


def hair_list():
    """List every strand-hair group in the scene with its growth / dynamics settings."""
    out = []
    for a in scene().Actors():
        try:
            n = a.NumHairGroups()
        except Exception:
            continue
        for i in range(n):
            g = a.HairGroup(i)
            d = _hair_info(g)
            d["growth_actor"] = a.Name()
            out.append(d)
    return out


def hair_set(growth_actor, group=None, regrow=True, simulate=False, **settings):
    """Change settings of an existing hair group (see hair_grow for keys) and optionally regrow / re-simulate."""
    a = find_actor(growth_actor)
    groups = [a.HairGroup(i) for i in range(a.NumHairGroups())]
    if not groups:
        raise ToolError("%s has no hair groups" % growth_actor)
    g = next((x for x in groups if group is None or x.Name() == group), None)
    if g is None:
        raise ToolError("no hair group %r (have %s)" % (group, [x.Name() for x in groups]))
    for k, v in settings.items():
        if k not in _HAIR_SETTERS:
            raise ToolError("unknown hair setting %s" % k)
        getattr(g, _HAIR_SETTERS[k])(int(v) if k in ("verts_per_hair", "collisions") else float(v))
    if regrow:
        g.GrowHair()
    if simulate:
        g.CalculateDynamics()
    scene().DrawAll()
    return _hair_info(g)


# ---------------------------------------------------------------------------------------------
# simulations
# ---------------------------------------------------------------------------------------------

def simulations_list():
    """List cloth (physics cloth) and bullet simulations in the scene.  (Poser 14's Python can run / clear
    simulations but not create them; set new ones up in the Cloth/Physics rooms, e.g. via ui_room.)"""
    sc = scene()
    cloth = []
    for s in sc.PhysicsClothSimulators() or []:
        cloth.append({"name": s.Name(), "start": s.StartFrame(), "end": s.EndFrame(), "steps_per_sec": s.StepsPerSec()})
    bullet = []
    try:
        for s in sc.BulletSimulations() or []:
            d = {"repr": str(s)}
            for m in ("Name", "StartFrame", "EndFrame"):
                if hasattr(s, m):
                    d[m.lower()] = getattr(s, m)()
            bullet.append(d)
    except Exception:
        pass
    return {"cloth": cloth, "bullet": bullet}


def simulation_run(name=None, kind="cloth", start=None, end=None, steps_per_sec=None, clear=False):
    """Calculate (or clear) a cloth simulation by name (all cloth sims when name is None)."""
    sc = scene()
    if kind != "cloth":
        sims = sc.BulletSimulations() or []
        ran = []
        for s in sims:
            if name and getattr(s, "Name", lambda: "")() != name:
                continue
            s.CalculateDynamics() if not clear else s.ClearDynamics()
            ran.append(str(s))
        return {"ran": ran}
    sims = sc.PhysicsClothSimulators() or []
    if name:
        sims = [s for s in sims if s.Name() == name]
        if not sims:
            raise ToolError("no cloth simulation %r" % name)
    ran = []
    for s in sims:
        if start is not None:
            s.SetStartFrame(int(start))
        if end is not None:
            s.SetEndFrame(int(end))
        if steps_per_sec is not None:
            s.SetStepsPerSec(int(steps_per_sec))
        if clear:
            s.ClearDynamics()
        else:
            s.CalculateDynamics()
        ran.append(s.Name())
    sc.DrawAll()
    return {"ran": ran, "cleared": bool(clear)}
