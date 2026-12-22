"""Procedural woman for scene 30, sculpted from scratch as a signed-distance field and meshed with marching cubes.

Every landmark is given in *reference-image pixels* (Poser 14 splash, 1580x1090) plus a camera depth D in metres,
and unprojected through the measured splash camera (eye (0,1.23,1.90) looking -Z, f = 1716 px, centre 790,545),
so from the splash camera she lands on the original silhouette.  Body parts are tapered capsules / ellipsoids
blended with smooth-min; each face gets a material from the primitive nearest to it (skin, latex suit, black
bands and straps, hair, lips, lashes, earring).

    python examples/woman.py --check      # offline: silhouette overlay vs the reference (no Poser needed)
"""
import math
import os
import sys

import numpy as np

F_PX, CX_PX, CY_PX = 1716.0, 790.0, 545.0
EYE = np.array([0.0, 1.23, 1.90])

MATS = ["Skin", "Suit", "Band", "Hair", "Lips", "Lash", "Earring", "Sole"]
SKIN, SUIT, BAND, HAIR, LIPS, LASH, EAR, SOLE = range(len(MATS))


def P(px, py, D):
    """reference pixel + depth -> world metres"""
    return np.array([(px - CX_PX) * D / F_PX, EYE[1] - (py - CY_PX) * D / F_PX, EYE[2] - D])


def project(p):
    p = np.asarray(p, float)
    D = EYE[2] - p[..., 2]
    return np.stack([CX_PX + F_PX * p[..., 0] / D, CY_PX - F_PX * (p[..., 1] - EYE[1]) / D], -1)


def R(px, D):
    """pixel radius at depth D -> metres"""
    return px * D / F_PX


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------------------------------- SDF primitives
class Prim:
    def __init__(self, kind, mat, k=0.012, **kw):
        self.kind, self.mat, self.k, self.kw = kind, mat, k, kw
        self.lo, self.hi = self.bounds()

    def bounds(self):
        kw = self.kw
        if self.kind == "cone":
            a, b, ra, rb = kw["a"], kw["b"], kw["ra"], kw["rb"]
            r = max(ra, rb)
            return np.minimum(a, b) - r, np.maximum(a, b) + r
        if self.kind == "ell":
            r = max(kw["r"])
            return kw["c"] - r, kw["c"] + r
        if self.kind == "torus":
            r = kw["R"] + kw["r"]
            return kw["c"] - r, kw["c"] + r
        if self.kind == "custom":
            return kw["lo"], kw["hi"]
        raise ValueError(self.kind)

    def sdf(self, X, Y, Z):
        kw = self.kw
        if self.kind == "cone":                                    # round cone (tapered capsule)
            a, b, ra, rb = kw["a"], kw["b"], kw["ra"], kw["rb"]
            ba = b - a
            L2 = ba @ ba
            pa = np.stack([X - a[0], Y - a[1], Z - a[2]], -1)
            t = np.clip((pa @ ba) / L2, 0, 1)
            d = np.linalg.norm(pa - t[..., None] * ba, axis=-1)
            return d - (ra + (rb - ra) * t)
        if self.kind == "ell":                                     # rotated ellipsoid (approx. distance)
            c, r, Mx = kw["c"], np.asarray(kw["r"], float), kw["M"]
            q = np.stack([X - c[0], Y - c[1], Z - c[2]], -1) @ Mx.T  # local coordinates
            k0 = np.linalg.norm(q / r, axis=-1)
            k1 = np.linalg.norm(q / (r * r), axis=-1)
            return k0 * (k0 - 1.0) / (k1 + 1e-12)
        if self.kind == "torus":
            c, n, Rr, r = kw["c"], unit(kw["n"]), kw["R"], kw["r"]
            q = np.stack([X - c[0], Y - c[1], Z - c[2]], -1)
            h = q @ n
            rad = np.linalg.norm(q - h[..., None] * n, axis=-1)
            return np.sqrt((rad - Rr) ** 2 + h * h) - r
        if self.kind == "custom":
            return kw["fn"](X, Y, Z)
        raise ValueError(self.kind)


