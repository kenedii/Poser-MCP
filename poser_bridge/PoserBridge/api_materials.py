"""Materials & shader trees (FireFly "Poser Surface" tree and SuperFly/Cycles tree live in one ShaderTree)."""
import math
import os

import poser

from api_util import (ToolError, scene, rnd, find_actor, find_figure, normalize_color, resolve_path)

FF = poser.kRenderEngineCodeFIREFLY
CY = poser.kRenderEngineCodeSUPERFLY

T_FLOAT, T_COLOR, T_VECTOR, T_STRING, T_BOOL, T_MENU = 0, 1, 2, 3, 4, 6

IMPORTANT = {
    "poser": ["Diffuse_Color", "Diffuse_Value", "Highlight_Color", "Highlight_Value", "Roughness", "Ambient_Color",
              "Ambient_Value", "Transparency_Max", "Transparency_Min", "Transparency_Falloff", "Translucence_Color",
              "Translucence_Value", "Reflection_Color", "Reflection_Value", "Refraction_Color", "Refraction_Value",
              "Bump", "Displacement"],
    "ccl_PrincipledBsdf": ["Base Color", "Metallic", "Roughness", "IOR", "Alpha", "Normal", "Transmission Weight",
                           "Emission Color", "Emission Strength", "Coat Weight", "Coat Roughness", "Specular IOR Level",
                           "Subsurface Weight", "Sheen Weight", "Anisotropic"],
}

_CAMEL_WORDS = ["Absorption", "Volume", "Add", "Closure", "Ambient", "Occlusion", "Anisotropic", "Bsdf", "Blackbody",
                "Brick", "Texture", "Bright", "Contrast", "Bump", "Camera", "Checker", "Color", "Combine", "Hsv", "Rgb",
                "Xyz", "Diffuse", "Emission", "Environment", "Fresnel", "Gamma", "Geometry", "Glass", "Glossy",
                "Gradient", "Hair", "Info", "Holdout", "Image", "Invert", "Layer", "Weight", "Light", "Falloff", "Path",
                "Magic", "Mapping", "Math", "Mix", "Musgrave", "Noise", "Normal", "Map", "Object", "Refraction",
                "Scatter", "Separate", "Sky", "Subsurface", "Scattering", "Tangent", "Coordinate", "Toon",
                "Translucent", "Transparent", "Uv", "Value", "Vector", "Transform", "Velvet", "Voronoi", "Wavelength",
                "Wave", "Wireframe"]


def _camel(up):
    s, out, i = up.lower(), [], 0
    ws = sorted([w.lower() for w in _CAMEL_WORDS], key=len, reverse=True)
    while i < len(s):
        for w in ws:
            if s.startswith(w, i):
                out.append(w.capitalize()); i += len(w); break
        else:
            out.append(s[i].upper()); i += 1
    return "".join(out)


FIREFLY_NODE_TYPES = ["reflect", "refract", "fresnel", "image_map", "clouds", "noise", "wood", "marble", "fbm",
                      "turbulence", "tile", "weave", "brick", "cellular", "spots", "wave2d", "colorramp", "color_math",
                      "blender", "simple_color", "fresnel_blend", "edge_blend", "velvet", "skin", "hair", "specular",
                      "diffuse", "blinn", "phong", "glossy", "toon", "light", "gather", "sphere_map", "hsv", "gamma",
                      "movie", "granite", "clay"]


def shader_node_types():
    """All node type strings accepted by shader_node_add."""
    cyc = ["ccl_" + _camel(n[len("kNodeTypeCodeCycles"):]) for n in dir(poser) if n.startswith("kNodeTypeCodeCycles")]
    return {"firefly": FIREFLY_NODE_TYPES, "cycles": sorted(set(cyc)) + ["ccl_Mix", "ccl_Value"]}


# ---------------------------------------------------------------------------------------------
# resolving materials
# ---------------------------------------------------------------------------------------------

def _materials(target, material=None, figure=None):
    """target: actor name, 'Figure/Part', or figure name (-> all figure materials). material: name, list or None/'*'."""
    sc = scene()
    mats = None
    owner = None
    if target is None:
        a = sc.CurrentActor()
        mats, owner = a.Materials(), a.Name()
    else:
        fig = None
        if figure is None and "/" not in target:
            for f in sc.Figures():
                if f.Name() == target:
                    fig = f
        if fig is not None:
            mats, owner = fig.Materials(), fig.Name()
        else:
            a = find_actor(target, figure)
            mats, owner = a.Materials(), a.Name()
    if material in (None, "*"):
        sel = list(mats)
    else:
        names = [material] if isinstance(material, str) else list(material)
        sel = [m for m in mats if m.Name() in names]
        if not sel:
            raise ToolError("no material %r on %s. Available: %s" % (material, owner, [m.Name() for m in mats]))
    if not sel:
        raise ToolError("%s has no materials" % owner)
    return sel, owner


