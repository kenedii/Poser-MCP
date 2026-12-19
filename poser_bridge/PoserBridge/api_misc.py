"""Higher-level helpers: mesh read/edit, morphs, auto-framing cameras, light rigs, turntables / contact sheets,
scene snapshots, arrays, batching, hierarchy/stats."""
import math
import os

import numpy as np
import poser

import api_scene
import api_render
import api_materials
from api_util import ToolError, scene, find_actor, find_figure, all_actor_objects, rnd, find_parm

_SNAPSHOTS = {}
_TR = ("xTran", "yTran", "zTran")
_ROT = ("xRotate", "yRotate", "zRotate")
_SC = ("xScale", "yScale", "zScale")


# ---------------------------------------------------------------------------------------------
# geometry
# ---------------------------------------------------------------------------------------------

def mesh_get(name, figure=None, world=False, max_vertices=20000, include_faces=True):
    """Read an actor's geometry: vertices (local or world space, PNU) and polygons (vertex index lists)."""
    a = find_actor(name, figure)
    g = a.Geometry()
    if g is None:
        raise ToolError("%s has no geometry" % name)
    nv = g.NumVertices()
    if nv > max_vertices:
        raise ToolError("%d vertices > max_vertices=%d (raise max_vertices to fetch anyway)" % (nv, max_vertices))
    vs = g.WorldVertices() if world else g.Vertices()
    out = {"name": a.Name(), "num_vertices": nv, "num_polygons": g.NumPolygons(),
           "vertices": [rnd([v.X(), v.Y(), v.Z()], 5) for v in vs]}
    if include_faces:
        sets, polys = g.Sets(), g.Polygons()
        out["faces"] = [[sets[polys[i].Start() + k] for k in range(polys[i].NumVertices())]
                        for i in range(len(polys))]
    return out


def mesh_edit(name, figure=None, vertices=None, offset=None, scale=None, noise=None, noise_freq=2.0, seed=1,
              twist=None, bend=None, taper=None, axis="y"):
    """Deform an existing prop's vertices in place.

    vertices: full replacement list [[x,y,z],...] (same count);  offset [dx,dy,dz];  scale [sx,sy,sz] about the
    centroid;  noise: amplitude of smooth sin-noise displacement along the normal-ish radial direction;
    twist: degrees of twist per unit along `axis`;  bend: degrees of total bend about the z-ish axis across
    the extent;  taper: scale factor at the +end (1 at -end) along `axis`.
    """
    a = find_actor(name, figure)
    g = a.Geometry()
    if g is None:
        raise ToolError("%s has no geometry" % name)
    vs = g.Vertices()
    P = np.array([[v.X(), v.Y(), v.Z()] for v in vs], dtype=float)
    if vertices is not None:
        V = np.array(vertices, dtype=float).reshape(-1, 3)
        if len(V) != len(P):
            raise ToolError("vertex count mismatch: %d vs %d" % (len(V), len(P)))
        P = V
    ax = {"x": 0, "y": 1, "z": 2}[axis]
    o1, o2 = [i for i in range(3) if i != ax]
    c = P.mean(axis=0)
    if scale is not None:
        P = c + (P - c) * np.array(scale, dtype=float)
    if taper is not None:
        t = (P[:, ax] - P[:, ax].min()) / max(1e-9, np.ptp(P[:, ax]))
        f = 1 + (float(taper) - 1) * t
        P[:, o1] = c[o1] + (P[:, o1] - c[o1]) * f
        P[:, o2] = c[o2] + (P[:, o2] - c[o2]) * f
    if twist is not None:
        ang = np.radians(float(twist)) * (P[:, ax] - c[ax])
        d1, d2 = P[:, o1] - c[o1], P[:, o2] - c[o2]
        P[:, o1] = c[o1] + d1 * np.cos(ang) - d2 * np.sin(ang)
        P[:, o2] = c[o2] + d1 * np.sin(ang) + d2 * np.cos(ang)
    if bend is not None:
        ext = max(1e-9, np.ptp(P[:, ax]))
        ang = np.radians(float(bend)) * (P[:, ax] - c[ax]) / ext
        d1 = P[:, o1] - c[o1]
        P[:, o1] = c[o1] + d1 * np.cos(ang)
        P[:, ax] = c[ax] + d1 * np.sin(ang) + (P[:, ax] - c[ax]) * np.cos(ang)
    if noise:
        rng = np.random.RandomState(int(seed))
        ph = rng.rand(3, 3) * 6.28
        rad = P - P.mean(axis=0)
        n = np.linalg.norm(rad, axis=1, keepdims=True)
        rad = rad / np.maximum(n, 1e-9)
        s = noise_freq * 6.2832 / max(1e-9, np.ptp(P, axis=0).max())
        w = sum(np.sin(P[:, i] * s * (1 + i * .7) + ph[0, i]) * np.cos(P[:, (i + 1) % 3] * s + ph[1, i]) for i in range(3)) / 3
        P = P + rad * (w[:, None] * float(noise))
    if offset is not None:
        P = P + np.array(offset, dtype=float)
    for v, p in zip(vs, P):
        v.SetX(float(p[0])); v.SetY(float(p[1])); v.SetZ(float(p[2]))
    try:
        a.MarkGeomChanged()
    except Exception:
        pass
    return {"name": a.Name(), "vertices": len(vs)}


