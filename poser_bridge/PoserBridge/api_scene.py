"""Scene / object / figure / pose / library / light / camera / animation operations."""
import os
import time

import poser

from api_util import (ToolError, scene, rnd, find_actor, find_figure, find_parm, parm_info, actor_kind,
                      all_actor_objects, snapshot_actor_names, new_actors_since, normalize_color, resolve_path,
                      get_attrs, set_attrs)
import api_ui

PNU_TO_INCH = 96.0   # 1 Poser Native Unit = 8 feet

ENGINES = {"preview": poser.kRenderEngineCodePREVIEW, "firefly": poser.kRenderEngineCodeFIREFLY,
           "poser4": poser.kRenderEngineCodePOSER4, "sketch": poser.kRenderEngineCodeSKETCH,
           "superfly": poser.kRenderEngineCodeSUPERFLY, "cycles": poser.kRenderEngineCodeSUPERFLY}
ENGINE_NAMES = {0: "preview", 1: "firefly", 2: "poser4", 3: "sketch", 4: "superfly"}
DISPLAY_STYLES = {"silhouette": poser.kDisplayCodeSILHOUETTE, "outline": poser.kDisplayCodeSHADEDOUTLINED,
                  "wireframe": poser.kDisplayCodeWIREFRAME, "hidden_line": poser.kDisplayCodeHIDDENLINE,
                  "flat": poser.kDisplayCodeFLATSHADED, "flat_lined": poser.kDisplayCodeFLATLINED,
                  "cartoon": poser.kDisplayCodeCARTOONNOLINE, "smooth": poser.kDisplayCodeSMOOTHSHADED,
                  "smooth_lined": poser.kDisplayCodeSMOOTHLINED, "texture": poser.kDisplayCodeTEXTURESHADED,
                  "texture_lined": poser.kDisplayCodeTEXTURELINED, "edges": poser.kDisplayCodeEDGESONLY}
LIGHT_TYPES = {"infinite": poser.kLightCodeINFINITE, "spot": poser.kLightCodeSPOT, "point": poser.kLightCodePOINT,
               "ibl": poser.kLightCodeIMAGE, "image": poser.kLightCodeIMAGE}
LIGHT_TYPE_NAMES = {0: "infinite", 1: "spot", 2: "point", 3: "ibl"}
LIGHT_ATTEN = {"none": poser.kLightCodePOSERATTEN, "poser": poser.kLightCodePOSERATTEN,
               "inverse_linear": poser.kLightCodeINVLINEARATTEN, "inverse_square": poser.kLightCodeINVSQUAREATTEN}


# ---------------------------------------------------------------------------------------------
# environment info
# ---------------------------------------------------------------------------------------------

def poser_info():
    d = {"version": poser.AppVersion(), "flavor": poser.Flavor(), "pro": bool(poser.IsPro()),
         "python": __import__("sys").version.split()[0], "app": poser.AppLocation(),
         "libraries": list(poser.Libraries()), "content_root": poser.ContentRootLocation(),
         "prefs": poser.PrefsLocation(), "render_cache": poser.RenderCacheLocation(),
         "temp": poser.TempLocation(), "render_threads": poser.NumRenderThreads(),
         "units": "Poser Native Units (1 PNU = 8 ft = 96 in = 2.4384 m); rotations in degrees"}
    try:
        d["rooms"] = poser.Rooms()
        d["current_room"] = poser.CurrentRoom()
    except Exception:
        pass
    try:
        sc = poser.Scene()
        sc.NumFrames()
        d["scene_valid"] = True
    except Exception:
        d["scene_valid"] = False
        d["launcher_open"] = any(w["title"] == "Launcher" for w in api_ui.ui_windows())
    return d


# ---------------------------------------------------------------------------------------------
# scene-level
# ---------------------------------------------------------------------------------------------

def _tf(a):
    d = {}
    for key, names in (("translate", ("xTran", "yTran", "zTran")), ("rotate", ("xRotate", "yRotate", "zRotate")),
                       ("scale_xyz", ("xScale", "yScale", "zScale"))):
        vals = []
        for n in names:
            try:
                vals.append(rnd(a.Parameter(n).Value(), 4))
            except Exception:
                vals.append(None)
        if any(v is not None for v in vals):
            d[key] = vals
    try:
        d["scale"] = rnd(a.Parameter("Scale").Value(), 4)
    except Exception:
        pass
    return d


def _light_summary(l):
    d = {"name": l.Name(), "type": LIGHT_TYPE_NAMES.get(l.LightType(), l.LightType()), "on": bool(l.LightOn())}
    for k in ("Red", "Green", "Blue", "Intensity"):
        try:
            d[k.lower()] = rnd(l.Parameter(k).Value(), 4)
        except Exception:
            pass
    try:
        d["shadow"] = bool(l.Shadow())
    except Exception:
        pass
    d.update(_tf(l))
    return d


def _camera_summary(c, current=None):
    d = {"name": c.Name(), "current": (current is not None and c.InternalName() == current.InternalName())}
    for k, key in (("Focal", "focal_mm"), ("focus_Distance", "focus_distance"), ("fStop", "fstop"),
                   ("hither", "near"), ("yon", "far")):
        try:
            d[key] = rnd(c.Parameter(k).Value(), 4)
        except Exception:
            pass
    d["world_position"] = rnd(list(c.WorldDisplacement()), 4)
    d.update(_tf(c))
    return d


def scene_info(detail="normal"):
    """Overview of the whole scene (figures, props, lights, cameras, settings)."""
    sc = scene()
    figs = []
    for f in sc.Figures():
        fd = {"name": f.Name(), "internal": f.InternalName(), "visible": bool(f.Visible()),
              "parts": len(f.Actors()), "root": f.RootActor().Name()}
        try:
            fd.update(_tf(f.RootActor()))
        except Exception:
            pass
        figs.append(fd)
    fig_part_ids = set()
    for f in sc.Figures():
        for a in f.Actors():
            fig_part_ids.add(a.InternalName())
    props, lights, cams = [], [], []
    for a in sc.Actors():
        k = actor_kind(a)
        if a.InternalName() in fig_part_ids:
            continue
        if k == "prop" or k == "controlprop" or k == "hair":
            pd = {"name": a.Name(), "internal": a.InternalName(), "visible": bool(a.Visible())}
            try:
                pd["parent"] = a.Parent().Name() if a.Parent() else None
            except Exception:
                pass
            pd.update(_tf(a))
            props.append(pd)
    cur_cam = sc.CurrentCamera()
    for c in sc.Cameras():
        if c.Name().startswith("Shadow Cam"):
            continue
        cams.append(_camera_summary(c, cur_cam))
    for l in sc.Lights():
        lights.append(_light_summary(l))
    d = {"document": sc.DocumentPath(), "changed": bool(sc.Changed()),
         "frame": sc.Frame(), "num_frames": sc.NumFrames(), "fps": sc.FramesPerSecond(),
         "output_res": list(sc.OutputRes()), "render_engine": ENGINE_NAMES.get(sc.CurrentRenderEngine()),
         "background_color": rnd(list(sc.BackgroundColor()), 3), "ground_shadows": bool(sc.GroundShadows()),
         "figures": figs, "props": props, "lights": lights,
         "cameras": cams if detail != "brief" else [c["name"] for c in cams],
         "selected_actor": sc.CurrentActor().Name() if sc.CurrentActor() else None,
         "selected_figure": sc.CurrentFigure().Name() if sc.CurrentFigure() else None,
         "units": "PNU (1 = 8ft); degrees"}
    try:
        d["display_style"] = {v: k for k, v in DISPLAY_STYLES.items()}.get(sc.DisplayStyle(), sc.DisplayStyle())
    except Exception:
        pass
    return d