def materials_list(target=None, figure=None):
    sel, owner = _materials(target, None, figure)
    out = []
    for m in sel:
        d = {"name": m.Name()}
        try:
            d["diffuse"] = rnd(list(m.DiffuseColor()), 3)
            d["texture"] = m.TextureMapFileName() or None
        except Exception:
            pass
        out.append(d)
    return {"owner": owner, "materials": out}


def _find_node(tree, name):
    for n in tree.Nodes():
        if n.Name() == name or n.InternalName() == name:
            return n
    raise ToolError("no shader node %r. Nodes: %s" % (name, [n.Name() for n in tree.Nodes()]))


def _find_input(node, name):
    for i in node.Inputs():
        if i.InternalName() == name or i.Name() == name:
            return i
    low = name.lower().replace(" ", "").replace("_", "")
    for i in node.Inputs():
        if i.InternalName().lower().replace(" ", "").replace("_", "") == low:
            return i
    raise ToolError("node %r has no input %r. Inputs: %s" % (node.Name(), name, [i.InternalName() for i in node.Inputs()]))


def _val(v):
    if isinstance(v, (tuple, list)):
        return [round(float(x), 4) for x in v]
    if isinstance(v, float):
        return round(v, 4)
    return v


def _set_input(inp, value):
    t = inp.Type()
    if isinstance(value, str) and t != T_STRING:
        if t in (T_COLOR, T_VECTOR):
            value = normalize_color(value)
        else:
            raise ToolError("input %s expects a number" % inp.InternalName())
    if t in (T_COLOR, T_VECTOR):
        if isinstance(value, (int, float)):
            value = [value] * 3
        v = normalize_color(value) if t == T_COLOR else [float(x) for x in value][:3]
        inp.SetColor(*v)
    elif t == T_STRING:
        inp.SetString(resolve_path(str(value)) if value else "")
    else:
        inp.SetFloat(float(value))


def _node_dump(n, all_inputs=False):
    ty = n.Type()
    keep = None if all_inputs else IMPORTANT.get(ty)
    ins = []
    for i in n.Inputs():
        nm = i.InternalName()
        if keep and nm not in keep:
            try:
                if i.InNode() is None:
                    continue
            except Exception:
                continue
        item = {"name": nm, "type": i.Type()}
        try:
            item["value"] = _val(i.Value())
        except Exception:
            pass
        try:
            src = i.InNode()
            if src is not None:
                item["from"] = src.Name()
                try:
                    item["output"] = i.InOutput().InternalName() if hasattr(i.InOutput(), "InternalName") else None
                except Exception:
                    pass
        except Exception:
            pass
        ins.append(item)
    return {"name": n.Name(), "type": ty, "inputs": ins, "outputs": [o.InternalName() for o in n.Outputs()]}


def material_get(target=None, material=None, figure=None, all_inputs=False):
    sel, owner = _materials(target, material, figure)
    out = []
    for m in sel[:12]:
        tree = m.ShaderTree()
        d = {"name": m.Name()}
        try:
            d["legacy"] = {"diffuse": rnd(list(m.DiffuseColor()), 3), "texture": m.TextureMapFileName() or None,
                           "bump_map": m.BumpMapFileName() or None, "bump_strength": rnd(m.BumpStrength(), 3),
                           "reflection_strength": rnd(m.ReflectionStrength(), 3), "ns": rnd(m.Ns(), 3),
                           "transparency_max": rnd(m.TransparencyMax(), 3)}
        except Exception:
            pass
        if tree is not None:
            try:
                d["firefly_root"] = tree.RendererRootNode(FF).Name()
                d["cycles_root"] = tree.RendererRootNode(CY).Name()
            except Exception:
                pass
            d["nodes"] = [_node_dump(n, all_inputs) for n in tree.Nodes()]
        out.append(d)
    return {"owner": owner, "materials": out}


# ---------------------------------------------------------------------------------------------
# generic shader graph editing
# ---------------------------------------------------------------------------------------------

