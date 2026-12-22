"""Procedural geometry: build meshes from vertices/faces and turn them into Poser props."""
import math

import numpy as np
import poser

from api_util import ToolError, scene, find_actor, snapshot_actor_names, new_actors_since, rnd


# ---------------------------------------------------------------------------------------------
# core: mesh -> prop
# ---------------------------------------------------------------------------------------------

def mesh_create(name, vertices, faces, uvs=None, uv_faces=None, materials=None, face_materials=None,
                translate=None, rotate=None, scale=None, smooth=True, weld=False, flip_normals=False):
    """Create a prop from raw geometry.

    vertices:  [[x,y,z], ...] in PNU (Poser units; Andy is ~0.77 tall)
    faces:     [[i0,i1,i2(,i3...)], ...]  vertex indices, counter-clockwise seen from outside
    uvs:       [[u,v], ...] optional texture vertices;  uv_faces: per-face indices into uvs (defaults to faces)
    materials: ["Chrome", "Glass"] optional material names;  face_materials: per-face index into `materials`
    """
    verts = np.array(vertices, dtype=float).reshape(-1, 3)
    if len(verts) < 3 or not faces:
        raise ToolError("need >=3 vertices and >=1 face")
    nv = len(verts)
    faces = [list(map(int, f)) for f in faces]
    if flip_normals:
        faces = [f[::-1] for f in faces]
    for f in faces:
        if len(f) < 3 or max(f) >= nv or min(f) < 0:
            raise ToolError("face %r has bad vertex indices (have %d vertices)" % (f, nv))
    polys, sets, pos = [], [], 0
    for f in faces:
        polys.append([pos, len(f)])
        sets.extend(f)
        pos += len(f)
    args = [np.array(polys, dtype=int), np.array(sets, dtype=int), verts]
    if uvs is not None:
        uvv = np.array(uvs, dtype=float).reshape(-1, 2)
        uvv3 = uvv
        uvf = uv_faces if uv_faces is not None else faces
        tpolys, tsets, p2 = [], [], 0
        for f in uvf:
            tpolys.append([p2, len(f)])
            tsets.extend(f)
            p2 += len(f)
        args += [np.array(tpolys, dtype=int), np.array(tsets, dtype=int), uvv3]
    geom = poser.NewGeometry()
    geom.AddGeneralMesh(*args)
    names = materials or ["Material"]
    idx = [geom.AddMaterialName(n) for n in names]
    if face_materials is not None or len(names) > 0:
        polys_obj = geom.Polygons()
        for i, p in enumerate(polys_obj):
            mi = int(face_materials[i]) if face_materials is not None else 0
            p.SetMaterialName(names[mi])
    if weld:
        geom.Weld()
    sc = scene()
    snap = snapshot_actor_names()
    prop = sc.CreatePropFromGeom(geom, name)
    sc.ProcessSomeEvents(2)
    if prop is None:
        new = new_actors_since(snap)
        prop = new[0] if new else None
    if prop is None:
        raise ToolError("Poser did not return the new prop")
    if smooth:
        try:
            prop.SetSmoothPolys(1)
        except Exception:
            pass
    if translate:
        for n, v in zip(("xTran", "yTran", "zTran"), translate):
            prop.Parameter(n).SetValue(float(v))
    if rotate:
        for n, v in zip(("xRotate", "yRotate", "zRotate"), rotate):
            prop.Parameter(n).SetValue(float(v))
    if scale is not None:
        if isinstance(scale, (int, float)):
            prop.Parameter("Scale").SetValue(float(scale))
        else:
            for n, v in zip(("xScale", "yScale", "zScale"), scale):
                prop.Parameter(n).SetValue(float(v))
    # NOTE: no sc.DrawAll() here - building hundreds of props is ~10x faster without a full redraw per call;
    # the renderer and scene_refresh() both pick up the geometry.
    return {"actor": prop.Name(), "vertices": nv, "faces": len(faces),
            "materials": [m.Name() for m in prop.Materials()]}


# ---------------------------------------------------------------------------------------------
# generators (each returns dict(vertices, faces, uvs, uv_faces?, face_materials?))
# ---------------------------------------------------------------------------------------------

def _grid_faces(rows, cols, wrap_cols=False, flip=False, offset=0):
    faces = []
    for r in range(rows - 1):
        for c in range(cols if wrap_cols else cols - 1):
            c2 = (c + 1) % cols
            a = offset + r * cols + c
            b = offset + r * cols + c2
            d = offset + (r + 1) * cols + c
            e = offset + (r + 1) * cols + c2
            f = [a, b, e, d]
            faces.append(f[::-1] if flip else f)
    return faces