def scene_new(template="Empty Scene"):
    """Start a new document.  template: startup scene name ('Empty Scene', 'Factory Scene', ...) or None."""
    if api_ui.active_dialog() is not None and any(w["title"] == "Launcher" for w in api_ui.ui_windows()):
        api_ui.auto_launcher(template or "Empty Scene")
        return {"launcher_dismissed": True, "note": "scene is loading; poll poser_status"}
    poser.CloseDocument(1)
    path = None
    if template:
        for lib in poser.Libraries():
            for ext in (".pzz", ".pz3"):
                cand = os.path.join(lib, "Runtime", "libraries", "Scene", "Startup", template + ext)
                if os.path.exists(cand):
                    path = cand
                    break
            if path:
                break
    if path:
        poser.OpenDocument(path)
    else:
        poser.NewDocument()
    return {"template": template, "path": path}


def scene_open(path):
    p = resolve_path(path, must_exist=True)
    poser.OpenDocument(p)
    return {"opened": p}


def scene_save(path=None):
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        poser.SaveDocument(os.path.abspath(path))
        return {"saved": os.path.abspath(path)}
    poser.SaveDocument()
    return {"saved": scene().DocumentPath()}


def scene_close(discard=True):
    poser.CloseDocument(1 if discard else 0)
    return {"closed": True}


def scene_set(frame=None, num_frames=None, fps=None, output_res=None, background_color=None,
              foreground_color=None, ground_color=None, shadow_color=None, ground_shadows=None,
              display_style=None, use_limits=None, current_camera=None, output_range=None,
              background_image=None, clear_background_image=False, render_dim_autoscale=None):
    sc = scene()
    done = {}
    if num_frames is not None:
        sc.SetNumFrames(int(num_frames)); done["num_frames"] = int(num_frames)
    if frame is not None:
        sc.SetFrame(int(frame)); done["frame"] = int(frame)
    if fps is not None:
        poser.Scene().MovieMaker().SetOutputRes  # noqa (ensure object exists)
        try:
            sc.SetFramesPerSecond(int(fps))
        except Exception:
            mm = sc.MovieMaker()
            mm.SetFrameOptions(int(fps), 1)
        done["fps"] = int(fps)
    if output_res is not None:
        sc.SetOutputRes(int(output_res[0]), int(output_res[1])); done["output_res"] = output_res
    if output_range is not None:
        sc.SetOutputRange(int(output_range[0]), int(output_range[1])); done["output_range"] = output_range
    if render_dim_autoscale is not None:
        sc.SetRenderDimAutoscale({"exact": 0, "fit": 1, "match": 2}.get(render_dim_autoscale, render_dim_autoscale))
    for key, fn in (("background_color", sc.SetBackgroundColor), ("foreground_color", sc.SetForegroundColor),
                    ("ground_color", sc.SetGroundColor), ("shadow_color", sc.SetShadowColor)):
        v = locals()[key]
        if v is not None:
            fn(*normalize_color(v)); done[key] = v
    if ground_shadows is not None:
        sc.SetGroundShadows(1 if ground_shadows else 0); done["ground_shadows"] = bool(ground_shadows)
    if display_style is not None:
        code = DISPLAY_STYLES.get(display_style, display_style)
        sc.SetDisplayStyle(code); done["display_style"] = display_style
    if use_limits is not None:
        sc.SetUseLimits(1 if use_limits else 0); done["use_limits"] = bool(use_limits)
    if current_camera is not None:
        sc.SetCurrentCamera(find_actor(current_camera)); done["current_camera"] = current_camera
    if clear_background_image:
        sc.SetBackgroundImage("")
    if background_image:
        sc.SetBackgroundImage(resolve_path(background_image, True)); done["background_image"] = background_image
    sc.DrawAll()
    return done


def scene_refresh():
    """Redraw the Poser viewport (mesh_create / material_set skip per-call redraws for speed when scripting;
    renderers do not need this, only the live viewport/preview screenshot does)."""
    sc = scene()
    sc.DrawAll()
    try:
        sc.UpdateBGPreview()
    except Exception:
        pass
    return {"refreshed": True}


def undo(n=1):
    for _ in range(int(n)):
        poser.Undo()
    return {"undone": int(n)}


def redo(n=1):
    for _ in range(int(n)):
        poser.Redo()
    return {"redone": int(n)}


def select(name=None, figure=None, kind=None):
    """Select an actor (or a whole figure if name matches a figure and kind='figure')."""
    sc = scene()
    if kind == "figure":
        f = find_figure(name)
        sc.SelectFigure(f)
        return {"selected_figure": f.Name()}
    a = find_actor(name, figure)
    sc.SelectActor(a)
    return {"selected": a.Name()}


# ---------------------------------------------------------------------------------------------
# actors
# ---------------------------------------------------------------------------------------------

def _bounds(a):
    """Approximate world-space bounding box of an actor's mesh (PNU)."""
    try:
        g = a.Geometry()
        if g is None:
            return None
        verts = g.WorldVertices()
        xs = [v.X() for v in verts]
        ys = [v.Y() for v in verts]
        zs = [v.Z() for v in verts]
        if not xs:
            return None
        return {"min": rnd([min(xs), min(ys), min(zs)], 4), "max": rnd([max(xs), max(ys), max(zs)], 4),
                "size": rnd([max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)], 4),
                "center": rnd([(max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2], 4)}
    except Exception:
        return None


def actor_info(name=None, figure=None, parameters=False, bounds=True):
    a = find_actor(name, figure)
    d = {"name": a.Name(), "internal": a.InternalName(), "kind": actor_kind(a)}
    try:
        d["visible"] = bool(a.Visible())
        d["parent"] = a.Parent().Name() if a.Parent() else None
        d["children"] = [c.Name() for c in a.Children()][:50]
    except Exception:
        pass
    try:
        if a.IsBodyPart() and a.ItsFigure():
            d["figure"] = a.ItsFigure().Name()
    except Exception:
        pass
    d.update(_tf(a))
    try:
        d["world_position"] = rnd(list(a.WorldDisplacement()), 4)
        d["origin"] = rnd(list(a.Origin()), 4)
    except Exception:
        pass
    k = d["kind"]
    if k == "light":
        d["light"] = _light_summary(a)
    if k == "camera":
        d["camera"] = _camera_summary(a, scene().CurrentCamera())
    try:
        mats = a.Materials()
        d["materials"] = [m.Name() for m in mats]
    except Exception:
        pass
    try:
        g = a.Geometry()
        if g is not None:
            d["geometry"] = {"vertices": g.NumVertices(), "polygons": g.NumPolygons()}
    except Exception:
        pass
    for key, fn in (("casts_shadows", "CastsShadows"), ("visible_in_render", "VisibleInRender"),
                    ("visible_in_camera", "VisibleInCamera"), ("visible_in_reflections", "VisibleInReflections"),
                    ("smooth_polys", "SmoothPolys"), ("subdiv_levels", "NumbSubdivLevels"),
                    ("subdiv_render_levels", "NumbSubdivRenderLevels"), ("locked", "IsLocked"),
                    ("backface_cull", "BackfaceCull")):
        try:
            d[key] = rnd(getattr(a, fn)())
        except Exception:
            pass
    if bounds and k in ("prop", "bodypart", "hair", "controlprop"):
        b = _bounds(a)
        if b:
            d["bounds"] = b
    if parameters:
        d["parameters"] = [parm_info(p) for p in a.Parameters() if not p.IsMorphTarget() or parameters == "all"]
    return d


