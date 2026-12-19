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
    if os.environ.get("SHOT"):     # video driver builds the scene only, then renders frames itself
        return {"seconds": 0, "skipped": True}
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

# ---------------- bulk geometry (build in Python, send as few big meshes) ----------------
import random as rmod
class Geo:
    """Accumulates verts/faces in meters; flush() sends one mesh (scaled to PNU)."""
    def __init__(self): self.v = []; self.f = []
    def box(self, cx, cy, cz, sx, sy, sz, rot=0.0, bottom=True):
        c, s = math.cos(rot), math.sin(rot); b = len(self.v)
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                for dz in (-.5, .5):
                    x, z = dx * sx, dz * sz
                    self.v.append([cx + x * c - z * s, cy + dy * sy, cz + x * s + z * c])
        i = lambda a: b + a   # index = dx*4+dy*2+dz
        for q in ([0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]):
            self.f.append([i(k) for k in q])
    def quad(self, p0, p1, p2, p3):
        b = len(self.v); self.v += [list(p0), list(p1), list(p2), list(p3)]; self.f.append([b, b+1, b+2, b+3])
    def sphere(self, cx, cy, cz, r, seg=8, rings=5):
        b = len(self.v)
        for j in range(rings + 1):
            th = math.pi * j / rings
            for i in range(seg):
                ph = 2 * math.pi * i / seg
                self.v.append([cx + r * math.sin(th) * math.cos(ph), cy + r * math.cos(th), cz + r * math.sin(th) * math.sin(ph)])
        for j in range(rings):
            for i in range(seg):
                a = b + j * seg + i; n = b + j * seg + (i + 1) % seg
                self.f.append([a, n, n + seg, a + seg])
    def count(self): return len(self.f)
    def flush(self, name, material="Surface", **mat):
        if not self.f: return
        verts = [[x * K, y * K, z * K] for x, y, z in self.v]
        call("mesh_create", name=name, vertices=verts, faces=self.f, materials=[material], smooth=False)
        if mat: call("material_set", target=name, **mat)
        n = len(self.f); self.v = []; self.f = []; return n