def gen_box(sx=1.0, sy=1.0, sz=1.0, bevel=0.0, **_):
    x, y, z = sx / 2.0, sy / 2.0, sz / 2.0
    # 6 separate quads so every face gets 0..1 UVs and flat normals
    quads = [([-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]),         # front  (+z)
             ([x, -y, -z], [-x, -y, -z], [-x, y, -z], [x, y, -z]),     # back   (-z)
             ([x, -y, z], [x, -y, -z], [x, y, -z], [x, y, z]),         # right  (+x)
             ([-x, -y, -z], [-x, -y, z], [-x, y, z], [-x, y, -z]),     # left   (-x)
             ([-x, y, z], [x, y, z], [x, y, -z], [-x, y, -z]),         # top    (+y)
             ([-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z])]     # bottom (-y)
    verts, faces, uvs = [], [], []
    for q in quads:
        base = len(verts)
        verts.extend(q)
        faces.append([base, base + 1, base + 2, base + 3])
        uvs.extend([[0, 0], [1, 0], [1, 1], [0, 1]])
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_plane(width=1.0, depth=1.0, seg_x=1, seg_z=1, uv_repeat=(1, 1), **_):
    verts, uvs = [], []
    for j in range(seg_z + 1):
        for i in range(seg_x + 1):
            verts.append([(i / seg_x - 0.5) * width, 0.0, (0.5 - j / seg_z) * depth])
            uvs.append([i / seg_x * uv_repeat[0], 1.0 - j / seg_z * uv_repeat[1]])
    faces = _grid_faces(seg_z + 1, seg_x + 1, flip=False)
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_sphere(radius=0.5, segments=32, rings=16, **_):
    verts, uvs = [], []
    for r in range(rings + 1):
        phi = math.pi * r / rings
        for s in range(segments + 1):
            th = 2 * math.pi * s / segments
            verts.append([radius * math.sin(phi) * math.cos(th), radius * math.cos(phi),
                          -radius * math.sin(phi) * math.sin(th)])
            uvs.append([s / segments, 1.0 - r / rings])
    cols = segments + 1
    faces = []
    for r in range(rings):
        for s in range(segments):
            a = r * cols + s
            b = r * cols + s + 1
            d = (r + 1) * cols + s
            e = (r + 1) * cols + s + 1
            if r == 0:
                faces.append([a, d, e])
            elif r == rings - 1:
                faces.append([a, d, b])
            else:
                faces.append([a, d, e, b])
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_lathe(profile, segments=32, closed_ends=False, angle=360.0, **_):
    """Revolve a 2D profile [[radius, height], ...] around the Y axis (first point is bottom)."""
    n = len(profile)
    verts, uvs = [], []
    ang = math.radians(angle)
    cols = segments + 1
    for i, (rr, hh) in enumerate(profile):
        for s in range(cols):
            th = ang * s / segments
            verts.append([rr * math.cos(th), hh, -rr * math.sin(th)])
            uvs.append([s / segments, i / max(1, n - 1)])
    faces = []
    for i in range(n - 1):
        for s in range(segments):
            a = i * cols + s
            b = i * cols + s + 1
            d = (i + 1) * cols + s
            e = (i + 1) * cols + s + 1
            if abs(profile[i][0]) < 1e-9:
                faces.append([a, d, e])
            elif abs(profile[i + 1][0]) < 1e-9:
                faces.append([a, d, b])
            else:
                faces.append([a, d, e, b])
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_cylinder(radius=0.5, height=1.0, segments=32, cap=True, radius_top=None, **_):
    rt = radius if radius_top is None else radius_top
    prof = []
    if cap:
        prof.append([0.0, 0.0])
    prof.append([radius, 0.0])
    prof.append([rt, height])
    if cap:
        prof.append([0.0, height])
    return gen_lathe(prof, segments)


def gen_cone(radius=0.5, height=1.0, segments=32, cap=True, **_):
    prof = ([[0.0, 0.0]] if cap else []) + [[radius, 0.0], [0.0, height]]
    return gen_lathe(prof, segments)


def gen_capsule(radius=0.25, height=1.0, segments=24, rings=8, **_):
    prof = []
    for r in range(rings + 1):
        phi = math.pi / 2 * r / rings
        prof.append([radius * math.sin(phi), -radius * math.cos(phi)])
    for r in range(rings + 1):
        phi = math.pi / 2 * r / rings
        prof.append([radius * math.cos(phi), height + radius * math.sin(phi)])
    prof[0][0] = 0.0
    prof[-1][0] = 0.0
    prof.sort(key=lambda p: p[1])
    return gen_lathe(prof, segments)