def actor_parameters(name=None, figure=None, filter=None, include_hidden=False, include_morphs=True, limit=300,
                     only_nonzero=False):
    a = find_actor(name, figure)
    out = []
    f = filter.lower() if filter else None
    for p in a.Parameters():
        try:
            if p.Hidden() and not include_hidden:
                continue
            if not include_morphs and p.IsMorphTarget():
                continue
            if f and f not in p.Name().lower() and f not in p.InternalName().lower():
                continue
            if only_nonzero and abs(p.Value() - p.InitValue()) < 1e-6:
                continue
            out.append(parm_info(p))
        except Exception:
            continue
    total = len(out)
    return {"actor": a.Name(), "count": total, "parameters": out[:limit],
            "truncated": total > limit}


def actor_set(name=None, figure=None, translate=None, rotate=None, scale=None, scale_xyz=None, visible=None,
              visible_in_render=None, visible_in_camera=None, visible_in_reflections=None, casts_shadows=None,
              rename=None, parent=None, smooth=None, subdiv_levels=None, subdiv_render_levels=None,
              backface_cull=None, locked=None, params=None, frame=None, keyframe=False, drop_to_floor=False,
              point_at=None, world_origin=None):
    """Transform / configure any actor (prop, light, camera, body part).  translate/rotate are [x,y,z]."""
    a = find_actor(name, figure)
    sc = scene()
    done = {}

    def setp(pname, val):
        p = find_parm(a, pname)
        if frame is not None and keyframe:
            p.SetValueFrame(float(val), int(frame))
        else:
            p.SetValue(float(val))
            if keyframe:
                p.AddKeyFrame()
    if frame is not None and not keyframe:
        sc.SetFrame(int(frame))
    for vec, names, label in ((translate, ("xTran", "yTran", "zTran"), "translate"),
                              (rotate, ("xRotate", "yRotate", "zRotate"), "rotate"),
                              (scale_xyz, ("xScale", "yScale", "zScale"), "scale_xyz")):
        if vec is not None:
            for n, v in zip(names, vec):
                if v is not None:
                    setp(n, v)
            done[label] = vec
    if scale is not None:
        setp("Scale", scale); done["scale"] = scale
    if params:
        for k, v in params.items():
            setp(k, v)
        done["params"] = params
    if world_origin is not None:
        a.SetOrigin(*[float(v) for v in world_origin]); done["world_origin"] = world_origin
    if visible is not None:
        a.SetVisible(1 if visible else 0); done["visible"] = bool(visible)
    if visible_in_render is not None:
        a.SetVisibleInRender(1 if visible_in_render else 0)
    if visible_in_camera is not None:
        a.SetVisibleInCamera(1 if visible_in_camera else 0)
    if visible_in_reflections is not None:
        a.SetVisibleInReflections(1 if visible_in_reflections else 0)
    if casts_shadows is not None:
        a.SetCastsShadows(1 if casts_shadows else 0)
    if smooth is not None:
        a.SetSmoothPolys(1 if smooth else 0)
    if subdiv_levels is not None:
        a.SetNumbSubdivLevels(int(subdiv_levels))
    if subdiv_render_levels is not None:
        a.SetNumbSubdivRenderLevels(int(subdiv_render_levels))
    if backface_cull is not None:
        a.SetBackfaceCull(1 if backface_cull else 0)
    if locked is not None:
        a.SetLocked(1 if locked else 0)
    if parent is not None:
        a.SetParent(find_actor(parent), 0, 0); done["parent"] = parent
    if point_at is not None:
        _point_at(a, point_at); done["point_at"] = point_at
    if drop_to_floor:
        a.DropToFloor()
    if rename:
        a.SetName(rename); done["renamed_to"] = rename
    sc.DrawAll()
    return {"actor": a.Name(), "applied": done}


def actor_delete(name, figure=None):
    a = find_actor(name, figure)
    n = a.Name()
    if a.IsBodyPart():
        raise ToolError("cannot delete a body part; delete the whole figure with figure_delete")
    a.Delete()
    return {"deleted": n}


def delete_props(pattern=None, kind="prop", dry_run=False):
    """Bulk-delete props, lights or cameras whose name matches `pattern` (case-insensitive substring, or
    * / ? wildcard such as 'Lamp*' or '*_tmp').  kind: prop | light | camera | any.  Figure body parts and Poser's
    built-in actors (GROUND, UNIVERSE, Background*, Atmosphere*, Shadow Cam*) are never touched.  dry_run=True
    only reports what would be deleted."""
    import fnmatch
    sc = scene()
    pat = (pattern if pattern is not None else "*").lower()
    wildcard = any(ch in pat for ch in "*?")
    seen, matches = set(), []
    pool = list(sc.Actors())
    for getter in (sc.Lights, sc.Cameras):
        try:
            pool += list(getter())
        except Exception:
            pass
    for a in pool:
        try:
            key = a.InternalName()
            if key in seen:
                continue
            seen.add(key)
            if a.IsBodyPart():
                continue
            if a.IsLight():
                k = "light"
            elif a.IsCamera():
                k = "camera"
            elif a.IsProp() or a.IsControlProp() or a.IsHairProp():
                k = "prop"
            else:
                continue
            nm = a.Name()
            if nm in ("GROUND", "UNIVERSE", "FocusDistanceControl") or nm.startswith(("Background", "Atmosphere", "Shadow Cam")):
                continue
            if kind and kind != "any" and k != kind:
                continue
            low = nm.lower()
            if not (fnmatch.fnmatchcase(low, pat) if wildcard else pat in low):
                continue
            matches.append((a, nm, k))
        except Exception:
            continue
    deleted = []
    if not dry_run:
        for a, nm, k in matches:
            try:
                a.Delete()
                deleted.append(nm)
            except Exception:
                pass
        if deleted:
            try:
                sc.DrawAll()
            except Exception:
                pass
    return {"matched": [m[1] for m in matches], "deleted": deleted if not dry_run else [],
            "deleted_count": len(deleted), "dry_run": bool(dry_run), "kind": kind}


def actor_duplicate(name, new_name=None, offset=None):
    """Duplicate a prop or figure via the Edit > Duplicate menu command."""
    sc = scene()
    snap = snapshot_actor_names()
    fig_snap = set(f.InternalName() for f in sc.Figures())
    try:
        f = find_figure(name)
        sc.SelectFigure(f)
        is_fig = True
    except ToolError:
        a = find_actor(name)
        sc.SelectActor(a)
        is_fig = False
    api_ui.ui_menu_invoke("Edit > Duplicate Object/Figure")
    sc.ProcessSomeEvents(5)
    res = {}
    if is_fig:
        new = [f for f in sc.Figures() if f.InternalName() not in fig_snap]
        if not new:
            raise ToolError("duplicate produced no new figure")
        nf = new[0]
        if new_name:
            nf.SetName(new_name)
        res["figure"] = nf.Name()
        root = nf.RootActor()
    else:
        new = new_actors_since(snap)
        if not new:
            raise ToolError("duplicate produced no new actor")
        root = new[0]
        if new_name:
            root.SetName(new_name)
        res["actor"] = root.Name()
    if offset:
        for n, v in zip(("xTran", "yTran", "zTran"), offset):
            p = root.Parameter(n)
            p.SetValue(p.Value() + float(v))
    return res


