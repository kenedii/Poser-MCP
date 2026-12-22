"""Helper layer for example scenes. Author in METERS; K converts to Poser units (PNU, 1 PNU = 8 ft)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poser_mcp"))
from client import PoserClient
C = PoserClient()
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders"))
K = 1 / 2.44
NOSCALE = {"segments", "rings", "seg_x", "seg_z", "sides", "uv_repeat", "seed", "octaves", "frequency", "closed_ends",
           "cap", "angle", "profile", "outline", "path", "steps", "tiles_x", "tiles_z", "alternate"}
def v(x): return None if x is None else [float(a) * K for a in x]
def call(fn, **kw): return C.call(fn, **kw)
def reload_api():
    import subprocess
    return C.reload()
def prim(kind, name, t=None, r=None, s=None, params=None, material="Surface", smooth=True, **mat):
    pp = {}
    for k, a in (params or {}).items():
        if isinstance(a, (int, float)) and not isinstance(a, bool) and k not in NOSCALE:
            pp[k] = a * K
        else:
            pp[k] = a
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
def render(name, w=1024, h=768, samples=32, engine="superfly", **kw):
    if os.environ.get("SHOT"):     # video driver builds the scene only, then renders frames itself
        return {"seconds": 0, "skipped": True}
    p = os.path.join(OUT, name + ".png")
    # Keep a complete, explicit set on every render: Poser's defaults (MaxBounces 3 / DiffuseBounces 1 /
    # SampleAllLights off) made SuperFly pathologically slow or single-threaded on some scenes.
    opts = {"PixelSamples": samples, "MaxBounces": 8, "DiffuseBounces": 4, "GlossyBounces": 4,
            "TransmissionBounces": 8, "MaxTransparentBounces": 8,
            "SampleAllLightsDirect": 1, "SampleAllLightsIndirect": 1, "ProgressiveRefinement": 1}
    _sf = kw.pop("superfly", None)
    if isinstance(_sf, dict):
        opts.update(_sf)
    return call("render", path=p, engine=engine, width=w, height=h, superfly=opts, **kw)
def preview(name="_preview", w=800, h=600, camera=None):
    p = os.path.join(OUT, name + ".png")
    return call("render_preview", path=p, width=w, height=h, camera=camera)

ANDY = r"X:\coding_projects\software-mcps\Poser 14.0.516\Poser 14 Content\Runtime\Libraries\Character\Figures\Mannequins\Andy P13.crz"
FIG = "Andy2"
def new_scene(figure=True):
    call("scene_new")
    if figure:
        call("library_load", path=ANDY)
        call("figure_set", name=FIG, drop_to_floor=True)
def checker(name, c1=(0.02, 0.02, 0.03), c2=(0.9, 0.9, 0.95), scale=20.0, preset="glossy_plastic", **kw):
    mat(name, preset=preset, **kw)
    call("shader_node_add", target=name, material="Surface", node_type="ccl_CheckerTexture",
         inputs={"Color1": list(c1), "Color2": list(c2), "Scale": scale},
         connect_to="PrincipledBsdf", connect_input="Base Color")
    call("shader_connect", target=name, material="Surface", from_node="CheckerTexture", to_node="PoserSurface", to_input="Diffuse_Color")
def world(**kw): return call("world_set", **kw)
def pose(pose, figure=FIG, **kw): return call("pose_set", figure=figure, pose=pose, **kw)
def pose_preset(name="wave", figure=FIG, **kw): return call("pose_preset", figure=figure, preset=name, **kw)
def pose_free(p, figure=FIG):
    """Reset the figure, disable leg IK, then apply a custom pose dict (leg bends work)."""
    pose_preset("crouch", figure=figure, intensity=0.0)
    return pose(p, figure=figure)
def actor_pose(name, translate=None, rotate=None, figure=FIG):
    return call("actor_set", name=name, figure=figure, translate=v(translate), rotate=rotate)
def part_pos(part, figure=FIG):
    r = call("actor_info", name=part, figure=figure); return r.get("world_position") or r.get("translate")

def center_of(part, figure=FIG):
    return [c / K for c in call("actor_info", name=part, figure=figure)["bounds"]["center"]]

def drop(): call("figure_set", name=FIG, drop_to_floor=True)

# ---------------- shorthand primitives (meters) ----------------
def box(name, x, y, z, sx, sy, sz, ry=0.0, rx=0.0, rz=0.0, preset=None, smooth=False, **mat_kw):
    """Box centered at (x,y,z).  `preset` or material kwargs are applied."""
    r = [rx, ry, rz] if (rx or ry or rz) else None
    res = prim("box", name, t=[x, y, z], r=r, params={"sx": sx, "sy": sy, "sz": sz}, smooth=smooth)
    if preset or mat_kw: mat(name, **({"preset": preset} if preset else {}), **mat_kw)
    return res
def cyl(name, x, y, z, r, h, segments=32, r_top=None, preset=None, rx=0.0, ry=0.0, rz=0.0, cap=True, smooth=True, **mat_kw):
    """Cylinder/cone: base center at (x,y,z) (y is the bottom), extends +h along local Y before rotation."""
    p = {"radius": r, "height": h, "segments": segments, "cap": cap}
    if r_top is not None: p["radius_top"] = r_top
    rot = [rx, ry, rz] if (rx or ry or rz) else None
    res = prim("cylinder", name, t=[x, y, z], r=rot, params=p, smooth=smooth)
    if preset or mat_kw: mat(name, **({"preset": preset} if preset else {}), **mat_kw)
    return res
def sph(name, x, y, z, r, segments=32, rings=16, preset=None, smooth=True, **mat_kw):
    res = prim("sphere", name, t=[x, y, z], params={"radius": r, "segments": segments, "rings": rings}, smooth=smooth)
    if preset or mat_kw: mat(name, **({"preset": preset} if preset else {}), **mat_kw)
    return res
def tor(name, x, y, z, R, r, segments=48, sides=16, rot=None, preset=None, **mat_kw):
    res = prim("torus", name, t=[x, y, z], r=rot, params={"major": R, "minor": r, "segments": segments, "sides": sides})
    if preset or mat_kw: mat(name, **({"preset": preset} if preset else {}), **mat_kw)
    return res
def panel(name, x, y, z, w, d, rot=(0, 0, 0), color=(1, 1, 1), strength=5.0, preset="emissive", **mat_kw):
    """Emissive plane (softbox / light panel).  Default rot (0,0,0) lies flat facing up; (90,0,0) stands up facing +Z."""
    res = prim("plane", name, t=[x, y, z], r=list(rot), params={"width": w, "depth": d}, smooth=False)
    mat(name, **(dict(preset=preset, emission_color=list(color), emission_strength=strength) if preset in ("emissive", "neon", "hologram") else {"preset": preset}), **mat_kw)
    return res
def side_panels(prefix, y=2.5, z=2.5, dist=4.5, size=4.0, colors=((1.0, 0.88, 1.0), (0.85, 0.95, 1.0)), strength=6.0):
    """Left/right tall emissive softboxes (classic reflection panels for chrome robots)."""
    panel(prefix + "L", -dist, y, z, size, size, rot=(0, 65, 90), color=colors[0], strength=strength)
    panel(prefix + "R", dist, y, z, size, size, rot=(0, -65, -90), color=colors[1], strength=strength)

# ---------------- rounded helper: sky / environment gradients ----------------
def env_sky(name, top=(0.02, 0.02, 0.08), horizon=(1.0, 0.4, 0.3), bottom=(0.02, 0.02, 0.03), strength=1.0,
            sun=None, glow=None, stars=0, star_brightness=1.0, cast_light=True):
    """Generate an equirectangular gradient sky JPG (renders/env/<name>.jpg) and set it as the Scene environment."""
    from PIL import Image
    W, H = 1024, 512
    folder = os.path.join(OUT, "env"); os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".jpg")
    rad = math.radians
    s_az = rad(float(sun.get("azimuth", 180.0))) if sun else 0.0
    s_el = rad(float(sun.get("elevation", 12.0))) if sun else 0.0
    s_size = rad(float(sun.get("size", 6.0))) if sun else 0.1
    s_col = sun.get("color", [1.0, 0.92, 0.78]) if sun else [1, 1, 1]
    s_glow = float(sun.get("glow", 0.45)) if sun else 0.0
    g_col = glow if glow else [0, 0, 0]
    # per-row base gradient (vertical), then per-pixel sun glow only when a sun is given
    rows = []
    for j in range(H):
        el = (0.5 - (j + 0.5) / H) * math.pi
        t = min(1.0, abs(el) / (math.pi / 2))
        if el >= 0:
            base = [horizon[c] * (1 - t) + top[c] * t for c in range(3)]
        else:
            base = [horizon[c] * (1 - t) + bottom[c] * t for c in range(3)]
        if glow:
            w = math.exp(-(el / 0.20) ** 2) * 0.7
            base = [base[c] * (1 - w) + g_col[c] * w for c in range(3)]
        rows.append(base)
    im = Image.new("RGB", (W, H))
    px = im.load()
    if sun:
        ce = math.cos(s_el) * math.cos(s_az); se = math.sin(s_el); sn = math.cos(s_el) * math.sin(s_az)
        for j in range(H):
            el = (0.5 - (j + 0.5) / H) * math.pi
            cel, sel = math.cos(el), math.sin(el)
            base = rows[j]
            for i in range(W):
                az = ((i + 0.5) / W) * 2 * math.pi
                dot = cel * math.cos(az) * ce + sel * se + cel * math.sin(az) * sn
                dot = max(-1.0, min(1.0, dot))
                ang = math.acos(dot)
                disc = max(0.0, min(1.0, (s_size - ang) / (s_size * 0.12 + 1e-6)))
                hw = math.exp(-(ang / (s_size * 4.0)) ** 2) * s_glow
                env = min(1.5, disc * 1.6 + hw)
                k = min(1.0, env) * 0.85
                px[i, j] = tuple(int(255 * max(0.0, min(1.0, base[c] * (1 - k) + s_col[c] * env))) for c in range(3))
    else:
        for j in range(H):
            c = tuple(int(255 * max(0.0, min(1.0, x))) for x in rows[j])
            for i in range(W):
                px[i, j] = c
    if stars:
        import random as _r
        R = _r.Random(7)
        for _ in range(int(stars)):
            i = R.randrange(W); j = int(R.random() ** 1.4 * (H * 0.46)); b = star_brightness * R.uniform(0.35, 1.0)
            r0, g0, b0 = px[i, j]
            px[i, j] = (min(255, int(r0 + 255 * b)), min(255, int(g0 + 248 * b)), min(255, int(b0 + 235 * b)))
    im.save(path, quality=93)
    world(environment_image=path, environment_strength=float(strength), cast_light=cast_light)
    return path

# ---------------- bulk geometry (build in Python, send as few big meshes) ----------------
import random as rmod
class Geo:
    """Accumulates verts/faces in meters; flush() sends one mesh (scaled to PNU).  Faces carry a material index
    (0 by default) for flush_multi()."""
    def __init__(self): self.v = []; self.f = []; self.fm = []
    def box(self, cx, cy, cz, sx, sy, sz, rot=0.0, bottom=True, mi=0, rx=0.0, rz=0.0):
        """Box centred at (cx,cy,cz).  rot = yaw (radians, about Y).  rx/rz = pitch/roll (radians) applied before yaw
        (use rz for strips that fan out in the XY plane, e.g. fireworks, clock hands, sun rays)."""
        c, s = math.cos(rot), math.sin(rot); b = len(self.v)
        crx, srx = math.cos(rx), math.sin(rx); crz, srz = math.cos(rz), math.sin(rz)
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                for dz in (-.5, .5):
                    x, y, z = dx * sx, dy * sy, dz * sz
                    if rz: x, y = x * crz - y * srz, x * srz + y * crz
                    if rx: y, z = y * crx - z * srx, y * srx + z * crx
                    self.v.append([cx + x * c - z * s, cy + y, cz + x * s + z * c])
        i = lambda a: b + a   # index = dx*4+dy*2+dz
        for q in ([0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]):
            self.f.append([i(k) for k in q]); self.fm.append(mi)
    def quad(self, p0, p1, p2, p3, mi=0):
        b = len(self.v); self.v += [list(p0), list(p1), list(p2), list(p3)]; self.f.append([b, b+1, b+2, b+3]); self.fm.append(mi)
    def sphere(self, cx, cy, cz, r, seg=8, rings=5, mi=0):
        b = len(self.v)
        for j in range(rings + 1):
            th = math.pi * j / rings
            for i in range(seg):
                ph = 2 * math.pi * i / seg
                self.v.append([cx + r * math.sin(th) * math.cos(ph), cy + r * math.cos(th), cz + r * math.sin(th) * math.sin(ph)])
        for j in range(rings):
            for i in range(seg):
                a = b + j * seg + i; n = b + j * seg + (i + 1) % seg
                self.f.append([a, n, n + seg, a + seg]); self.fm.append(mi)
    def count(self): return len(self.f)
    def flush(self, name, material="Surface", materials=None, smooth=False, **mat):
        if not self.f: return
        verts = [[x * K, y * K, z * K] for x, y, z in self.v]
        if materials:
            call("mesh_create", name=name, vertices=verts, faces=self.f, materials=list(materials),
                 face_materials=self.fm, smooth=smooth)
        else:
            call("mesh_create", name=name, vertices=verts, faces=self.f, materials=[material], smooth=smooth)
        if mat: call("material_set", target=name, **mat)
        n = len(self.f); self.v = []; self.f = []; self.fm = []; return n
    def flush_multi(self, name, mats, smooth=False):
        """mats = [(material_name, material_kwargs), ...]; faces use index mi into that list."""
        if not self.f: return 0
        verts = [[x * K, y * K, z * K] for x, y, z in self.v]
        call("mesh_create", name=name, vertices=verts, faces=self.f, materials=[m[0] for m in mats],
             face_materials=self.fm, smooth=smooth)
        for mname, kw in mats:
            if kw: call("material_set", target=name, material=mname, **kw)
        n = len(self.f); self.v = []; self.f = []; self.fm = []; return n

def tile_floor(name, x0, z0, x1, z1, tile, mats, y=0.0, gap=0.012, checker=True):
    """Tiled floor from (x0,z0) to (x1,z1) made of real quads with thin grout gaps.  mats = [(name, kwargs), ...];
    checker=True alternates mats[0]/mats[1] (or cycles through all mats if more are given)."""
    g = Geo(); nx = max(1, int(round((x1 - x0) / tile))); nz = max(1, int(round((z1 - z0) / tile)))
    n = len(mats)
    for ix in range(nx):
        for iz in range(nz):
            xa = x0 + ix * tile + gap / 2; xb = x0 + (ix + 1) * tile - gap / 2
            za = z0 + iz * tile + gap / 2; zb = z0 + (iz + 1) * tile - gap / 2
            mi = (ix + iz) % n if checker else (ix % n if n > 2 else 0)
            g.quad((xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za), mi)
    return g.flush_multi(name, mats)