# ---------------------------------------------------------------------------------------------
# morphs / parameters
# ---------------------------------------------------------------------------------------------

def morph_list(figure=None, query=None, limit=200):
    """List morph-target dials on a figure (optionally filtered by substring), with current values."""
    f = find_figure(figure) if figure else scene().CurrentFigure()
    q = (query or "").lower()
    out = []
    for a in f.Actors():
        for p in a.Parameters():
            if p.IsMorphTarget() and q in p.Name().lower():
                out.append({"actor": a.Name(), "name": p.Name(), "value": rnd(p.Value(), 4),
                            "min": rnd(p.MinValue(), 3), "max": rnd(p.MaxValue(), 3)})
                if len(out) >= limit:
                    return out
    return out


def morph_set(values, figure=None, frame=None):
    """Set many dials at once: values = {"actor.param": v} or {"param": v} (searched across the figure's actors,
    or the whole scene when figure is omitted)."""
    f = find_figure(figure) if figure else None
    acts = list(f.Actors()) if f else all_actor_objects()
    done, missing = {}, []
    for k, v in values.items():
        an, _, pn = k.rpartition(".")
        hit = False
        for a in acts:
            if an and a.Name() != an:
                continue
            p = a.Parameter(pn)
            if p is not None:
                if frame is None:
                    p.SetValue(float(v))
                else:
                    p.SetValueFrame(float(v), int(frame)) if hasattr(p, "SetValueFrame") else p.SetValue(float(v))
                done[k] = v; hit = True
                break
        if not hit:
            missing.append(k)
    return {"set": done, "missing": missing}


# ---------------------------------------------------------------------------------------------
# cameras / lights
# ---------------------------------------------------------------------------------------------

def _scene_bounds(targets=None):
    mins, maxs = [1e9] * 3, [-1e9] * 3
    acts = []
    if targets:
        for t in ([targets] if isinstance(targets, str) else targets):
            try:
                f = find_figure(t)
                acts += list(f.Actors())
            except ToolError:
                acts.append(find_actor(t))
    else:
        acts = [a for a in all_actor_objects() if (a.IsProp() or a.IsBodyPart()) and a.Visible()
                and a.Name() not in ("GROUND", "UNIVERSE") and not a.Name().startswith(("Background", "Atmosphere"))]
    for a in acts:
        b = api_scene._bounds(a)
        if b:
            mins = [min(m, v) for m, v in zip(mins, b["min"])]
            maxs = [max(m, v) for m, v in zip(maxs, b["max"])]
    if mins[0] > maxs[0]:
        raise ToolError("nothing with geometry to frame")
    return mins, maxs