# ---------------------------------------------------------------------------------------------
# figures & poses
# ---------------------------------------------------------------------------------------------

def figure_info(name=None):
    f = find_figure(name)
    d = {"name": f.Name(), "internal": f.InternalName(), "visible": bool(f.Visible()),
         "root": f.RootActor().Name(), "geometry_file": f.GeomFileName(),
         "parts": [a.Name() for a in f.Actors()], "materials": [m.Name() for m in f.Materials()]}
    try:
        d["ik_chains"] = [{"index": i, "name": n, "on": bool(f.IkStatus(i))} for i, n in enumerate(f.IkNames())]
        d["skin_type"] = f.SkinType()
        d["conform_target"] = f.ConformTarget().Name() if f.ConformTarget() else None
        d["subdiv_levels"] = f.NumbSubdivLevels()
    except Exception:
        pass
    d.update(_tf(f.RootActor()))
    return d


def figure_set(name=None, visible=None, rename=None, ik=None, drop_to_floor=False, conform_to=None,
               straighten=False, reset=False, subdiv_levels=None, subdiv_render_levels=None, locked=None):
    f = find_figure(name)
    done = {}
    if visible is not None:
        f.SetVisible(1 if visible else 0); done["visible"] = visible
    if ik:
        names = f.IkNames()
        for k, v in ik.items():
            idx = names.index(k) if isinstance(k, str) and k in names else int(k)
            f.SetIkStatus(idx, 1 if v else 0)
        done["ik"] = ik
    if conform_to:
        f.ConformTo(find_figure(conform_to)); done["conform_to"] = conform_to
    if straighten:
        f.StraightenBody()
    if reset:
        f.Reset()
    if subdiv_levels is not None:
        f.SetNumbSubdivLevels(int(subdiv_levels))
    if subdiv_render_levels is not None:
        f.SetNumbSubdivRenderLevels(int(subdiv_render_levels))
    if locked is not None:
        f.SetLocked(1 if locked else 0)
    if drop_to_floor:
        f.DropToFloor()
    if rename:
        f.SetName(rename); done["renamed_to"] = rename
    scene().DrawAll()
    return {"figure": f.Name(), "applied": done}


def figure_delete(name=None):
    f = find_figure(name)
    n = f.Name()
    f.Delete()
    return {"deleted": n}


def pose_get(figure=None, include_morphs=False, tolerance=1e-4, parts=None):
    """Return every non-default parameter of a figure as {part: {param: value}}."""
    f = find_figure(figure)
    out = {}
    for a in f.Actors():
        if parts and a.Name() not in parts:
            continue
        vals = {}
        for p in a.Parameters():
            try:
                if p.Hidden():
                    continue
                if p.IsMorphTarget() and not include_morphs:
                    continue
                if abs(p.Value() - p.InitValue()) > tolerance:
                    vals[p.Name()] = rnd(p.Value(), 4)
            except Exception:
                pass
        if vals:
            out[a.Name()] = vals
    return {"figure": f.Name(), "pose": out}


def pose_set(figure=None, pose=None, frame=None, keyframe=False, reset_first=False):
    """pose = {"Head": {"xRotate": 10, "yRotate": -20}, "Left Forearm": {"bend": 80}}.

    Names are matched leniently (Poser's dial labels, e.g. 'Bend', 'Twist', 'Side-Side')."""
    f = find_figure(figure)
    sc = scene()
    if reset_first:
        f.Reset()
    if frame is not None and not keyframe:
        sc.SetFrame(int(frame))
    applied, errors = 0, []
    for part, vals in (pose or {}).items():
        try:
            a = find_actor(part, f.Name())
        except ToolError as e:
            errors.append(str(e)); continue
        for pn, v in vals.items():
            try:
                p = find_parm(a, pn)
                if keyframe and frame is not None:
                    p.SetValueFrame(float(v), int(frame))
                else:
                    p.SetValue(float(v))
                    if keyframe:
                        p.AddKeyFrame()
                applied += 1
            except ToolError as e:
                errors.append("%s: %s" % (part, e))
    sc.DrawAll()
    return {"figure": f.Name(), "applied": applied, "errors": errors}


def figure_parts(name=None):
    f = find_figure(name)
    out = []
    for a in f.Actors():
        out.append({"name": a.Name(), "parent": a.Parent().Name() if a.Parent() else None,
                    "dials": [p.Name() for p in a.Parameters() if not p.Hidden() and not p.IsMorphTarget()][:30]})
    return out