def frame(u, f):
    """orthonormal rows (s, u, f): u = local y axis, f = local z (forward)"""
    u = unit(u)
    f = unit(f - (f @ u) * u)
    s = np.cross(u, f)
    return np.array([s, u, f])


def cone(a, b, ra, rb, mat=SUIT, k=0.012):
    return Prim("cone", mat, k, a=np.asarray(a, float), b=np.asarray(b, float), ra=ra, rb=rb)


def ell(c, r, M=None, mat=SUIT, k=0.012):
    return Prim("ell", mat, k, c=np.asarray(c, float), r=r, M=np.eye(3) if M is None else M)


def torus(c, n, Rr, r, mat=BAND, k=0.002):
    return Prim("torus", mat, k, c=np.asarray(c, float), n=np.asarray(n, float), R=Rr, r=r)


def band_on(a, b, t, r_limb, mat=BAND, w=0.0045, puff=0.0018):
    """flat-ish band around a limb segment a->b at fraction t"""
    c = a + (b - a) * t
    return torus(c, b - a, r_limb + puff - w * 0.25, w * 0.5, mat)


# ------------------------------------------------------------------------------------------- the figure
def build_prims():
    pr = []
    # ---- head: landmarks read straight off the reference (near-profile, face tipped up to the right) ----
    D0 = 3.50
    crown = P(428, 581, 3.53)
    chin = P(478, 628, 3.47)
    up = unit(crown - chin)
    fwd = unit(np.array([0.58, 0.62, 0.50]))
    Mh = frame(up, fwd)
    skull = P(446, 598, 3.53)
    pr.append(ell(skull, [R(23, D0), R(27, D0), R(25, D0)], Mh, SKIN, 0.010))           # cranium
    pr.append(ell(P(462, 609, 3.49), [R(17, D0), R(19, D0), R(16, D0)], Mh, SKIN, 0.012))  # face mass
    pr.append(ell(P(463, 590, 3.485), [R(11, D0), R(7, D0), R(9, D0)], Mh, SKIN, 0.008))   # brow / forehead
    pr.append(cone(P(448, 618, 3.52), P(472, 626, 3.47), R(12, D0), R(7, D0), SKIN, 0.010))  # jaw -> chin
    pr.append(ell(P(474, 624, 3.47), [R(6.5, D0), R(6, D0), R(6, D0)], None, SKIN, 0.008))      # chin point
    pr.append(cone(P(473, 599, 3.462), P(477.5, 602.5, 3.457), R(1.7, D0), R(2.3, D0), SKIN, 0.005))  # nose
    pr.append(ell(P(470, 601, 3.45), [R(6, D0), R(5, D0), R(4, D0)], Mh, SKIN, 0.006))     # cheek
    pr.append(cone(P(475.5, 611, 3.46), P(481, 612, 3.462), R(1.7, D0), R(1.3, D0), LIPS, 0.002))  # upper lip
    pr.append(cone(P(474.5, 615, 3.46), P(480, 615.5, 3.462), R(1.9, D0), R(1.4, D0), LIPS, 0.002))  # lower lip
    pr.append(cone(P(452, 594, 3.442), P(463, 597.5, 3.448), R(1.0, D0), R(0.9, D0), LASH, 0.001))  # closed lid
    pr.append(ell(P(436, 613, 3.50), [R(4, D0), R(7, D0), R(3, D0)], Mh, SKIN, 0.004))     # ear
    pr.append(torus(P(441.5, 627.5, 3.465), [0.25, 0.1, 1.0], R(6.3, D0), R(2.3, D0), EAR))  # red hoop earring
    pr.append(cone(P(437, 617, 3.48), P(439, 622, 3.475), R(0.8, D0), R(0.8, D0), EAR, 0.001))

    # ---- hair: chin-length bob, fringe swept across the forehead; face window cut in camera space ----
    hair_c = P(437, 599, 3.56)
    hr = np.array([R(34, D0), R(32, D0), R(31, D0)])
    face_poly = np.array([(443, 601), (452, 594), (466, 594), (478, 598), (500, 600), (500, 670), (430, 670), (438, 622),
                          (436, 606), (443, 600)], float)
    def inside(px, py, poly):
        res = np.zeros(px.shape, bool)
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            c = ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi)
            res ^= c
            j = i
        return res
    skull_e = [(skull, np.array([R(23, D0), R(27, D0), R(25, D0)])),
               (P(463, 590, 3.485), np.array([R(11, D0), R(7, D0), R(9, D0)]))]
    def ell_d(X, Y, Z, c, r):
        q = np.stack([X - c[0], Y - c[1], Z - c[2]], -1) @ Mh.T
        k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
        return k0 * (k0 - 1.0) / (k1 + 1e-12), q
    def hair_fn(X, Y, Z):
        d0, q = ell_d(X, Y, Z, *skull_e[0])
        d1, _ = ell_d(X, Y, Z, *skull_e[1])
        sk = np.minimum(d0, d1)
        # volume: thin over the fringe, fuller over the crown / back / sides of the bob
        back = np.clip(-q[..., 2] / R(25, D0), 0, 1)
        thick = R(5.5, D0) + R(6.0, D0) * back + R(3.0, D0) * np.clip(-q[..., 1] / R(27, D0), 0, 1)
        d = sk - thick
        pxy = project(np.stack([X, Y, Z], -1))
        win = inside(pxy[..., 0], pxy[..., 1], face_poly) & (q[..., 2] > -R(15, D0))
        d = np.where(win, np.maximum(d, 0.004), d)
        d = np.maximum(d, (pxy[..., 1] - 630 - np.clip(445 - pxy[..., 0], 0, 40) * 0.3) * D0 / F_PX)   # bob length
        d += 0.0007 * np.sin(q[..., 0] * 900 + q[..., 2] * 500)       # strand grooves
        return d
    lo = hair_c - hr.max() - 0.01; hi = hair_c + hr.max() + 0.01
    pr.append(Prim("custom", HAIR, 0.003, fn=hair_fn, lo=lo, hi=hi))

    # ---- neck & torso ----
    pr.append(cone(P(452, 626, 3.52), P(463, 654, 3.48), R(12, 3.5), R(13, 3.48), SKIN, 0.012))   # neck
    sh_n = P(460, 668, 3.38)                      # near shoulder (bare)
    sh_f = P(442, 650, 3.62)                      # far shoulder
    chest = P(486, 694, 3.47)
    waist = P(515, 726, 3.47)
    pelvis = P(545, 748, 3.47)
    tor_up = unit((sh_n + sh_f) / 2 - pelvis)
    tor_fwd = unit(np.array([0.45, 0.35, 0.82]))
    Mt = frame(tor_up, tor_fwd)
    pr.append(cone(sh_n, sh_f, R(14, 3.4), R(13, 3.6), SKIN, 0.010))                      # shoulder girdle
    pr.append(ell(chest, [R(36, 3.47), R(40, 3.47), R(26, 3.47)], Mt, SUIT, 0.024))        # rib cage
    pr.append(ell(waist, [R(30, 3.47), R(30, 3.47), R(22, 3.47)], Mt, SUIT, 0.026))        # waist
    pr.append(ell(pelvis, [R(37, 3.47), R(29, 3.47), R(27, 3.47)], Mt, SUIT, 0.026))       # hips
    for b_, d_ in ((P(497, 696, 3.37), 3.37),):                 # bust
        pr.append(ell(b_ - tor_fwd * R(10, d_), [R(13, d_), R(12, d_), R(12, d_)], Mt, SUIT, 0.045))

    # ---- near arm: across the body, hand resting on the raised knee ----
    el_n = P(546, 669, 3.31)
    wr_n = P(602, 652, 3.29)
    hd_n = P(626, 655, 3.27)
    ft_n = P(644, 667, 3.27)
    pr.append(ell(sh_n + np.array([0, 0, 0.004]), [R(18, 3.38)] * 3, None, SKIN, 0.014))                           # deltoid (bare)
    pr.append(cone(sh_n, el_n, R(12.5, 3.38), R(9.5, 3.31), SUIT, 0.010))
    pr.append(cone(el_n, wr_n, R(9.5, 3.31), R(6.5, 3.29), SUIT, 0.008))
    pr.append(ell((wr_n + hd_n) / 2, [R(12, 3.28), R(4.5, 3.28), R(9, 3.28)],
                  frame(np.array([0, 0, 1.0]), unit(hd_n - wr_n)), SKIN, 0.006))          # palm
    for i, off in enumerate((-6, -2, 2, 6)):                                              # fingers draped down
        a = hd_n + P(0, off, 3.27) - P(0, 0, 3.27) + np.array([0, 0, 0.004 * i - 0.006])
        pr.append(cone(a, ft_n + P(off * 0.6, off, 3.27) - P(0, 0, 3.27), R(2.4, 3.27), R(1.8, 3.27), SKIN, 0.003))
    pr.append(band_on(sh_n, el_n, 0.30, R(12.0, 3.37)))                                   # upper-arm band
    for t in (0.06, 0.36, 0.66):
        pr.append(band_on(el_n, wr_n, t, R(9.2 - t * 3, 3.30)))                           # forearm bands

    # ---- far arm: elbow back, hand on the hip ----
    el_f = P(470, 724, 3.62)
    wr_f = P(518, 726, 3.52)
    hd_f = P(534, 724, 3.48)
    pr.append(cone(sh_f, el_f, R(12, 3.6), R(9, 3.62), SUIT, 0.010))
    pr.append(cone(el_f, wr_f, R(9, 3.62), R(6, 3.52), SUIT, 0.008))
    pr.append(ell(hd_f, [R(10, 3.48), R(5, 3.48), R(8, 3.48)], None, SKIN, 0.006))

    # ---- near leg (raised knee) ----
    hip_n = P(548, 738, 3.38)
    kn_n = P(620, 664, 3.30)
    an_n = P(681, 774, 3.26)
    hl_n = P(690, 806, 3.29)
    to_n = P(716, 830, 3.22)
    pr.append(cone(hip_n, kn_n, R(25, 3.38), R(15, 3.30), SUIT, 0.030))
    pr.append(ell(kn_n + (an_n - kn_n) * 0.22, [R(17, 3.3), R(25, 3.3), R(15, 3.3)],
                  frame(an_n - kn_n, np.array([0.2, 0.0, 1.0])), SUIT, 0.014))             # calf muscle
    pr.append(cone(kn_n, an_n, R(16, 3.30), R(8, 3.26), SUIT, 0.014))
    pr += shoe(an_n, hl_n, to_n, 3.26)
    # ---- far leg (extended) ----
    hip_f = P(552, 754, 3.56)
    kn_f = P(668, 757, 3.46)
    an_f = P(752, 846, 3.40)
    hl_f = P(752, 878, 3.43)
    to_f = P(812, 883, 3.37)
    pr.append(cone(hip_f, kn_f, R(26, 3.56), R(15, 3.46), SUIT, 0.030))
    pr.append(cone(kn_f, an_f, R(16, 3.46), R(8, 3.40), SUIT, 0.014))
    pr.append(ell(kn_f + (an_f - kn_f) * 0.25, [R(16, 3.45), R(24, 3.45), R(14, 3.45)],
                  frame(an_f - kn_f, np.array([0.2, 0.0, 1.0])), SUIT, 0.014))
    pr += shoe(an_f, hl_f, to_f, 3.40)
    return pr