def camera_frame(targets=None, camera=None, azimuth=30.0, elevation=12.0, margin=1.25, focal=None):
    """Place a camera so the given actors/figures (default: everything) fill the frame, seen from azimuth/elevation
    (degrees; azimuth 0 = +Z side looking toward -Z)."""
    mins, maxs = _scene_bounds(targets)
    ctr = [(a + b) / 2 for a, b in zip(mins, maxs)]
    radius = 0.5 * math.sqrt(sum((b - a) ** 2 for a, b in zip(mins, maxs)))
    fov_focal = focal or 50.0
    sensor_half = 12.0  # conservative: fits both 16:9 and 4:3 renders
    dist = radius * margin / math.tan(math.atan(sensor_half / fov_focal)) * 1.0
    az, el = math.radians(azimuth), math.radians(elevation)
    pos = [ctr[0] + dist * math.sin(az) * math.cos(el), ctr[1] + dist * math.sin(el),
           ctr[2] + dist * math.cos(az) * math.cos(el)]
    api_scene.camera_set(name=camera, translate=pos, look_at=ctr, focal=fov_focal, make_current=True)
    return {"position": rnd(pos, 3), "look_at": rnd(ctr, 3), "distance": rnd(dist, 3)}


def light_rig(kind="three_point", target=None, intensity=1.0, clear=False):
    """Create a standard light rig around `target` (or whole scene): three_point | studio | sunset | rim | top.
    Returns created light names. clear=True removes existing lights first."""
    sc = scene()
    if clear:
        for l in list(sc.Lights()):
            try:
                l.Delete()
            except Exception:
                pass
    mins, maxs = _scene_bounds(target)
    ctr = [(a + b) / 2 for a, b in zip(mins, maxs)]
    r = max(0.5 * math.sqrt(sum((b - a) ** 2 for a, b in zip(mins, maxs))), 0.3) * 2.5

    def at(az, el, d=1.0):
        a, e = math.radians(az), math.radians(el)
        return [ctr[0] + r * d * math.sin(a) * math.cos(e), ctr[1] + r * d * math.sin(e), ctr[2] + r * d * math.cos(a) * math.cos(e)]
    rigs = {
        "three_point": [("Key", 40, 35, [1, .96, .9], 1.0), ("Fill", -50, 15, [.7, .8, 1], .35), ("Rim", 170, 30, [1, 1, 1], .8)],
        "studio": [("Key", 30, 40, [1, 1, 1], 1.0), ("Fill", -40, 20, [1, 1, 1], .5), ("Top", 0, 85, [1, 1, 1], .6), ("Back", 180, 25, [1, 1, 1], .6)],
        "sunset": [("Sun", 70, 8, [1, .55, .25], 1.6), ("Sky", -60, 40, [.35, .45, .9], .4), ("Rim", 200, 20, [1, .6, .5], .6)],
        "rim": [("RimL", 140, 25, [.5, .7, 1], 1.0), ("RimR", -140, 25, [1, .5, .8], 1.0), ("Fill", 0, 10, [1, 1, 1], .15)],
        "top": [("Top", 0, 88, [1, 1, 1], 1.0), ("Fill", 20, 10, [1, 1, 1], .25)],
    }
    if kind not in rigs:
        raise ToolError("unknown rig %r; use %s" % (kind, sorted(rigs)))
    made = []
    for nm, az, el, col, k in rigs[kind]:
        res = api_scene.light_create(kind="spot", name="Rig_" + nm, translate=at(az, el), color=col,
                                     intensity=k * intensity, point_at=ctr)
        made.append(res.get("name", "Rig_" + nm) if isinstance(res, dict) else "Rig_" + nm)
    return {"lights": made, "center": rnd(ctr, 3)}


def actor_look_at(name, target, figure=None):
    """Aim any actor/light/camera at an actor name or [x,y,z] world point."""
    return api_scene.actor_set(name=name, figure=figure, point_at=target)


# ---------------------------------------------------------------------------------------------
# multi-render helpers
# ---------------------------------------------------------------------------------------------