# Andy mannequin conventions: right arm raise = Up-Down negative, forward = Back-Front positive;
# left arm raise = Down-Up positive, forward = Front-Back negative; forearm bend = right Bend +, left Bend -.
POSE_PRESETS = {
    "stand": {"description": "Arms relaxed at the sides", "pose": {
        "Right Shoulder": {"Up-Down": 72, "Back-Front": 4}, "Left Shoulder": {"Down-Up": -72, "Front-Back": -4},
        "Right Forearm": {"Bend": 12}, "Left Forearm": {"Bend": -12}}},
    "tpose": {"description": "Arms straight out to the sides (zero pose)", "pose": {}},
    "wave": {"description": "Right hand raised, waving", "pose": {
        "Right Shoulder": {"Up-Down": -82, "Back-Front": 10}, "Right Forearm": {"Bend": 95, "Twist": -20},
        "Left Shoulder": {"Down-Up": -72, "Front-Back": -8}, "Left Forearm": {"Bend": -15},
        "Head": {"Twist": -14, "Side-Side": 6}, "Chest": {"Twist": -8},
        "Left Thigh": {"Side-Side": -4}, "Right Thigh": {"Side-Side": 4}}},
    "cheer": {"description": "Both arms thrown up in a V, head tilted back", "pose": {
        "Right Shoulder": {"Up-Down": -78, "Back-Front": 8}, "Left Shoulder": {"Down-Up": 78, "Front-Back": -8},
        "Right Forearm": {"Bend": 25}, "Left Forearm": {"Bend": -25}, "Head": {"Bend": -10}, "Chest": {"Bend": -4},
                "Left Thigh": {"Side-Side": -5}, "Right Thigh": {"Side-Side": 5}}},
    "point": {"description": "Right arm pointing straight ahead", "pose": {
        "Right Shoulder": {"Up-Down": 15, "Back-Front": 85}, "Right Forearm": {"Bend": 5},
        "Left Shoulder": {"Down-Up": -72, "Front-Back": -4}, "Left Forearm": {"Bend": -12},
        "Head": {"Twist": -10}, "Chest": {"Twist": 8}}},
    "reach": {"description": "Both arms reaching forward", "pose": {
        "Right Shoulder": {"Up-Down": -15, "Back-Front": 80}, "Left Shoulder": {"Down-Up": 15, "Front-Back": -80},
        "Right Forearm": {"Bend": 18}, "Left Forearm": {"Bend": -18}, "Chest": {"Bend": 12}, "Head": {"Bend": -8},
        "Left Thigh": {"Bend": -12}, "Right Thigh": {"Bend": 10}}},
    "think": {"description": "Hand to chin, other arm at the hip", "pose": {
        "Right Shoulder": {"Up-Down": 55, "Back-Front": 30}, "Right Forearm": {"Bend": 130},
        "Left Shoulder": {"Down-Up": -60, "Front-Back": -20}, "Left Forearm": {"Bend": -100},
        "Head": {"Bend": 10, "Twist": 15}, "Chest": {"Bend": 4}}},
    "shrug": {"description": "Both palms up, head tilted", "pose": {
        "Right Shoulder": {"Up-Down": 50, "Back-Front": 25}, "Right Forearm": {"Bend": 85},
        "Left Shoulder": {"Down-Up": -50, "Front-Back": -25}, "Left Forearm": {"Bend": -85},
        "Head": {"Side-Side": 10, "Bend": -4}, "Chest": {"Bend": -3}}},
    "bow": {"description": "Formal bow from the waist", "pose": {
        "Chest": {"Bend": 36}, "Head": {"Bend": 14}, "Hip": {"xRotate": -8},
        "Right Shoulder": {"Up-Down": 68, "Back-Front": 12}, "Left Shoulder": {"Down-Up": -68, "Front-Back": -12},
        "Right Forearm": {"Bend": 20}, "Left Forearm": {"Bend": -20}}},
    "hero": {"description": "Wide power stance, right fist raised, left hand on hip", "pose": {
        "Right Shoulder": {"Up-Down": -70, "Back-Front": 15}, "Right Forearm": {"Bend": 100}, "Right Hand": {"RightGrasp": 1.0},
        "Left Shoulder": {"Down-Up": -55, "Front-Back": -15}, "Left Forearm": {"Bend": -105, "Twist": 20},
        "Chest": {"Bend": -6}, "Head": {"Bend": -6, "Twist": -8},
        "Left Thigh": {"Side-Side": -8}, "Right Thigh": {"Side-Side": 8}}},
    "dance": {"description": "Disco point: one arm up, hip out, knee popped", "pose": {
        "Right Shoulder": {"Up-Down": -75, "Back-Front": 15}, "Right Forearm": {"Bend": 35},
        "Left Shoulder": {"Down-Up": -40, "Front-Back": -40}, "Left Forearm": {"Bend": -85},
        "Chest": {"Twist": 25, "Side-Side": 10}, "Head": {"Twist": -22, "Side-Side": 8}, "Hip": {"yRotate": -15},
        "Left Thigh": {"Bend": -35}, "Left Shin": {"Bend": 45}, "Right Thigh": {"Side-Side": 8}}},
    "sit": {"description": "Seated (thighs and knees at 90 deg), hands on lap", "legs": True, "pose": {
        "Left Thigh": {"Bend": -86, "Side-Side": -8}, "Right Thigh": {"Bend": -86, "Side-Side": 8},
        "Left Shin": {"Bend": 86}, "Right Shin": {"Bend": 86},
        "Right Shoulder": {"Up-Down": 40, "Back-Front": 45}, "Right Forearm": {"Bend": 55},
        "Left Shoulder": {"Down-Up": -40, "Front-Back": -45}, "Left Forearm": {"Bend": -55},
        "Chest": {"Bend": 6}, "Head": {"Bend": 4}}},
    "run": {"description": "Running stride, opposite arm and leg forward", "legs": True, "pose": {
        "Right Shoulder": {"Up-Down": 45, "Back-Front": 60}, "Right Forearm": {"Bend": 95},
        "Left Shoulder": {"Down-Up": -55, "Front-Back": 40}, "Left Forearm": {"Bend": -95},
        "Left Thigh": {"Bend": -55}, "Left Shin": {"Bend": 75}, "Right Thigh": {"Bend": 35}, "Right Shin": {"Bend": 55},
        "Chest": {"Bend": 8, "Twist": 10}, "Head": {"Bend": -8}}},
    "walk": {"description": "Mid-stride walk", "legs": True, "pose": {
        "Left Thigh": {"Bend": -25}, "Left Shin": {"Bend": 15}, "Right Thigh": {"Bend": 20}, "Right Shin": {"Bend": 12},
        "Right Shoulder": {"Up-Down": 60, "Back-Front": -25}, "Right Forearm": {"Bend": 35},
        "Left Shoulder": {"Down-Up": -60, "Front-Back": 25}, "Left Forearm": {"Bend": -35}, "Chest": {"Twist": 6}}},
    "crouch": {"description": "Deep crouch, one hand reaching down", "legs": True, "pose": {
        "Left Thigh": {"Bend": -95}, "Right Thigh": {"Bend": -95}, "Left Shin": {"Bend": 115}, "Right Shin": {"Bend": 115},
        "Left Foot": {"Bend": -25}, "Right Foot": {"Bend": -25}, "Chest": {"Bend": 22}, "Head": {"Bend": -18},
        "Right Shoulder": {"Up-Down": 35, "Back-Front": 55}, "Right Forearm": {"Bend": 25},
        "Left Shoulder": {"Down-Up": -35, "Front-Back": -55}, "Left Forearm": {"Bend": -25}}},
}


def pose_presets():
    """Named poses for the humanoid figure (see pose_preset)."""
    return {k: {"description": v["description"], "uses_leg_dials": bool(v.get("legs")), "pose": v["pose"]}
            for k, v in POSE_PRESETS.items()}


def pose_preset(figure=None, preset="wave", intensity=1.0, reset_first=True):
    """Apply a named pose preset (pose_presets lists them: stand/tpose/wave/cheer/point/reach/think/shrug/bow/hero/
    dance/sit/run/walk/crouch).  `intensity` scales all dial values (e.g. 0.6 for a subtler pose).  Presets that
    bend the legs automatically disable the leg IK chains first."""
    f = find_figure(figure)
    key = str(preset).lower()
    if key not in POSE_PRESETS:
        raise ToolError("unknown pose preset %r. Presets: %s" % (preset, sorted(POSE_PRESETS)))
    spec = POSE_PRESETS[key]
    if spec.get("legs"):
        try:
            names = f.IkNames()
            for nm in ("LeftLeg", "RightLeg"):
                if nm in names:
                    f.SetIkStatus(names.index(nm), 0)
        except Exception:
            pass
    k = float(intensity)
    scaled = {part: {pn: float(pv) * k for pn, pv in dials.items()} for part, dials in spec["pose"].items()}
    res = pose_set(figure=f.Name(), pose=scaled, reset_first=reset_first)
    res["preset"] = key
    res["legs_ik_off"] = bool(spec.get("legs"))
    return res


# ---------------------------------------------------------------------------------------------
# content library
# ---------------------------------------------------------------------------------------------

CAT_DIRS = {"figure": "Character", "character": "Character", "pose": "Pose", "prop": "Props", "props": "Props",
            "light": "Light", "lights": "Light", "camera": "Camera", "cameras": "Camera", "hair": "Hair",
            "hand": "Hand", "face": "Face", "material": "Materials", "materials": "Materials", "scene": "Scene",
            "collections": "Collections"}