def shader_node_add(target, material, node_type, name=None, inputs=None, connect_to=None, connect_input=None,
                    figure=None):
    """Create a node; optionally set inputs {name: value} and connect its output to node/input."""
    sel, owner = _materials(target, material, figure)
    res = []
    for m in sel:
        tree = m.ShaderTree()
        n = tree.CreateNode(node_type)
        if n is None:
            raise ToolError("unknown node type %r (see shader_node_types)" % node_type)
        if name:
            n.SetName(name)
        for k, v in (inputs or {}).items():
            _set_input(_find_input(n, k), v)
        if connect_to:
            dst = _find_node(tree, connect_to)
            n.ConnectToInput(_find_input(dst, connect_input))
        tree.UpdatePreview()
        res.append({"material": m.Name(), "node": n.Name()})
    return res


def shader_set(target, material, node, inputs, figure=None):
    """Set node inputs: inputs={"Base Color":[1,0,0], "Roughness":0.2}.  `node` may be a node name."""
    sel, owner = _materials(target, material, figure)
    done = 0
    for m in sel:
        tree = m.ShaderTree()
        n = _find_node(tree, node)
        for k, v in inputs.items():
            _set_input(_find_input(n, k), v); done += 1
        tree.UpdatePreview()
    return {"set": done, "materials": [m.Name() for m in sel]}


def shader_connect(target, material, from_node, to_node, to_input, from_output=None, figure=None):
    sel, owner = _materials(target, material, figure)
    for m in sel:
        tree = m.ShaderTree()
        src = _find_node(tree, from_node)
        dst = _find_node(tree, to_node)
        if from_output:
            for idx, o in enumerate(src.Outputs()):
                if o.InternalName() == from_output:
                    src.SetSelectedOutput(idx) if hasattr(src, "SetSelectedOutput") else None
        src.ConnectToInput(_find_input(dst, to_input))
        tree.UpdatePreview()
    return {"connected": "%s -> %s.%s" % (from_node, to_node, to_input)}


def shader_disconnect(target, material, node, input, figure=None):
    sel, owner = _materials(target, material, figure)
    for m in sel:
        tree = m.ShaderTree()
        n = _find_node(tree, node)
        tree.DetachTreeNode(n, _find_input(n, input).InternalName())
        tree.UpdatePreview()
    return {"disconnected": "%s.%s" % (node, input)}


def shader_node_delete(target, material, node, figure=None):
    sel, owner = _materials(target, material, figure)
    for m in sel:
        tree = m.ShaderTree()
        tree.DeleteNode(_find_node(tree, node))
        tree.UpdatePreview()
    return {"deleted": node}


def shader_set_root(target, material, node, engine="cycles", figure=None):
    sel, owner = _materials(target, material, figure)
    for m in sel:
        tree = m.ShaderTree()
        tree.SetRendererRootNode(CY if engine.lower() in ("cycles", "superfly") else FF, _find_node(tree, node))
    return {"root": node}


# ---------------------------------------------------------------------------------------------
# high level material model (writes both FireFly and Cycles graphs)
# ---------------------------------------------------------------------------------------------

def _ff_root(tree):
    r = tree.RendererRootNode(FF)
    if r is None:
        raise ToolError("material has no FireFly root node")
    return r


def _cy_principled(tree):
    """Return (cycles_root, principled_node).  In Poser 14 the SuperFly graph's root *is* the Principled BSDF node
    that sits next to the 'PoserSurface' node, so the common case is simply to find it."""
    root = tree.RendererRootNode(CY)
    n = None
    try:
        if root is not None and root.Type() == "ccl_PrincipledBsdf":
            n = root
    except Exception:
        pass
    if n is None:
        for node in tree.Nodes():
            if node.Type() == "ccl_PrincipledBsdf":
                n = node
                break
    if n is None and root is not None:
        try:
            surf = root.InputByInternalName("Surface")
            if surf is not None and surf.InNode() is not None and surf.InNode().Type() == "ccl_PrincipledBsdf":
                n = surf.InNode()
        except Exception:
            pass
    if n is None:
        n = tree.CreateNode("ccl_PrincipledBsdf")
        try:
            tree.SetRendererRootNode(CY, n)
        except Exception:
            pass
    return root, n


def _ensure_child(tree, parent, input_name, node_type):
    """Make sure `parent.input` is fed by a node of node_type; create if missing."""
    inp = _find_input(parent, input_name)
    try:
        src = inp.InNode()
    except Exception:
        src = None
    if src is not None and src.Type() == node_type:
        return src
    n = tree.CreateNode(node_type)
    n.ConnectToInput(inp)
    return n


def _try(fn, *a):
    try:
        fn(*a)
        return True
    except Exception:
        return False