def gen_torus(major=0.5, minor=0.15, segments=48, sides=16, **_):
    verts, uvs = [], []
    cols = sides + 1
    for i in range(segments + 1):
        th = 2 * math.pi * i / segments
        for j in range(sides + 1):
            ph = 2 * math.pi * j / sides
            rr = major + minor * math.cos(ph)
            verts.append([rr * math.cos(th), minor * math.sin(ph), -rr * math.sin(th)])
            uvs.append([i / segments, j / sides])
    faces = []
    for i in range(segments):
        for j in range(sides):
            a = i * cols + j
            b = i * cols + j + 1
            d = (i + 1) * cols + j
            e = (i + 1) * cols + j + 1
            faces.append([a, b, e, d])
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_extrude(outline, height=1.0, cap_top=True, cap_bottom=True, **_):
    """Extrude a 2D outline (x,z points, counter-clockwise seen from above) upward by `height`."""
    n = len(outline)
    verts, faces, uvs = [], [], []
    for (x, z) in outline:
        verts.append([x, 0.0, z])
    for (x, z) in outline:
        verts.append([x, height, z])
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, n + i, n + j, j])
    if cap_top:
        faces.append(list(range(n, 2 * n)))
    if cap_bottom:
        faces.append(list(range(n - 1, -1, -1)))
    return {"vertices": verts, "faces": faces, "uvs": None}


def gen_tube(path, radius=0.05, sides=12, cap=True, **_):
    """Sweep a circle along a 3D polyline path [[x,y,z],...]."""
    P = [np.array(p, dtype=float) for p in path]
    n = len(P)
    if n < 2:
        raise ToolError("tube needs >=2 path points")
    verts, uvs = [], []
    up = np.array([0.0, 1.0, 0.0])
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        t = t / (np.linalg.norm(t) or 1.0)
        ref = up if abs(np.dot(t, up)) < 0.95 else np.array([1.0, 0.0, 0.0])
        u = np.cross(t, ref)
        u /= np.linalg.norm(u)
        v = np.cross(t, u)
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        for s in range(sides + 1):
            a = 2 * math.pi * s / sides
            verts.append(list(P[i] + r * (math.cos(a) * u + math.sin(a) * v)))
            uvs.append([s / sides, i / (n - 1)])
    cols = sides + 1
    faces = []
    for i in range(n - 1):
        for s in range(sides):
            a = i * cols + s
            b = i * cols + s + 1
            d = (i + 1) * cols + s
            e = (i + 1) * cols + s + 1
            faces.append([a, b, e, d])
    return {"vertices": verts, "faces": faces, "uvs": uvs}


def gen_ring(radius=0.5, width=0.1, thickness=0.02, segments=64, **_):
    """Flat annulus/disc ring standing in XZ plane (useful for halos / rings / portals)."""
    prof = [[radius - width / 2, 0.0], [radius + width / 2, 0.0], [radius + width / 2, thickness],
            [radius - width / 2, thickness], [radius - width / 2, 0.0]]
    return gen_lathe(prof, segments)


def gen_terrain(width=10.0, depth=10.0, seg_x=64, seg_z=64, height=1.0, frequency=3.0, seed=1, octaves=4, **_):
    """Smooth pseudo-random terrain (value-noise)."""
    rng = np.random.RandomState(int(seed))
    g = rng.rand(64, 64)

    def noise(x, y):
        xi, yi = int(math.floor(x)) % 63, int(math.floor(y)) % 63
        xf, yf = x - math.floor(x), y - math.floor(y)
        sx, sy = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
        a = g[yi, xi] * (1 - sx) + g[yi, xi + 1] * sx
        b = g[yi + 1, xi] * (1 - sx) + g[yi + 1, xi + 1] * sx
        return a * (1 - sy) + b * sy
    verts, uvs = [], []
    for j in range(seg_z + 1):
        for i in range(seg_x + 1):
            u, v = i / seg_x, j / seg_z
            h, amp, fr = 0.0, 1.0, frequency
            for _ in range(int(octaves)):
                h += amp * noise(u * fr, v * fr)
                amp *= 0.5
                fr *= 2
            verts.append([(u - 0.5) * width, h * height, (0.5 - v) * depth])
            uvs.append([u, 1 - v])
    return {"vertices": verts, "faces": _grid_faces(seg_z + 1, seg_x + 1), "uvs": uvs}