def shoe(an, hl, to, D):
    """white pointed pump with a stiletto heel and black X ankle straps"""
    out = []
    ball = an + (to - an) * 0.62
    out.append(cone(an, ball, R(7.5, D), R(6.0, D), SUIT, 0.008))
    out.append(cone(ball, to, R(6.0, D), R(2.0, D), SUIT, 0.006))
    out.append(cone(an, hl, R(7.0, D), R(5.0, D), SUIT, 0.006))
    down = unit(np.array([0, -1.0, 0]))
    out.append(cone(hl, hl + down * R(9, D) + unit(to - an) * R(2, D), R(3.0, D), R(2.2, D), SOLE, 0.003))   # heel
    leg = unit(an - to)
    out.append(torus(an + leg * R(6, D), an - to + leg * 0.02, R(7.2, D), R(1.6, D)))      # ankle strap
    out.append(torus(an + (to - an) * 0.30, unit(to - an) + unit(np.cross(to - an, [0, 0, 1])) * 0.6,
                     R(7.6, D), R(1.7, D)))                                                 # instep strap
    return out


# off-shoulder neckline: suit faces inside these spheres become skin
SKIN_ZONES = [(P(458, 666, 3.40), R(21, 3.4)), (P(452, 655, 3.47), R(18, 3.47))]