def _apply_surface(m, p):
    tree = m.ShaderTree()
    ff = _ff_root(tree)
    cy_root, pr = _cy_principled(tree)

    def ffset(name, v):
        _set_input(_find_input(ff, name), v)

    def cyset(name, v):
        if pr is not None:
            _set_input(_find_input(pr, name), v)

    col = normalize_color(p["color"]) if p.get("color") is not None else None
    tex = p.get("texture")
    if tex:
        tex = resolve_path(tex, True)
        # FireFly: image_map -> Diffuse_Color
        im = _ensure_child(tree, ff, "Diffuse_Color", "image_map")
        _set_input(_find_input(im, "Image_Source"), tex)
        if p.get("texture_scale"):
            su = p["texture_scale"]
            su = su if isinstance(su, (list, tuple)) else [su, su]
            _set_input(_find_input(im, "U_Scale"), su[0]); _set_input(_find_input(im, "V_Scale"), su[1])
        if pr is not None:
            ci = _ensure_child(tree, pr, "Base Color", "ccl_ImageTexture")
            _set_input(_find_input(ci, "Image"), tex)
            if p.get("texture_scale"):
                su = p["texture_scale"]
                su = su if isinstance(su, (list, tuple)) else [su, su]
                mp = tree.CreateNode("ccl_Mapping")
                tc = tree.CreateNode("ccl_TextureCoordinate")
                _set_input(_find_input(mp, "Scale"), [su[0], su[1], 1.0])
                for idx, o in enumerate(tc.Outputs()):
                    if o.InternalName() == "UV":
                        tc.SetSelectedOutput(idx)
                tc.ConnectToInput(_find_input(mp, "Vector"))
                mp.ConnectToInput(_find_input(ci, "Vector"))
    elif col is not None:
        ffset("Diffuse_Color", col)
        cyset("Base Color", col)
    if p.get("diffuse") is not None:
        ffset("Diffuse_Value", p["diffuse"])
    if p.get("roughness") is not None:
        r = float(p["roughness"])
        ffset("Roughness", max(0.001, r * 0.5))
        cyset("Roughness", r)
    if p.get("specular") is not None:
        ffset("Highlight_Value", p["specular"])
        cyset("Specular IOR Level", float(p["specular"]) * 0.5)
    if p.get("specular_color") is not None:
        ffset("Highlight_Color", p["specular_color"])
    metallic = p.get("metallic")
    if metallic is not None:
        cyset("Metallic", metallic)
    refl = p.get("reflectivity")
    if refl is None and metallic is not None:
        refl = metallic
    if refl is not None:
        rn = _ensure_child(tree, ff, "Reflection_Color", "reflect")
        ffset("Reflection_Value", refl)
        if col is not None and metallic:
            ffset("Reflection_Color", col)
        if p.get("reflection_blur") is not None:
            _set_input(_find_input(rn, "Diffusion"), p["reflection_blur"])
        if metallic is None and pr is not None:
            cyset("Coat Weight", float(refl))
            cyset("Coat Roughness", 0.0)
    if p.get("opacity") is not None:
        op = float(p["opacity"])
        ffset("Transparency_Max", 1.0 - op)
        cyset("Alpha", op)
    if p.get("transmission") is not None:
        tr = float(p["transmission"])
        cyset("Transmission Weight", tr)
        ior = float(p.get("ior", 1.45))
        cyset("IOR", ior)
        ffset("Refraction_Value", tr)
        rf = _ensure_child(tree, ff, "Refraction_Color", "refract")
        _set_input(_find_input(rf, "Index_of_Refraction"), ior)
        ffset("Transparency_Max", min(0.95, tr * 0.9))
        ffset("Transparency_Min", 0.0)
        ffset("Diffuse_Value", 0.0 if p.get("diffuse") is None else p["diffuse"])
    elif p.get("ior") is not None:
        cyset("IOR", float(p["ior"]))
    if p.get("emission_color") is not None or p.get("emission_strength") is not None:
        ec = normalize_color(p.get("emission_color") or col or [1, 1, 1])
        es = float(p.get("emission_strength", 1.0))
        ffset("Ambient_Color", ec)
        ffset("Ambient_Value", min(1.0, es) if es <= 1 else 1.0)
        cyset("Emission Color", ec)
        cyset("Emission Strength", es)
    etex = p.get("emission_texture")
    if etex:
        etex = resolve_path(etex, True)
        im = _ensure_child(tree, ff, "Ambient_Color", "image_map")
        _set_input(_find_input(im, "Image_Source"), etex)
        ffset("Ambient_Value", 1.0)
        if pr is not None:
            ci = _ensure_child(tree, pr, "Emission Color", "ccl_ImageTexture")
            _set_input(_find_input(ci, "Image"), etex)
            cyset("Emission Strength", float(p.get("emission_strength", 1.0)))
    if p.get("bump") is not None:
        ffset("Bump", p["bump"])
    if p.get("bump_texture"):
        bt = resolve_path(p["bump_texture"], True)
        im = _ensure_child(tree, ff, "Bump", "image_map")
        _set_input(_find_input(im, "Image_Source"), bt)
        if pr is not None:
            bn = _ensure_child(tree, pr, "Normal", "ccl_Bump")
            ci = _ensure_child(tree, bn, "Height", "ccl_ImageTexture")
            _set_input(_find_input(ci, "Image"), bt)
    if p.get("translucence") is not None:
        ffset("Translucence_Value", p["translucence"])
        ffset("Translucence_Color", col or [1, 1, 1])
        cyset("Subsurface Weight", float(p["translucence"]) * 0.5)
    for k, v in (p.get("cycles") or {}).items():
        cyset(k, v)
    for k, v in (p.get("firefly") or {}).items():
        ffset(k, v)
    tree.UpdatePreview()