def gen_dome(radius=0.5, height=None, segments=32, rings=10, **_):
    """Open-bottom hemisphere / ellipsoid cap sitting on y=0."""
    h = radius if height is None else height
    prof = []
    for k in range(rings + 1):
        a = (math.pi / 2) * k / rings
        prof.append([radius * math.cos(a), h * math.sin(a)])
    prof[-1][0] = 0.0
    return gen_lathe(prof, segments)


def gen_pyramid(sx=1.0, sy=1.0, sz=1.0, **_):
    """Four-sided pyramid: base sx x sz centered on y=0, apex at y=sy."""
    x, y, z = sx / 2.0, float(sy), sz / 2.0
    verts = [[-x, 0, -z], [x, 0, -z], [x, 0, z], [-x, 0, z], [0, y, 0]]
    faces = [[3, 2, 4], [2, 1, 4], [1, 0, 4], [0, 3, 4], [0, 1, 2, 3]]
    return {"vertices": verts, "faces": faces, "uvs": None}


def gen_steps(steps=6, width=2.0, rise=0.18, run=0.28, **_):
    """Solid staircase ascending toward -Z; bottom step front edge at z=0, top step at y=steps*rise."""
    steps = int(steps)
    verts, faces = [], []

    def box(x0, x1, y0, y1, z0, z1):
        b = len(verts)
        verts.extend([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
                      [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]])
        for q in ([0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 6, 2], [4, 0, 3, 7], [3, 2, 6, 7], [4, 5, 1, 0]):
            faces.append([b + i for i in q])
    for k in range(steps):
        z1 = -k * run
        box(-width / 2.0, width / 2.0, 0.0, (k + 1) * rise, z1 - run, z1)
    return {"vertices": verts, "faces": faces, "uvs": None}


def gen_checker_floor(width=10.0, depth=10.0, tiles_x=8, tiles_z=8, grout=0.02, alternate=True, **_):
    """Flat tiled floor in the XZ plane made of individual tile quads with thin grout gaps.  Uses two
    materials named CheckerA / CheckerB (set them with material_set(target=..., material='CheckerA', ...))."""
    verts, faces, fm = [], [], []
    tw, td = float(width) / int(tiles_x), float(depth) / int(tiles_z)
    g = float(grout) / 2.0
    for ix in range(int(tiles_x)):
        for iz in range(int(tiles_z)):
            x0 = -width / 2.0 + ix * tw + g
            x1 = -width / 2.0 + (ix + 1) * tw - g
            z0 = -depth / 2.0 + iz * td + g
            z1 = -depth / 2.0 + (iz + 1) * td - g
            b = len(verts)
            verts += [[x0, 0.0, z1], [x1, 0.0, z1], [x1, 0.0, z0], [x0, 0.0, z0]]
            faces.append([b, b + 1, b + 2, b + 3])
            fm.append((ix + iz) % 2 if alternate else 0)
    return {"vertices": verts, "faces": faces, "uvs": None, "face_materials": fm,
            "materials": ["CheckerA", "CheckerB"]}


GENERATORS = {"box": gen_box, "cube": gen_box, "plane": gen_plane, "sphere": gen_sphere, "lathe": gen_lathe,
              "cylinder": gen_cylinder, "cone": gen_cone, "capsule": gen_capsule, "torus": gen_torus,
              "extrude": gen_extrude, "tube": gen_tube, "ring": gen_ring, "terrain": gen_terrain,
              "dome": gen_dome, "pyramid": gen_pyramid, "steps": gen_steps, "checker_floor": gen_checker_floor}


def mesh_primitive(kind, name=None, material="Surface", materials=None, translate=None, rotate=None, scale=None,
                   smooth=True, flip_normals=False, params=None):
    """Generate and create a parametric primitive.  kinds: %s

    `checker_floor` creates two materials (CheckerA / CheckerB) unless `materials=["A","B"]` is given.""" % ", ".join(sorted(GENERATORS))
    if kind not in GENERATORS:
        raise ToolError("unknown primitive %r; choose from %s" % (kind, sorted(GENERATORS)))
    g = GENERATORS[kind](**(params or {}))
    mats = materials or g.get("materials") or [material]
    r = mesh_create(name or kind.capitalize(), g["vertices"], g["faces"], uvs=g.get("uvs"),
                    materials=mats, face_materials=g.get("face_materials"), translate=translate, rotate=rotate,
                    scale=scale, smooth=smooth, flip_normals=flip_normals)
    r["kind"] = kind
    return r