def turntable(folder, targets=None, count=8, width=640, height=480, engine="preview", elevation=12.0,
              margin=1.25, basename="turn", contact_sheet=True):
    """Render `count` views orbiting the targets (default whole scene). Optionally tiles them into a contact sheet.
    Returns file paths."""
    os.makedirs(folder, exist_ok=True)
    paths = []
    for i in range(int(count)):
        camera_frame(targets, azimuth=360.0 * i / count, elevation=elevation, margin=margin)
        p = os.path.join(folder, "%s_%02d.png" % (basename, i))
        api_render.render(p, engine=engine, width=width, height=height)
        paths.append(p)
    out = {"frames": paths}
    if contact_sheet:
        out["sheet"] = make_contact_sheet(paths, os.path.join(folder, basename + "_sheet.jpg"))
    return out


def make_contact_sheet(paths, out, cols=None, thumb_width=480):
    """Tile images into a single JPEG so an agent can compare many renders at once."""
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in paths]
    if not ims:
        raise ToolError("no images")
    cols = cols or int(math.ceil(math.sqrt(len(ims))))
    rows = int(math.ceil(len(ims) / float(cols)))
    tw = thumb_width
    th = int(ims[0].height * tw / ims[0].width)
    sheet = Image.new("RGB", (cols * tw, rows * th))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    sheet.save(out, quality=88)
    return out


def render_multi_camera(folder, cameras=None, width=640, height=480, engine="preview", contact_sheet=True):
    """Render from every (or the listed) camera in the scene."""
    os.makedirs(folder, exist_ok=True)
    sc = scene()
    cams = cameras or [c.Name() for c in sc.Cameras()]
    paths = []
    for c in cams:
        p = os.path.join(folder, "cam_%s.png" % "".join(ch if ch.isalnum() else "_" for ch in c))
        api_render.render(p, engine=engine, width=width, height=height, camera=c)
        paths.append(p)
    out = {"frames": paths}
    if contact_sheet and paths:
        out["sheet"] = make_contact_sheet(paths, os.path.join(folder, "cameras_sheet.jpg"))
    return out


# ---------------------------------------------------------------------------------------------
# scene state: snapshots, arrays, hierarchy, stats, bulk materials, batching
# ---------------------------------------------------------------------------------------------

def _actor_state(a):
    st = {}
    for n in _TR + _ROT + _SC:
        p = a.Parameter(n)
        if p is not None:
            st[n] = p.Value()
    return st


def snapshot_save(name="default"):
    """Save every actor's transform (+ all non-morph dial values) in memory so you can try changes and roll back."""
    snap = {}
    for a in all_actor_objects():
        snap[a.Name()] = {p.Name(): p.Value() for p in a.Parameters()}
    _SNAPSHOTS[name] = snap
    return {"snapshot": name, "actors": len(snap)}


def snapshot_restore(name="default"):
    """Restore dial values saved by snapshot_save (actors that no longer exist are skipped)."""
    snap = _SNAPSHOTS.get(name)
    if snap is None:
        raise ToolError("no snapshot %r (have: %s)" % (name, list(_SNAPSHOTS)))
    n = 0
    for a in all_actor_objects():
        vals = snap.get(a.Name())
        if not vals:
            continue
        for pn, v in vals.items():
            p = a.Parameter(pn)
            if p is not None:
                try:
                    p.SetValue(v)
                except Exception:
                    pass
        n += 1
    return {"restored_actors": n}


def snapshot_list():
    return {k: len(v) for k, v in _SNAPSHOTS.items()}


def actor_array(name, count, offset=None, rotate_step=None, scale_step=None, name_prefix=None):
    """Duplicate a prop `count` times with cumulative offset [dx,dy,dz], rotation step [rx,ry,rz] degrees and
    multiplicative scale step (number or [sx,sy,sz])."""
    a = find_actor(name)
    base = _actor_state(a)
    prefix = name_prefix or (name + "_arr")
    made = []
    for i in range(1, int(count) + 1):
        res = api_scene.actor_duplicate(name, new_name="%s%d" % (prefix, i))
        nn = res.get("actor") or res.get("figure")
        n = find_actor(nn)
        for k, (pn, d) in enumerate(zip(_TR, offset or [0, 0, 0])):
            n.Parameter(pn).SetValue(base[pn] + d * i)
        for pn, d in zip(_ROT, rotate_step or [0, 0, 0]):
            if n.Parameter(pn) is not None:
                n.Parameter(pn).SetValue(base[pn] + d * i)
        if scale_step is not None:
            ss = scale_step if isinstance(scale_step, (list, tuple)) else [scale_step] * 3
            for pn, s in zip(_SC, ss):
                if n.Parameter(pn) is not None:
                    n.Parameter(pn).SetValue(base[pn] * (s ** i))
        made.append(nn)
    return {"created": made}