PRESETS = {
    "chrome": dict(color=[0.92, 0.93, 0.96], diffuse=0.05, metallic=1.0, roughness=0.02, reflectivity=1.0, specular=1.0),
    "mirror": dict(color=[1, 1, 1], diffuse=0.0, metallic=1.0, roughness=0.0, reflectivity=1.0, specular=1.0),
    "dark_chrome": dict(color=[0.35, 0.37, 0.42], diffuse=0.05, metallic=1.0, roughness=0.04, reflectivity=0.9),
    "gold": dict(color=[1.0, 0.78, 0.34], diffuse=0.05, metallic=1.0, roughness=0.12, reflectivity=1.0),
    "copper": dict(color=[0.95, 0.64, 0.54], diffuse=0.05, metallic=1.0, roughness=0.15, reflectivity=0.95),
    "brushed_steel": dict(color=[0.75, 0.76, 0.78], diffuse=0.1, metallic=1.0, roughness=0.35, reflectivity=0.7,
                          reflection_blur=0.3),
    "aluminum": dict(color=[0.91, 0.92, 0.92], diffuse=0.1, metallic=1.0, roughness=0.18, reflectivity=0.9),
    "glass": dict(color=[1, 1, 1], diffuse=0.0, transmission=1.0, ior=1.5, roughness=0.0, reflectivity=0.15),
    "tinted_glass": dict(color=[0.5, 0.8, 1.0], diffuse=0.0, transmission=1.0, ior=1.5, roughness=0.0,
                         reflectivity=0.15),
    "frosted_glass": dict(color=[0.95, 0.98, 1.0], diffuse=0.0, transmission=1.0, ior=1.5, roughness=0.35),
    "plastic": dict(color=[0.8, 0.1, 0.1], diffuse=1.0, metallic=0.0, roughness=0.18, specular=0.7, reflectivity=0.08),
    "glossy_plastic": dict(color=[0.1, 0.4, 0.9], diffuse=1.0, metallic=0.0, roughness=0.05, specular=1.0,
                           reflectivity=0.25),
    "matte": dict(color=[0.6, 0.6, 0.6], diffuse=1.0, metallic=0.0, roughness=0.9, specular=0.0),
    "rubber": dict(color=[0.05, 0.05, 0.05], diffuse=1.0, metallic=0.0, roughness=0.7, specular=0.2),
    "ceramic": dict(color=[0.95, 0.95, 0.92], diffuse=1.0, metallic=0.0, roughness=0.08, reflectivity=0.3),
    "neon": dict(color=[0.1, 1.0, 0.9], diffuse=0.2, emission_color=[0.1, 1.0, 0.9], emission_strength=8.0),
    "emissive": dict(color=[1, 1, 1], diffuse=0.0, emission_color=[1, 1, 1], emission_strength=5.0),
    "hologram": dict(color=[0.2, 0.9, 1.0], diffuse=0.1, opacity=0.45, emission_color=[0.2, 0.9, 1.0],
                     emission_strength=3.0),
    "pearl": dict(color=[0.95, 0.92, 0.98], diffuse=0.8, metallic=0.3, roughness=0.08, reflectivity=0.5),
    "car_paint": dict(color=[0.7, 0.02, 0.05], diffuse=0.8, metallic=0.4, roughness=0.12, reflectivity=0.6),
    "black_gloss": dict(color=[0.01, 0.01, 0.012], diffuse=1.0, metallic=0.0, roughness=0.03, reflectivity=0.6),
    "water": dict(color=[0.08, 0.5, 0.62], diffuse=0.0, transmission=0.92, ior=1.33, roughness=0.03, reflectivity=0.2),
    "wood": dict(color=[0.45, 0.27, 0.12], diffuse=1.0, metallic=0.0, roughness=0.5, specular=0.3, reflectivity=0.06,
                 bump=0.15),
    "carpet": dict(color=[0.32, 0.08, 0.1], diffuse=1.0, metallic=0.0, roughness=0.95, specular=0.0, bump=0.35),
    "skin": dict(color=[0.80, 0.56, 0.44], diffuse=1.0, metallic=0.0, roughness=0.42, specular=0.35,
                 translucence=0.5),
    "latex": dict(color=[0.86, 0.86, 0.88], diffuse=1.0, metallic=0.0, roughness=0.07, specular=1.0,
                  reflectivity=0.25),
    "hair": dict(color=[0.03, 0.025, 0.022], diffuse=1.0, metallic=0.0, roughness=0.32, specular=0.6),
    "velvet": dict(color=[0.45, 0.02, 0.03], diffuse=1.0, metallic=0.0, roughness=0.6, specular=0.15,
                   cycles={"Sheen Weight": 0.8}),
    "beige_plastic": dict(color=[0.78, 0.74, 0.62], diffuse=1.0, metallic=0.0, roughness=0.32, specular=0.45,
                          reflectivity=0.05),
    "clear_plastic": dict(color=[0.55, 0.85, 1.0], diffuse=0.35, metallic=0.0, roughness=0.06, opacity=0.42,
                          reflectivity=0.4, specular=1.0),
    "milk_glass": dict(color=[0.95, 0.97, 1.0], diffuse=0.3, roughness=0.2, transmission=0.8, ior=1.45,
                       reflectivity=0.2),
}


