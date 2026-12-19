"""Helper layer for example scenes. Author in METERS; K converts to Poser units (PNU, 1 PNU = 8 ft)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poser_mcp"))
from client import PoserClient
C = PoserClient()
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders"))
K = 1 / 2.44
NOSCALE = {"segments", "rings", "seg_x", "seg_z", "sides", "uv_repeat", "seed", "octaves", "frequency", "closed_ends",
           "cap", "angle", "profile", "outline", "path"}
def v(x): return None if x is None else [float(a) * K for a in x]
def call(fn, **kw): return C.call(fn, **kw)
def reload_api():
    import subprocess
    return C.reload()
def prim(kind, name, t=None, r=None, s=None, params=None, material="Surface", smooth=True, **mat):
    pp = {k: (a * K if isinstance(a, (int, float)) and k not in NOSCALE else a) for k, a in (params or {}).items()}
    if "profile" in pp: pp["profile"] = [[a * K, b * K] for a, b in pp["profile"]]
    if "outline" in pp: pp["outline"] = [[a * K, b * K] for a, b in pp["outline"]]
    if "path" in pp: pp["path"] = [[a * K for a in p] for p in pp["path"]]
    res = call("mesh_primitive", kind=kind, name=name, material=material, translate=v(t), rotate=r, scale=s, params=pp, smooth=smooth)
    if mat: call("material_set", target=name, **mat)
    return res
def mat(name, **kw): return call("material_set", target=name, **kw)
def light(kind, name, translate=None, point_at=None, **kw):
    return call("light_create", kind=kind, name=name, translate=v(translate), point_at=v(point_at) if isinstance(point_at, (list, tuple)) else point_at, **kw)
def cam(translate, look_at, focal=40, name="Main Camera", **kw):
    return call("camera_set", name=name, translate=v(translate), look_at=v(look_at), focal=focal, make_current=True, **kw)
def render(name, w=1280, h=960, samples=60, engine="superfly", **kw):
    p = os.path.join(OUT, name + ".png")
    return call("render", path=p, engine=engine, width=w, height=h, superfly={"PixelSamples": samples}, **kw)
def preview(name="_preview", w=800, h=600, camera=None):
    p = os.path.join(OUT, name + ".png")
    return call("render_preview", path=p, width=w, height=h, camera=camera)

ANDY = r"X:\coding_projects\software-mcps\Poser 14.0.516\Poser 14 Content\Runtime\Libraries\Character\Figures\Mannequins\Andy P13.crz"
def new_scene(figure=True):
    call("scene_new")
    if figure:
        call("library_load", path=ANDY)
        call("figure_set", name="Andy2", drop_to_floor=True)
def checker(name, c1=(0.02, 0.02, 0.03), c2=(0.9, 0.9, 0.95), scale=20.0, preset="glossy_plastic", **kw):
    mat(name, preset=preset, **kw)
    call("shader_node_add", target=name, material="Surface", node_type="ccl_CheckerTexture",
         inputs={"Color1": list(c1), "Color2": list(c2), "Scale": scale},
         connect_to="PrincipledBsdf", connect_input="Base Color")
    call("shader_connect", target=name, material="Surface", from_node="CheckerTexture", to_node="PoserSurface", to_input="Diffuse_Color")
def world(**kw): return call("world_set", **kw)
def pose(pose, figure="Andy2", **kw): return call("pose_set", figure=figure, pose=pose, **kw)
def part_pos(part, figure="Andy2"):
    r = call("actor_info", name=part, figure=figure); return r.get("world_position") or r.get("translate")

def center_of(part, figure="Andy2"):
    return [c / K for c in call("actor_info", name=part, figure=figure)["bounds"]["center"]]