# ------------------------------------------------------------------------------------------- field & mesh
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def mesh(voxel=0.0022, prims=None):
    from skimage import measure
    prims = prims or build_prims()
    lo = np.min([p.lo for p in prims], 0) - 0.02
    hi = np.max([p.hi for p in prims], 0) + 0.02
    n = np.ceil((hi - lo) / voxel).astype(int) + 1
    field = np.full(n, 1.0, np.float32)
    raw = np.full(n, 1.0, np.float32)
    lab = np.zeros(n, np.int16)
    for pi, p in enumerate(prims):
        m = p.k * 2 + 0.004
        i0 = np.clip(np.floor((p.lo - m - lo) / voxel).astype(int), 0, n - 1)
        i1 = np.clip(np.ceil((p.hi + m - lo) / voxel).astype(int) + 1, 1, n)
        xs = lo[0] + np.arange(i0[0], i1[0]) * voxel
        ys = lo[1] + np.arange(i0[1], i1[1]) * voxel
        zs = lo[2] + np.arange(i0[2], i1[2]) * voxel
        X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
        d = p.sdf(X, Y, Z).astype(np.float32)
        sl = (slice(i0[0], i1[0]), slice(i0[1], i1[1]), slice(i0[2], i1[2]))
        if p.mat in (BAND, LASH, EAR, SOLE):
            field[sl] = np.minimum(field[sl], d)               # crisp accessories
        else:
            field[sl] = smin(field[sl], d, p.k)
        better = d < raw[sl]
        # accessories win ties near their surface so they keep their own colour
        if p.mat in (BAND, LASH, EAR, LIPS, SOLE):
            better = better | (d < 0.0008)
        raw[sl] = np.where(better, d, raw[sl])
        lab[sl] = np.where(better, pi, lab[sl])
    verts, faces, _, _ = measure.marching_cubes(field, 0.0, spacing=(voxel,) * 3)
    verts = verts + lo
    # material per face from the label grid at the face centroid
    cen = verts[faces].mean(1)
    idx = np.clip(np.round((cen - lo) / voxel).astype(int), 0, n - 1)
    pl = lab[idx[:, 0], idx[:, 1], idx[:, 2]]
    pmat = np.array([p.mat for p in prims])
    fm = pmat[pl]
    for c, r in SKIN_ZONES:
        z = (np.linalg.norm(cen - c, axis=1) < r) & (fm == SUIT)
        fm[z] = SKIN
    return verts, faces[:, ::-1].copy(), fm   # flip winding: outward normals for Poser