def material_set(target=None, material=None, figure=None, color=None, texture=None, texture_scale=None,
                 diffuse=None, roughness=None, specular=None, specular_color=None, metallic=None,
                 reflectivity=None, reflection_blur=None, opacity=None, transmission=None, ior=None,
                 emission_color=None, emission_strength=None, emission_texture=None, bump=None, bump_texture=None,
                 translucence=None, cycles=None, firefly=None, preset=None):
    """Set high-level surface properties on both render engines at once.

    color/texture -> base color; roughness 0..1; metallic 0..1; reflectivity 0..1 (mirror strength);
    opacity 0..1; transmission 0..1 + ior (glass); emission_color/strength (glow); bump/bump_texture.
    `preset` starts from a named recipe (see material_presets) which the other args then override.
    `cycles` / `firefly` accept raw {input: value} dicts for the Principled / Poser Surface nodes."""
    p = {}
    if preset:
        if preset not in PRESETS:
            raise ToolError("unknown preset %r. Presets: %s" % (preset, sorted(PRESETS)))
        p.update(PRESETS[preset])
    for k, v in (("color", color), ("texture", texture), ("texture_scale", texture_scale), ("diffuse", diffuse),
                 ("roughness", roughness), ("specular", specular), ("specular_color", specular_color),
                 ("metallic", metallic), ("reflectivity", reflectivity), ("reflection_blur", reflection_blur),
                 ("opacity", opacity), ("transmission", transmission), ("ior", ior),
                 ("emission_color", emission_color), ("emission_strength", emission_strength),
                 ("emission_texture", emission_texture), ("bump", bump), ("bump_texture", bump_texture),
                 ("translucence", translucence), ("cycles", cycles), ("firefly", firefly)):
        if v is not None:
            p[k] = v
    if preset in ("neon", "emissive", "hologram") and color is not None and emission_color is None:
        p["emission_color"] = color
    if preset and color is not None and p.get("texture") is None:
        p["color"] = color
    sel, owner = _materials(target, material, figure)
    for m in sel:
        _apply_surface(m, p)
    return {"owner": owner, "materials": [m.Name() for m in sel], "applied": sorted(p)}


def material_presets():
    return {k: v for k, v in PRESETS.items()}


def material_copy(source, source_material, dest, dest_material=None, source_figure=None, dest_figure=None):
    """Copy a material (via temporary material set file) from one object to another."""
    import tempfile
    sm, _ = _materials(source, source_material, source_figure)
    path = os.path.join(tempfile.gettempdir(), "poser_mcp_copy.mt5")
    sm[0].SaveMaterialSet(path)
    dm, _ = _materials(dest, dest_material, dest_figure)
    for m in dm:
        m.LoadMaterialSet(path)
    return {"copied": sm[0].Name(), "to": [m.Name() for m in dm]}


