"""Shared helpers for the PoserBridge API modules."""
import math
import os

import poser


class ToolError(Exception):
    """Raised for user-facing errors (bad names, missing files...)."""


def scene():
    try:
        return poser.Scene()
    except Exception as e:
        raise ToolError("Poser has no active scene yet (%s). Use poser_status / scene_new / ui_dismiss_launcher." % e)


def rnd(x, n=5):
    if isinstance(x, (list, tuple)):
        return [rnd(v, n) for v in x]
    if isinstance(x, float):
        return round(x, n)
    return x


# ---------------------------------------------------------------------------------------------
# finding things
# ---------------------------------------------------------------------------------------------

def all_figures():
    return list(scene().Figures())


def find_figure(name):
    if name is None:
        f = scene().CurrentFigure()
        if f is None:
            raise ToolError("no figure selected")
        return f
    sc = scene()
    try:
        f = sc.Figure(name)
        if f is not None:
            return f
    except Exception:
        pass
    for f in sc.Figures():
        if f.Name() == name or f.InternalName() == name:
            return f
    names = [f.Name() for f in sc.Figures()]
    raise ToolError("no figure named %r. Figures: %s" % (name, names))


def all_actor_objects(include_figure_parts=True):
    """Scene-level actors (props, lights, cameras, ...) plus (optionally) all figure body parts."""
    sc = scene()
    seen = set()
    out = []
    for a in sc.Actors():
        out.append(a)
        seen.add(a.InternalName())
    if include_figure_parts:
        for f in sc.Figures():
            for a in f.Actors():
                if a.InternalName() not in seen:
                    out.append(a)
                    seen.add(a.InternalName())
    return out


def find_actor(name=None, figure=None):
    """Resolve an actor by name.  Accepts "Figure/Part", plain names, or internal names.

    `name=None` returns the currently selected actor."""
    sc = scene()
    if name is None:
        a = sc.CurrentActor()
        if a is None:
            raise ToolError("no actor selected")
        return a
    if figure is None and "/" in name:
        figure, name = name.split("/", 1)
    if figure is not None:
        f = find_figure(figure)
        for getter in (f.Actor, f.ActorByInternalName):
            try:
                a = getter(name)
                if a is not None:
                    return a
            except Exception:
                pass
        for a in f.Actors():
            if a.Name().lower() == name.lower():
                return a
        raise ToolError("figure %r has no part %r. Parts: %s" % (figure, name, [a.Name() for a in f.Actors()]))
    for getter in (sc.Actor, sc.ActorByInternalName):
        try:
            a = getter(name)
            if a is not None:
                return a
        except Exception:
            pass
    acts = all_actor_objects()
    for a in acts:
        if a.Name() == name or a.InternalName() == name:
            return a
    lname = name.lower()
    for a in acts:
        if a.Name().lower() == lname:
            return a
    cands = [a.Name() for a in acts if lname in a.Name().lower()][:15]
    raise ToolError("no actor named %r.%s" % (name, (" Similar: %s" % cands) if cands else
                                              " Use scene_info to list objects."))


def actor_kind(a):
    try:
        if a.IsCamera():
            return "camera"
        if a.IsLight():
            return "light"
        if a.IsBodyPart():
            return "bodypart"
        if a.IsDeformer():
            return "deformer"
        if a.IsMeasurement():
            return "measurement"
        if a.IsHairProp():
            return "hair"
        if a.IsControlProp():
            return "controlprop"
        if a.IsProp():
            return "prop"
        if a.IsZone():
            return "zone"
    except Exception:
        pass
    return "actor"


def find_parm(actor, pname):
    try:
        p = actor.Parameter(pname)
        if p is not None:
            return p
    except Exception:
        pass
    low = pname.lower().replace(" ", "")
    for p in actor.Parameters():
        if p.Name().lower().replace(" ", "") == low or p.InternalName().lower() == low:
            return p
    raise ToolError("actor %r has no parameter %r. Use actor_parameters to list them." % (actor.Name(), pname))


def parm_info(p, with_range=True):
    d = {"name": p.Name(), "value": rnd(p.Value())}
    if with_range:
        try:
            d["min"], d["max"] = rnd(p.MinValue()), rnd(p.MaxValue())
        except Exception:
            pass
    try:
        if p.Hidden():
            d["hidden"] = True
    except Exception:
        pass
    try:
        if p.IsMorphTarget():
            d["morph"] = True
    except Exception:
        pass
    return d


def snapshot_actor_names():
    return set(a.InternalName() for a in all_actor_objects())


def new_actors_since(snapshot):
    return [a for a in all_actor_objects() if a.InternalName() not in snapshot]


def normalize_color(c):
    """Accept [r,g,b] (0-1 or 0-255), '#rrggbb', or color names."""
    if c is None:
        return None
    if isinstance(c, str):
        s = c.strip().lstrip("#")
        names = {"white": "ffffff", "black": "000000", "red": "ff0000", "green": "00ff00", "blue": "0000ff",
                 "yellow": "ffff00", "cyan": "00ffff", "magenta": "ff00ff", "orange": "ff8000",
                 "pink": "ff69b4", "purple": "8000ff", "gray": "808080", "grey": "808080"}
        s = names.get(s.lower(), s)
        if len(s) == 6:
            return [int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        raise ToolError("bad color %r" % c)
    c = [float(x) for x in c][:3]
    if max(c) > 1.0:
        c = [x / 255.0 for x in c]
    return c


def resolve_path(path, must_exist=False):
    if path is None:
        return None
    p = os.path.normpath(path)
    if not os.path.isabs(p):
        # try libraries
        for lib in poser.Libraries():
            q = os.path.join(lib, p)
            if os.path.exists(q):
                p = q
                break
    if must_exist and not os.path.exists(p):
        raise ToolError("file not found: %s" % p)
    return p


def set_attrs(obj, values, prefix="Set"):
    """Call obj.SetX(v) for each {"X": v}.  Returns applied/skipped lists."""
    applied, errors = {}, {}
    for k, v in (values or {}).items():
        fn = getattr(obj, prefix + k, None)
        if fn is None:
            errors[k] = "no such setter %s%s" % (prefix, k)
            continue
        try:
            if isinstance(v, (list, tuple)):
                fn(*v)
            else:
                fn(v)
            applied[k] = v
        except Exception as e:
            errors[k] = repr(e)
    return applied, errors


def get_attrs(obj, names=None):
    """Call zero-arg getters of obj (names given or all that have a matching SetX)."""
    out = {}
    if names is None:
        names = [n for n in dir(obj) if n.startswith("Set")]
        names = [n[3:] for n in names if hasattr(obj, n[3:])]
    for n in names:
        fn = getattr(obj, n, None)
        if fn is None:
            continue
        try:
            out[n] = rnd(fn())
        except Exception:
            pass
    return out


def deg(x):
    return math.degrees(x)


def rad(x):
    return math.radians(x)