# ------------------------------------------------------------------------------------------- scoop chair
def spline_pts(pts, n):
    """Catmull-Rom through pts (k x 3) -> n points"""
    pts = np.asarray(pts, float)
    out = []
    m = len(pts) - 1
    for i in range(n):
        f = i / (n - 1) * m
        j = min(int(f), m - 1); u = f - j
        p0 = pts[max(j - 1, 0)]; p1 = pts[j]; p2 = pts[j + 1]; p3 = pts[min(j + 2, m)]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)


def interp(vals, t):
    vals = np.asarray(vals, float)
    x = np.linspace(0, 1, len(vals))
    return np.interp(t, x, vals)


def chair_mesh(NU=120, NV=48, thick=0.022):
    """Red scoop lounge chair: a U-channel swept along a spine behind her body, open toward her front.
    Returns verts, quads (outer surface, inner surface and rim), all one material."""
    # spine = bottom of the channel (behind her back / under her seat), head end -> foot lip
    spine = spline_pts([P(392, 596, 3.82), P(410, 690, 3.80), P(455, 778, 3.76), P(530, 835, 3.70),
                        P(612, 858, 3.62), P(690, 846, 3.50), P(733, 829, 3.38)], NU)
    nopen = unit(np.array([0.42, 0.50, 0.76]))
    T = np.gradient(spine, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    # channel half-width, depth, how far each wall climbs (radians of the half-ellipse; 1.57 = full height)
    w = interp([0.090, 0.115, 0.125, 0.125, 0.118, 0.100, 0.055], np.linspace(0, 1, NU))
    dep = interp([0.150, 0.165, 0.165, 0.150, 0.130, 0.110, 0.060], np.linspace(0, 1, NU))
    far = interp([1.75, 1.75, 1.70, 1.65, 1.60, 1.50, 1.20], np.linspace(0, 1, NU))
    near = interp([1.65, 1.62, 1.50, 1.62, 1.45, 1.40, 1.40], np.linspace(0, 1, NU))
    dep_n = interp([0.150, 0.165, 0.20, 0.26, 0.20, 0.13, 0.060], np.linspace(0, 1, NU))   # near wall rises higher
    V = np.zeros((2, NU, NV + 1, 3))
    for i in range(NU):
        n = nopen - (nopen @ T[i]) * T[i]; n /= np.linalg.norm(n)
        side = np.cross(T[i], n)
        if side[2] > 0:
            side = -side                      # +side = far wall (away from camera)
        # pinch both ends closed
        e = min(i, NU - 1 - i) / (NU * 0.06)
        endf = min(1.0, 0.35 + 0.65 * np.sqrt(min(1.0, e)))
        for j in range(NV + 1):
            phi = -near[i] + (far[i] + near[i]) * j / NV
            dd = dep[i] if phi >= 0 else dep_n[i]
            off = side * w[i] * endf * np.sin(phi) + n * dd * endf * (1 - np.cos(phi))
            nrm = unit(side * np.sin(phi) / max(w[i], 1e-6) - n * np.cos(phi) / max(dd, 1e-6))
            V[0, i, j] = spine[i] + off                     # inner (seat) surface
            V[1, i, j] = spine[i] + off - nrm * thick * (-1)  # outer surface (behind)
    verts = V.reshape(-1, 3)
    def idx(l, i, j):
        return l * NU * (NV + 1) + i * (NV + 1) + j
    quads = []
    for i in range(NU - 1):
        for j in range(NV):
            quads.append([idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1)])
            quads.append([idx(1, i, j), idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j)])
        for j in (0, NV):                                   # rims
            a, b = (0, 1) if j == 0 else (1, 0)
            quads.append([idx(a, i, j), idx(b, i, j), idx(b, i + 1, j), idx(a, i + 1, j)])
    for i in (0, NU - 1):                                   # end caps
        for j in range(NV):
            quads.append([idx(0, i, j), idx(0, i, j + 1), idx(1, i, j + 1), idx(1, i, j)])
    return verts, np.array(quads)