def scene_outline():
    """Hierarchy tree of every actor (parent -> children), with kind and visibility."""
    acts = all_actor_objects()
    kids = {}
    for a in acts:
        p = a.Parent()
        kids.setdefault(p.Name() if p else None, []).append(a)

    def node(a):
        d = {"name": a.Name(), "kind": ("light" if a.IsLight() else "camera" if a.IsCamera() else
                                        "body_part" if a.IsBodyPart() else "prop"),
             "visible": bool(a.Visible())}
        c = [node(k) for k in kids.get(a.Name(), [])]
        if c:
            d["children"] = c
        return d
    return [node(a) for a in kids.get(None, [])]


def scene_stats():
    """Counts: actors by kind, total vertices/polygons, figures, lights, cameras, materials."""
    sc = scene()
    nv = npoly = nmat = 0
    kinds = {"prop": 0, "body_part": 0, "light": 0, "camera": 0}
    for a in all_actor_objects():
        k = "light" if a.IsLight() else "camera" if a.IsCamera() else "body_part" if a.IsBodyPart() else "prop"
        kinds[k] += 1
        g = a.Geometry() if k in ("prop", "body_part") else None
        if g is not None:
            nv += g.NumVertices(); npoly += g.NumPolygons(); nmat += len(a.Materials() or [])
    return {"actors": kinds, "vertices": nv, "polygons": npoly, "materials": nmat, "figures": len(sc.Figures()),
            "frame": sc.Frame(), "num_frames": sc.NumFrames(), "fps": sc.FramesPerSecond()}


def material_bulk_set(match, targets=None, **kwargs):
    """Apply material_set(**kwargs) to every material whose name contains `match` (case-insensitive) across
    all props/figures (or only `targets`). Returns how many were changed."""
    m = match.lower()
    tl = set(targets) if targets else None
    n = 0
    for a in all_actor_objects():
        if tl and a.Name() not in tl:
            continue
        try:
            mats = a.Materials() or []
        except Exception:
            continue
        for mat in mats:
            if m in mat.Name().lower():
                api_materials.material_set(target=a.Name(), material=mat.Name(), **kwargs)
                n += 1
    return {"changed": n}


def batch(calls, stop_on_error=True):
    """Run many API calls in one round trip: calls=[{"fn":"actor_set","args":{...}}, ...]. Returns each result."""
    import api
    out = []
    for c in calls:
        fn = getattr(api, c["fn"], None)
        if fn is None or c["fn"].startswith("_"):
            out.append({"error": "unknown fn %s" % c["fn"]})
            if stop_on_error:
                break
            continue
        try:
            out.append({"fn": c["fn"], "result": fn(**(c.get("args") or {}))})
        except Exception as e:
            out.append({"fn": c["fn"], "error": str(e)})
            if stop_on_error:
                break
    return out


def environment_check():
    """Sanity info for agents: Poser version, scene validity, current renderer/camera, free disk on the render
    cache drive."""
    import shutil
    sc = scene()
    cache = os.path.expanduser(r"~\Documents\Poser\14\RenderCache")
    d = {"poser": str(getattr(poser, "Version", lambda: "14")()), "actors": len(all_actor_objects()), "camera": sc.CurrentCamera().Name()}
    try:
        d["disk_free_gb_userdir"] = round(shutil.disk_usage(os.path.expanduser("~")).free / 1e9, 2)
    except Exception:
        pass
    d["render_cache_exists"] = os.path.isdir(cache)
    return d