EXT_KIND = {".cr2": "figure", ".crz": "figure", ".pz2": "pose", ".p2z": "pose", ".pp2": "prop", ".ppz": "prop",
            ".lt2": "light", ".ltz": "light", ".cm2": "camera", ".cmz": "camera", ".hr2": "hair", ".hrz": "hair",
            ".hd2": "hand", ".hdz": "hand", ".fc2": "face", ".fcz": "face", ".mt5": "materialset",
            ".mz5": "materialset", ".mc6": "materialcollection", ".mcz": "materialcollection",
            ".pz3": "scene", ".pzz": "scene", ".obj": "mesh", ".fbx": "mesh", ".glb": "mesh", ".dae": "mesh",
            ".py": "script", ".png": "preview"}


def _lib_roots(category):
    sub = CAT_DIRS.get((category or "").lower())
    roots = []
    for lib in poser.Libraries():
        for rt in ("Runtime\\Libraries", "Runtime\\libraries"):
            p = os.path.join(lib, rt)
            if os.path.isdir(p):
                roots.append((lib, os.path.join(p, sub) if sub else p))
                break
    return roots


def library_browse(category=None, path="", query=None, limit=200, kinds=None):
    """Browse / search the content libraries.  category: figure|pose|prop|light|camera|hair|hand|face|material|scene."""
    out, dirs = [], set()
    q = query.lower() if query else None
    for lib, root in _lib_roots(category):
        base = os.path.join(root, path) if path else root
        if not os.path.isdir(base):
            continue
        for dp, dn, fn in os.walk(base):
            rel_dir = os.path.relpath(dp, root)
            if not q:
                if dp == base:
                    for d in dn:
                        dirs.add(os.path.normpath(os.path.join(rel_dir, d)).replace(".\\", ""))
                else:
                    pass
            for f in fn:
                ext = os.path.splitext(f)[1].lower()
                kind = EXT_KIND.get(ext)
                if kind in (None, "preview"):
                    continue
                if kinds and kind not in kinds:
                    continue
                if q and q not in f.lower() and q not in rel_dir.lower():
                    continue
                if not q and dp != base:
                    continue
                full = os.path.join(dp, f)
                thumb = os.path.splitext(full)[0] + ".png"
                item = {"name": os.path.splitext(f)[0], "kind": kind, "file": full}
                if os.path.exists(thumb):
                    item["thumbnail"] = thumb
                out.append(item)
    out.sort(key=lambda i: i["file"].lower())
    return {"category": category, "path": path, "folders": sorted(dirs), "count": len(out), "items": out[:limit],
            "truncated": len(out) > limit}


def library_load(path, kind=None, target=None, name=None, position=None, frame=None, material=None, setup_auto=True):
    """Load any library item.  The type is inferred from the extension: figure, pose, prop, light set, camera,
    hair, hand, face, material set/collection, scene (.pz3/.pzz)."""
    sc = scene()
    p = resolve_path(path, must_exist=True)
    ext = os.path.splitext(p)[1].lower()
    kind = kind or EXT_KIND.get(ext)
    snap = snapshot_actor_names()
    fsnap = set(f.InternalName() for f in sc.Figures())
    res = {"loaded": p, "kind": kind}
    if kind == "scene":
        poser.OpenDocument(p)
        return res
    if kind == "figure":
        sc.LoadLibraryFigure(p, 1 if setup_auto else 0)
    elif kind == "prop":
        sc.LoadLibraryProp(p)
    elif kind == "light":
        sc.LoadLibraryLight(p)
    elif kind == "camera":
        sc.LoadLibraryCamera(p)
    elif kind in ("pose", "hair", "hand", "face"):
        if target:
            sc.SelectFigure(find_figure(target))
        if frame is not None:
            sc.SetFrame(int(frame))
        {"pose": sc.LoadLibraryPose, "hair": sc.LoadLibraryHair, "hand": sc.LoadLibraryHand,
         "face": sc.LoadLibraryFace}[kind](p)
    elif kind == "materialset":
        a = find_actor(target) if target else sc.CurrentActor()
        m = [m for m in a.Materials() if (material is None or m.Name() == material)]
        if not m:
            raise ToolError("material not found on actor")
        m[0].LoadMaterialSet(p)
    elif kind == "materialcollection":
        a = find_actor(target) if target else sc.CurrentActor()
        a.LoadMaterialCollection(p)
    elif kind == "mesh":
        return import_model(p, name=name)
    else:
        raise ToolError("don't know how to load %r (kind=%r)" % (p, kind))
    sc.ProcessSomeEvents(3)
    new_fig = [f for f in sc.Figures() if f.InternalName() not in fsnap]
    new = new_actors_since(snap)
    if new_fig:
        nf = new_fig[0]
        if name:
            nf.SetName(name)
        res["figure"] = nf.Name()
        if position:
            for n, v in zip(("xTran", "yTran", "zTran"), position):
                nf.RootActor().Parameter(n).SetValue(float(v))
    elif kind == "prop" and new:
        pr = new[0]
        # the loaded prop is selected; prefer that if it is among the new ones
        cur = sc.CurrentActor()
        if cur is not None and cur.InternalName() in [n.InternalName() for n in new]:
            pr = cur
        if name:
            pr.SetName(name)
        res["actor"] = pr.Name()
        res["new_actors"] = [n.Name() for n in new][:20]
        if position:
            for n, v in zip(("xTran", "yTran", "zTran"), position):
                pr.Parameter(n).SetValue(float(v))
    elif new:
        res["new_actors"] = [n.Name() for n in new][:30]
    sc.DrawAll()
    return res


def import_model(path, name=None, scale_percent=None, place_on_floor=False, centered=False, options=None):
    """Import OBJ / FBX / DXF / COLLADA / LightWave etc. through Poser's importers."""
    sc = scene()
    p = resolve_path(path, must_exist=True)
    ext = os.path.splitext(p)[1].lstrip(".").lower()
    imx = sc.ImExporter()
    opts = imx.ImportOptions(ext, None)
    if scale_percent is not None:
        for k in (poser.kImOptCodePERCENTFIGSIZE,):
            if k in opts:
                opts[k] = float(scale_percent)
    if place_on_floor and poser.kImOptCodePLACEONFLOOR in opts:
        opts[poser.kImOptCodePLACEONFLOOR] = 1
    if centered and poser.kImOptCodeCENTERED in opts:
        opts[poser.kImOptCodeCENTERED] = 1
    if options:
        for k, v in options.items():
            opts[int(k)] = v
    snap = snapshot_actor_names()
    imx.Import(ext, None, p, opts)
    sc.ProcessSomeEvents(3)
    new = new_actors_since(snap)
    if new and name:
        new[0].SetName(name)
    return {"imported": p, "new_actors": [a.Name() for a in new][:30]}


def export_scene(path, format=None, options=None, selection_only=False):
    """Export through Poser's exporters (obj, fbx, glb, dae, dxf, abc, ...)."""
    sc = scene()
    ext = (format or os.path.splitext(path)[1].lstrip(".")).lower()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    imx = sc.ImExporter()
    opts = imx.ExportOptions(ext, None)
    for k, v in (options or {}).items():
        opts[int(k)] = v
    imx.Export(ext, None, os.path.abspath(path), opts)
    return {"exported": os.path.abspath(path), "exists": os.path.exists(path)}