def check(out_png, voxel=0.003, box=(340, 540, 880, 920), scale=2):
    """Offline look check: flat-shaded model composited over the reference, next to the reference itself."""
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    ref = Image.open(os.path.join(here, "..", "renders", "tests", "ref30.png")).convert("RGB")
    v, f, fm = mesh(voxel=voxel)
    cv, cq = chair_mesh()
    ct = np.concatenate([cq[:, [0, 1, 2]], cq[:, [0, 2, 3]]])
    f = np.concatenate([f, ct + len(v)])
    fm = np.concatenate([fm, np.full(len(ct), 8)])
    v = np.concatenate([v, cv])
    pts = project(v)
    base = np.array([(225, 170, 140), (235, 235, 240), (25, 25, 25), (30, 26, 24), (190, 90, 90), (40, 25, 20),
                     (170, 10, 20), (230, 230, 230), (150, 12, 18)], float)
    tri = v[f]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    L = unit(np.array([0.4, 0.6, 0.7]))
    shade = np.clip(0.35 + 0.75 * np.abs(nrm @ L), 0.15, 1.2)
    im = ref.copy()
    d = ImageDraw.Draw(im)
    depth = EYE[2] - tri.mean(1)[:, 2]
    for i in np.argsort(-depth):
        if nrm[i, 2] < -0.2 and fm[i] != 8:
            continue
        c = tuple(int(x) for x in np.clip(base[fm[i]] * shade[i], 0, 255))
        d.polygon([tuple(pts[j]) for j in f[i]], fill=c)
    w, h = box[2] - box[0], box[3] - box[1]
    out = Image.new("RGB", (2 * w * scale, h * scale))
    out.paste(im.crop(box).resize((w * scale, h * scale), Image.LANCZOS), (0, 0))
    out.paste(ref.crop(box).resize((w * scale, h * scale), Image.LANCZOS), (w * scale, 0))
    out.save(out_png)
    print("faces", len(f), "->", out_png)