def material_save(target, material, path, figure=None):
    sel, _ = _materials(target, material, figure)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sel[0].SaveMaterialSet(os.path.abspath(path))
    return {"saved": os.path.abspath(path)}


# ---------------------------------------------------------------------------------------------
# world / environment (background + atmosphere trees)
# ---------------------------------------------------------------------------------------------

def _dump_tree(t):
    return [_node_dump(n, True) for n in t.Nodes()]


def world_info():
    sc = scene()
    d = {}
    for label, fn in (("background", sc.BackgroundShaderTree), ("atmosphere", sc.AtmosphereShaderTree)):
        try:
            t = fn()
            d[label] = {"nodes": _dump_tree(t) if t else None}
            try:
                d[label]["firefly_root"] = t.RendererRootNode(FF).Name()
            except Exception:
                pass
            try:
                d[label]["cycles_root"] = t.RendererRootNode(CY).Name()
            except Exception:
                pass
        except Exception as e:
            d[label] = "ERR %r" % e
    d["background_color"] = rnd(list(sc.BackgroundColor()), 3)
    return d


def world_set(background_color=None, sky=None, environment_image=None, environment_strength=None,
              environment_color=None, cycles_inputs=None, background_image=None, cast_light=None, sky_params=None,
              world_color=None):
    """Set the scene background / environment.

    background_color [r,g,b]  — sets viewport/FireFly background color and the Cycles world color.
    environment_image <path>  — HDRI used for Cycles background lighting (equirectangular image).
    sky: 'nishita'|'preetham'|'hosek' — Cycles procedural sky node.
    """
    sc = scene()
    tree = sc.BackgroundShaderTree()
    done = {}
    if background_color is not None:
        c = normalize_color(background_color)
        sc.SetBackgroundColor(*c)
        done["background_color"] = c
        # also push to the Cycles world color node(s)
        for n in tree.Nodes():
            if n.Type() in ("ccl_Background", "ccl_Color"):
                _try(lambda: _set_input(_find_input(n, "Color"), c))
    root = None
    try:
        root = tree.RendererRootNode(CY)
    except Exception:
        pass
    bgnode = None
    for n in tree.Nodes():
        if n.Type().lower().endswith("background") and (n.Type().startswith("ccl") or bgnode is None):
            bgnode = n
    if environment_image:
        p = resolve_path(environment_image, True)
        env = None
        for n in tree.Nodes():
            if n.Type() == "ccl_EnvironmentTexture":
                env = n
        if env is None:
            env = tree.CreateNode("ccl_EnvironmentTexture")
        _set_input(_find_input(env, "Image"), p)
        target = bgnode or root
        if target is not None:
            tgt_in = None
            for nm in ("Color", "Surface"):
                try:
                    tgt_in = _find_input(target, nm); break
                except ToolError:
                    pass
            if tgt_in is not None:
                env.ConnectToInput(tgt_in)
        done["environment_image"] = p
    if sky:
        skyn = None
        for n in tree.Nodes():
            if n.Type() == "ccl_SkyTexture":
                skyn = n
        if skyn is None:
            skyn = tree.CreateNode("ccl_SkyTexture")
        sky_type = {"preetham": 0, "hosek": 1, "nishita": 2}.get(str(sky).lower())
        if sky_type is not None:
            _try(lambda: _set_input(_find_input(skyn, "SkyType"), float(sky_type)))
        for k, val in (sky_params or {}).items():
            _try(lambda: _set_input(_find_input(skyn, k), val))
        target = bgnode or root
        for nm in ("Color", "Surface"):
            try:
                skyn.ConnectToInput(_find_input(target, nm)); break
            except ToolError:
                pass
        done["sky"] = sky
    if world_color is not None and bgnode is not None:
        wc = normalize_color(world_color)
        _try(lambda: _find_input(bgnode, "Color").Disconnect())
        _set_input(_find_input(bgnode, "Color"), wc)
        done["world_color"] = wc
    if (cast_light or (cast_light is None and (sky or environment_image or world_color is not None))) and bgnode is not None:
        _try(lambda: _set_input(_find_input(bgnode, "Cast_Light"), 1.0))
        done["cast_light"] = True
    elif cast_light is False and bgnode is not None:
        _try(lambda: _set_input(_find_input(bgnode, "Cast_Light"), 0.0))
        done["cast_light"] = False
    if environment_strength is not None and bgnode is not None:
        _try(lambda: _set_input(_find_input(bgnode, "Strength"), float(environment_strength)))
        done["environment_strength"] = environment_strength
    for k, v in (cycles_inputs or {}).items():
        node, inp = k.split(".", 1)
        _set_input(_find_input(_find_node(tree, node), inp), v)
    if background_image:
        sc.SetBackgroundImage(resolve_path(background_image, True)); done["background_image"] = background_image
    try:
        tree.UpdatePreview()
        sc.UpdateBGPreview()
    except Exception:
        pass
    return done