def export_options(format, kind="export"):
    imx = scene().ImExporter()
    d = imx.ExportOptions(format, None) if kind == "export" else imx.ImportOptions(format, None)
    return {str(k): (v if isinstance(v, (int, float, str, bool)) else repr(v)) for k, v in d.items()}


# ---------------------------------------------------------------------------------------------
# lights
# ---------------------------------------------------------------------------------------------

def light_create(kind="spot", name=None, translate=None, rotate=None, color=None, intensity=None,
                 shadow=None, point_at=None):
    sc = scene()
    snap = snapshot_actor_names()
    sc.CreateLight()
    sc.ProcessSomeEvents(2)
    new = [a for a in new_actors_since(snap) if a.IsLight()]
    if not new:
        raise ToolError("no light was created")
    l = new[-1]
    l.SetLightType(LIGHT_TYPES[kind.lower()])
    if name:
        l.SetName(name)
    sc.SelectActor(l)
    return light_set(l.Name(), translate=translate, rotate=rotate, color=color, intensity=intensity,
                     shadow=shadow, point_at=point_at, _created=True)


def light_set(name, kind=None, on=None, color=None, intensity=None, shadow=None, translate=None, rotate=None,
              point_at=None, attenuation=None, angle_start=None, angle_end=None, dist_start=None, dist_end=None,
              shadow_blur=None, shadow_samples=None, shadow_bias=None, atmosphere_strength=None, rename=None,
              ao=None, _created=False):
    l = find_actor(name)
    if not l.IsLight():
        raise ToolError("%s is not a light" % name)
    if kind:
        l.SetLightType(LIGHT_TYPES[kind.lower()])
    if on is not None:
        l.SetLightOn(1 if on else 0)
    if color is not None:
        r, g, b = normalize_color(color)
        l.Parameter("Red").SetValue(r); l.Parameter("Green").SetValue(g); l.Parameter("Blue").SetValue(b)
    if intensity is not None:
        l.Parameter("Intensity").SetValue(float(intensity))
    if shadow is not None:
        l.SetShadow(1 if shadow else 0)
    for pn, v in (("Angle Start", angle_start), ("Angle End", angle_end), ("Dist Start", dist_start),
                  ("Dist End", dist_end)):
        if v is not None:
            l.Parameter(pn).SetValue(float(v))
    if attenuation:
        l.SetLightAttenType(LIGHT_ATTEN[attenuation])
    if shadow_blur is not None:
        l.SetShadowBlurRadius(int(shadow_blur))
    if shadow_samples is not None:
        l.SetShadowSamples(int(shadow_samples))
    if shadow_bias is not None:
        l.SetShadowBiasMin(float(shadow_bias))
    if atmosphere_strength is not None:
        l.SetAtmosphereStrength(float(atmosphere_strength))
    if ao is not None:
        l.SetAmbientOcclusion(1 if ao else 0)
    if translate is not None:
        for n, v in zip(("xTran", "yTran", "zTran"), translate):
            l.Parameter(n).SetValue(float(v))
    if rotate is not None:
        for n, v in zip(("xRotate", "yRotate", "zRotate"), rotate):
            l.Parameter(n).SetValue(float(v))
    if point_at is not None:
        _point_at(l, point_at)
    if rename:
        l.SetName(rename)
    scene().DrawAll()
    return _light_summary(l)


def light_list():
    return [_light_summary(l) for l in scene().Lights()]


# ---------------------------------------------------------------------------------------------
# cameras
# ---------------------------------------------------------------------------------------------

def _point_at(obj, target):
    """Aim a light/actor at an actor name or an [x,y,z] world point (uses a temporary target prop)."""
    if isinstance(target, (list, tuple)):
        from api_mesh import mesh_create
        nm = "__aim_target__"
        mesh_create(nm, [[0, 0, 0], [0.001, 0, 0], [0, 0.001, 0]], [[0, 1, 2]], translate=[float(v) for v in target])
        t = find_actor(nm)
        try:
            obj.PointAt(t)
        finally:
            try:
                t.Delete()
            except Exception:
                pass
    else:
        obj.PointAt(find_actor(target))


def camera_create(kind="dolly", name=None, translate=None, rotate=None, focal=None, look_at=None):
    sc = scene()
    snap = snapshot_actor_names()
    api_ui.ui_menu_invoke("Object > Create Camera > " + ("Dolly" if kind.lower() == "dolly" else "Revolving"))
    sc.ProcessSomeEvents(3)
    new = [a for a in new_actors_since(snap) if a.IsCamera()]
    if not new:
        raise ToolError("camera creation produced no new camera")
    c = new[-1]
    if name:
        c.SetName(name)
    return camera_set(c.Name(), translate=translate, rotate=rotate, focal=focal, look_at=look_at, make_current=True)


def _look_at_angles(pos, target):
    """Yaw/pitch (degrees) so that a Poser camera (looking down -Z at zero rotation) faces target."""
    import math
    dx, dy, dz = [t - p for t, p in zip(target, pos)]
    horiz = math.hypot(dx, dz)
    yaw = math.degrees(math.atan2(-dx, -dz))     # rotation about +Y; zero yaw looks along -Z
    pitch = math.degrees(math.atan2(dy, horiz))  # positive pitch looks up
    return yaw, pitch