if __name__ == "__main__":
    if "--check" in sys.argv:
        here = os.path.dirname(os.path.abspath(__file__))
        check(os.path.join(here, "..", "renders", "tests", "woman_check.png"))
        check(os.path.join(here, "..", "renders", "tests", "woman_face.png"), voxel=0.0015, box=(395, 560, 505, 670), scale=4)


# ------------------------------------------------------------------------------------------- the white pod ring
RING = dict(center=tuple(P(742, 524, 3.70)), R_in=0.851, R_out=1.126, depth=0.56, yaw=-18.0, pitch=8.0, corner=0.111)


def rot_yp(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return Ry @ Rx


def ring_mesh(seg=160, prof_n=10, **over):
    """Thick pod ring: rounded-rectangle cross-section (radial R_in..R_out, axial depth) lathed about an axis that
    starts along +Z (toward the camera) and is turned by yaw/pitch."""
    p = dict(RING); p.update(over)
    ri, ro, dp, cr = p["R_in"], p["R_out"], p["depth"], p["corner"]
    # profile loop (r, a) counter-clockwise, rounded corners
    prof = []
    corners = [(ro - cr, dp / 2 - cr, 0), (ri + cr, dp / 2 - cr, 90), (ri + cr, -dp / 2 + cr, 180), (ro - cr, -dp / 2 + cr, 270)]
    for cx, ca, a0 in corners:
        for k in range(prof_n + 1):
            t = math.radians(a0 + 90 * k / prof_n)
            prof.append((cx + cr * math.cos(t), ca + cr * math.sin(t)))
    M = rot_yp(p["yaw"], p["pitch"])
    c = np.asarray(p["center"], float)
    verts = []
    for s in range(seg):
        th = 2 * math.pi * s / seg
        for (r, a) in prof:
            verts.append(c + M @ np.array([r * math.cos(th), r * math.sin(th), a]))
    n = len(prof)
    quads = []
    for s in range(seg):
        s2 = (s + 1) % seg
        for k in range(n):
            k2 = (k + 1) % n
            quads.append([s * n + k, s * n + k2, s2 * n + k2, s2 * n + k])
    return np.array(verts), np.array(quads)


def ring_check(out_png, **over):
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    ref = Image.open(os.path.join(here, "..", "renders", "tests", "ref30.png")).convert("RGB")
    v, q = ring_mesh(**over)
    pts = project(v)
    ov = Image.new("RGBA", ref.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for f in q:
        d.polygon([tuple(pts[j]) for j in f], fill=(255, 0, 255, 60))
    im = Image.alpha_composite(ref.convert("RGBA"), ov)
    d = ImageDraw.Draw(im)
    p = dict(RING); p.update(over)
    M = rot_yp(p["yaw"], p["pitch"]); c = np.asarray(p["center"])
    for r, a, col in ((p["R_in"], p["depth"] / 2, (255, 255, 0)), (p["R_in"], -p["depth"] / 2, (0, 255, 255)),
                      (p["R_out"], p["depth"] / 2, (255, 128, 0))):
        th = np.linspace(0, 2 * np.pi, 200)
        P3 = c + (M @ np.stack([r * np.cos(th), r * np.sin(th), np.full_like(th, a)])).T
        P2 = project(P3)
        d.line([tuple(x) for x in P2], fill=col, width=3)
    im.convert("RGB").resize((790, 545), Image.LANCZOS).save(out_png)