def world_gradient(top=(0.02, 0.02, 0.08), horizon=(1.0, 0.4, 0.3), bottom=(0.02, 0.02, 0.03),
                   strength=1.0, sun=None, glow=None, stars=0, star_brightness=1.0, path=None, cast_light=True,
                   width=512, height=256, seed=1):
    """Procedural equirectangular sky gradient, saved as an image and set as the Cycles environment.

    top / horizon / bottom: [r,g,b] colors (zenith, horizon band, nadir).
    sun: {"azimuth": deg (0..360), "elevation": deg, "color": [r,g,b], "size": deg, "glow": 0..1} draws a sun disc + halo.
    glow: [r,g,b] extra bright band hugging the horizon.  stars: number of stars above the horizon.
    The image is written to `path` (default: a temp file) and fed to world_set(environment_image=...).
    In SuperFly/Cycles the sky is both visible in the background and lights the scene (cast_light).
    """
    import tempfile
    import numpy as np
    from PIL import Image
    W, H = int(width), int(height)
    top, horizon, bottom = normalize_color(top), normalize_color(horizon), normalize_color(bottom)
    jj = np.arange(H, dtype=float)[:, None]
    ii = np.arange(W, dtype=float)[None, :]
    el = (0.5 - (jj + 0.5) / H) * np.pi          # +pi/2 zenith ... -pi/2 nadir
    az = ((ii + 0.5) / W) * 2 * np.pi
    t = np.clip(np.abs(el) / (np.pi / 2), 0, 1)
    img = np.zeros((H, W, 3), dtype=float)
    for c in range(3):
        img[:, :, c] = np.where(el >= 0, horizon[c] * (1 - t) + top[c] * t, horizon[c] * (1 - t) + bottom[c] * t)
    if glow is not None:
        g = np.array(normalize_color(glow), dtype=float)
        w = np.exp(-(el / 0.20) ** 2) * 0.7
        img = img * (1 - w[:, :, None]) + g[None, None, :] * w[:, :, None]
    if sun:
        saz = math.radians(float(sun.get("azimuth", 180.0)))
        sel = math.radians(float(sun.get("elevation", 12.0)))
        sc = np.array(normalize_color(sun.get("color", [1.0, 0.92, 0.78])), dtype=float)
        size = math.radians(float(sun.get("size", 6.0)))
        halo = float(sun.get("glow", 0.45))
        dx = np.cos(el) * np.cos(az); dy = np.sin(el) + 0 * az; dz = np.cos(el) * np.sin(az)
        dot = dx * math.cos(sel) * math.cos(saz) + dy * math.sin(sel) + dz * math.cos(sel) * math.sin(saz)
        ang = np.arccos(np.clip(dot, -1.0, 1.0))
        disc = np.clip((size - ang) / (size * 0.12 + 1e-6), 0, 1)
        hw = np.exp(-(ang / (size * 4.0)) ** 2) * halo
        env = np.clip(disc * 1.6 + hw, 0, 1.5)
        img = img * (1 - np.clip(env, 0, 1)[:, :, None] * 0.85) + sc[None, None, :] * env[:, :, None]
    img = np.clip(img, 0, 1)
    if stars:
        rng = np.random.RandomState(int(seed))
        n = int(stars)
        cols = rng.randint(0, W, n)
        rows = (rng.rand(n) ** 1.4 * (H * 0.46)).astype(int)
        for r, c in zip(rows, cols):
            b = float(star_brightness) * rng.uniform(0.45, 1.0)
            img[r, c] = np.clip(img[r, c] + b * rng.uniform(0.85, 1.0) * np.array([1.0, 0.97, 0.92]), 0, 1)
            if r + 1 < H and rng.rand() < 0.3:
                img[r + 1, c] = np.clip(img[r + 1, c] + b * 0.4, 0, 1)
    path = os.path.abspath(path) if path else os.path.join(tempfile.gettempdir(), "poser_world_gradient.jpg")
    if not os.path.isdir(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    Image.fromarray((img * 255).astype("uint8")).save(path, quality=93)
    res = world_set(environment_image=path, environment_strength=float(strength), cast_light=cast_light)
    return {"path": path, "world": res}