def camera_set(name=None, translate=None, rotate=None, look_at=None, focal=None, fstop=None, focus_distance=None,
               near=None, far=None, make_current=False, aperture_blades=None, shutter=None, params=None,
               focus_on=None, rename=None):
    sc = scene()
    c = find_actor(name) if name else sc.CurrentCamera()
    if not c.IsCamera():
        raise ToolError("%s is not a camera" % c.Name())
    has_tran = False
    try:
        has_tran = c.Parameter("xTran") is not None
    except Exception:
        pass
    pos = None
    if translate is not None:
        pos = [float(v) for v in translate]
    elif look_at is not None:
        pos = list(c.WorldDisplacement())
    if rotate is not None:
        rn = ("xRotate", "yRotate", "zRotate") if has_tran else ("xOrbit", "yOrbit", "zOrbit")
        for n, v in zip(rn, rotate):
            c.Parameter(n).SetValue(float(v))
    if look_at is not None:
        yaw, pitch = _look_at_angles(pos, [float(v) for v in look_at])
        if has_tran:
            c.Parameter("yRotate").SetValue(yaw)
            c.Parameter("xRotate").SetValue(pitch)
            c.Parameter("zRotate").SetValue(0.0)
        else:
            c.Parameter("yOrbit").SetValue(yaw)
            c.Parameter("xOrbit").SetValue(pitch)
            c.Parameter("zOrbit").SetValue(0.0)
    if pos is not None:
        if has_tran:
            for n, v in zip(("xTran", "yTran", "zTran"), pos):
                c.Parameter(n).SetValue(v)
        else:
            # dolly camera: world = O + R * dolly (O/R depend on the orbit angles) -> solve for the dolly vector
            def setd(d):
                for n, v in zip(("DollyX", "DollyY", "DollyZ"), d):
                    c.Parameter(n).SetValue(float(v))
                return list(c.WorldDisplacement())
            o = setd((0, 0, 0))
            cols = [[a - b for a, b in zip(setd(e), o)] for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
            diff = [p_ - o_ for p_, o_ in zip(pos, o)]
            d = [sum(cols[i][k] * diff[k] for k in range(3)) for i in range(3)]  # R^T * diff (R orthonormal)
            setd(d)
    if focus_on is not None:
        tgt = find_actor(focus_on)
        t = list(tgt.WorldDisplacement())
        p = list(c.WorldDisplacement())
        dist = sum((a - b) ** 2 for a, b in zip(t, p)) ** 0.5
        c.Parameter("focus_Distance").SetValue(dist)
    for pn, v in (("Focal", focal), ("fStop", fstop), ("focus_Distance", focus_distance), ("hither", near),
                  ("yon", far), ("Aperture Blades", aperture_blades), ("shutter_Close", shutter)):
        if v is not None:
            c.Parameter(pn).SetValue(float(v))
    for k, v in (params or {}).items():
        find_parm(c, k).SetValue(float(v))
    if make_current:
        sc.SetCurrentCamera(c)
    if rename:
        c.SetName(rename)
    sc.DrawAll()
    return _camera_summary(c, sc.CurrentCamera())


def camera_list():
    sc = scene()
    cur = sc.CurrentCamera()
    return [_camera_summary(c, cur) for c in sc.Cameras() if not c.Name().startswith("Shadow Cam")]


def project_point(point):
    """World -> screen projection for the current camera (useful for verifying framing)."""
    x, y, z = scene().WorldToScreen(*[float(v) for v in point])
    return [rnd(x, 2), rnd(y, 2), rnd(z, 3)]


# ---------------------------------------------------------------------------------------------
# animation
# ---------------------------------------------------------------------------------------------

def keyframes_set(actor=None, figure=None, keys=None, interpolation=None):
    """keys = {"yRotate": {"0": 0, "30": 360}, "xTran": {"0": -1, "60": 1}} (frame -> value)."""
    a = find_actor(actor, figure)
    n = 0
    for pn, frames in (keys or {}).items():
        p = find_parm(a, pn)
        for fr, val in frames.items():
            fr = int(fr)
            p.SetValueFrame(float(val), fr)
            p.AddKeyFrame(fr)
            n += 1
        if interpolation and len(frames) > 1:
            fr_ints = sorted(int(k) for k in frames)
            fn = {"linear": p.SetRangeLinear, "spline": p.SetRangeSpline, "constant": p.SetRangeConstant}[interpolation]
            fn(fr_ints[0], fr_ints[-1])
    return {"actor": a.Name(), "keys_set": n}


def keyframes_get(actor=None, figure=None, parameter=None):
    a = find_actor(actor, figure)
    out = {}
    plist = [find_parm(a, parameter)] if parameter else a.Parameters()
    for p in plist:
        try:
            frames = []
            fr = -1
            for _ in range(500):
                nxt = p.NextKeyFrame()
                break
            n = scene().NumFrames()
            frames = [f for f in range(n) if p.HasKeyAtFrame(f)]
            if frames:
                out[p.Name()] = {str(f): rnd(p.ValueFrame(f), 4) for f in frames}
        except Exception:
            pass
    return {"actor": a.Name(), "keys": out}


def keyframes_delete(actor=None, figure=None, parameter=None, frame=None):
    a = find_actor(actor, figure)
    plist = [find_parm(a, parameter)] if parameter else [p for p in a.Parameters()]
    n = 0
    for p in plist:
        try:
            if frame is None:
                for f in range(scene().NumFrames()):
                    if p.HasKeyAtFrame(f):
                        p.DeleteKeyFrame(f); n += 1
            elif p.HasKeyAtFrame(int(frame)):
                p.DeleteKeyFrame(int(frame)); n += 1
        except Exception:
            pass
    return {"deleted": n}


def camera_path(camera=None, positions=None, look_at=None, start=0, end=60, interpolation="spline", make_current=True):
    """Keyframe a camera along a path: positions = [[x,y,z], ...] (PNU world positions), look_at = one [x,y,z] point
    or a list with one point per position.  Keys are spread evenly over frames start..end for position + rotation.
    Works for both dolly and orbiting cameras."""
    import math
    sc = scene()
    c = find_actor(camera) if camera else sc.CurrentCamera()
    if not c.IsCamera():
        raise ToolError("%s is not a camera" % c.Name())
    if not positions or len(positions) < 2:
        raise ToolError("positions needs at least 2 points [[x,y,z], ...]")
    if look_at is None:
        raise ToolError("look_at is required (a point, or one point per position)")
    if isinstance(look_at[0], (list, tuple)):
        looks = [[float(v) for v in p] for p in look_at]
        if len(looks) != len(positions):
            raise ToolError("look_at list must have the same length as positions")
    else:
        looks = [[float(v) for v in look_at]] * len(positions)
    pos = [[float(v) for v in p] for p in positions]
    n = len(pos)
    frames = [int(round(start + (end - start) * i / float(n - 1))) for i in range(n)]
    has_tran = c.Parameter("xTran") is not None

    def setk(pn, frame, val):
        p = c.Parameter(pn)
        if p is None:
            raise ToolError("camera has no parameter %s" % pn)
        p.SetValueFrame(float(val), int(frame))
        p.AddKeyFrame(int(frame))

    if has_tran:
        for i in range(n):
            yaw, pitch = _look_at_angles(pos[i], looks[i])
            for pn, val in zip(("xTran", "yTran", "zTran"), pos[i]):
                setk(pn, frames[i], val)
            for pn, val in zip(("xRotate", "yRotate", "zRotate"), (pitch, yaw, 0.0)):
                setk(pn, frames[i], val)
        rot_names = ("xRotate", "yRotate", "zRotate")
        tr_names = ("xTran", "yTran", "zTran")
    else:
        for i in range(n):
            yaw, pitch = _look_at_angles(pos[i], looks[i])
            for pn, val in zip(("xOrbit", "yOrbit", "zOrbit"), (pitch, yaw, 0.0)):
                c.Parameter(pn).SetValue(float(val))

            def setd(d):
                for pn, val in zip(("DollyX", "DollyY", "DollyZ"), d):
                    c.Parameter(pn).SetValue(float(val))
                return list(c.WorldDisplacement())
            o = setd((0, 0, 0))
            cols = [[a - b for a, b in zip(setd(e), o)] for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
            diff = [p_ - o_ for p_, o_ in zip(pos[i], o)]
            d = [sum(cols[k2][k] * diff[k] for k in range(3)) for k2 in range(3)]
            for pn, val in zip(("DollyX", "DollyY", "DollyZ"), d):
                setk(pn, frames[i], val)
            for pn, val in zip(("xOrbit", "yOrbit", "zOrbit"), (pitch, yaw, 0.0)):
                setk(pn, frames[i], val)
        rot_names = ("xOrbit", "yOrbit", "zOrbit")
        tr_names = ("DollyX", "DollyY", "DollyZ")
    fn = {"linear": "SetRangeLinear", "spline": "SetRangeSpline", "constant": "SetRangeConstant"}.get(interpolation)
    if fn:
        for pn in tr_names + rot_names:
            try:
                getattr(c.Parameter(pn), fn)(frames[0], frames[-1])
            except Exception:
                pass
    if make_current:
        sc.SetCurrentCamera(c)
    sc.DrawAll()
    return {"camera": c.Name(), "frames": frames, "keys": n * 3, "interpolation": interpolation}
