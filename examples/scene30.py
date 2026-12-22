"""Scene 30 (bonus): recreation of the Poser 14 loading screen ("Polar Pod") as a Poser scene.

Reference artwork: Poser 14.0.516 Runtime/ui/30000_credits_splash.psd (1580x1090).
A white glossy ring pod hangs inside a curved cream cabin with rounded dark-framed windows that look out on a
sea of clouds under a deep blue sky; a mannequin in a white suit reclines in a red scoop chair inside the ring.
The POSER 14 logo + trial text overlay are composited on top (pixel-exact artwork patch from the reference).

usage: python examples/scene30.py [--preview]      (preview = fast low-res look check)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
W, H = 1580, 1090

# ----------------------------------------------------------------------------------------------- sky environment
SKY_JPG = os.path.join(OUT, "env", "poser14_clouds.jpg")


def build_sky():
    import numpy as np
    from PIL import Image
    Wd, Hd = 2048, 1024
    rng = np.random.RandomState(14)

    def vnoise(x, z, seed=0):
        n = 64
        g = np.random.RandomState(seed).rand(n, n)
        xi = np.floor(x).astype(int); zi = np.floor(z).astype(int)
        xf = x - xi; zf = z - zi
        u = xf * xf * (3 - 2 * xf); v = zf * zf * (3 - 2 * zf)
        a = g[zi % n, xi % n]; b = g[zi % n, (xi + 1) % n]
        c = g[(zi + 1) % n, xi % n]; d = g[(zi + 1) % n, (xi + 1) % n]
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v

    def fbm(x, z, octaves=5, seed=0, gain=0.5, lac=2.0):
        s = 0.0; amp = 1.0; tot = 0.0
        for o in range(octaves):
            s += amp * vnoise(x, z, seed + o * 17); tot += amp
            x = x * lac + 3.7; z = z * lac + 1.9; amp *= gain
        return s / tot

    az = (np.arange(Wd) + 0.5) / Wd * 2 * np.pi - np.pi
    el = (0.5 - (np.arange(Hd) + 0.5) / Hd) * np.pi
    AZ, EL = np.meshgrid(az, el)
    ELD = np.degrees(EL)
    el_eff = ELD + 3.4                     # horizon sits 3.4 deg below eye level (reference horizon line)

    def lerp3(a, b, t):
        a = np.array(a, np.float32); b = np.array(b, np.float32)
        return a + (b - a) * t

    stops = [(-0.6, (238, 205, 168)), (0.15, (226, 196, 162)), (0.6, (170, 170, 168)), (1.2, (70, 150, 182)),
             (2.4, (22, 138, 180)), (5.0, (0, 118, 178)), (9.0, (2, 102, 160)), (13.0, (5, 82, 142)),
             (20.0, (9, 66, 126)), (40.0, (14, 56, 112))]
    sky = np.zeros((Hd, Wd, 3), np.float32)
    for i in range(len(stops) - 1):
        x0, c0 = stops[i]; x1, c1 = stops[i + 1]
        t = np.clip((el_eff - x0) / (x1 - x0), 0, 1)
        m = (el_eff >= x0) & (el_eff <= x1)
        sky[m] = lerp3(c0, c1, t[..., None])[m]
    sky[el_eff < -0.6] = np.array(stops[0][1], np.float32)

    # soft high clouds / wisps
    wisps = [(292, 6.5, 4.0, 3.0, 0.80), (286, 3.2, 5.0, 1.6, 0.5), (268, 6.2, 3.2, 3.5, 0.34),
             (255, 5.2, 3.5, 2.2, 0.32), (305, 9.0, 3.5, 2.2, 0.35), (330, 5.0, 4.5, 2.0, 0.4),
             (215, 6.0, 4.0, 2.5, 0.35), (30, 6.0, 4.0, 2.5, 0.4), (120, 7.0, 4.0, 2.5, 0.4)]
    ua = np.degrees(AZ)
    for (caz, cel, ra, rb, alpha) in wisps:
        dx = ((ua - caz + 180) % 360 - 180) / ra
        dy = (el_eff - cel) / rb
        g = np.exp(-(dx * dx + dy * dy))
        n = fbm(ua * 0.45 + 10, el_eff * 0.6 + 10, 4, 3)
        w = np.clip(g * 1.5 - 0.25, 0, 1) * np.clip((n - 0.32) * 2.6, 0, 1) * alpha * (el_eff > 0.2)
        sky = sky * (1 - w[..., None]) + np.array((235, 238, 240), np.float32) * w[..., None]

    # cloud deck: plane below the eye
    deck = el_eff < 0.1
    er = np.radians(np.minimum(ELD, -0.01))
    r = 1.0 / np.tan(-er)
    cx = np.where(deck, r * np.cos(AZ), 0.0); cz = np.where(deck, r * np.sin(AZ), 0.0)
    n1 = fbm(cx * 0.55, cz * 0.55, 5, 11)
    n2 = fbm(cx * 1.8 + 40, cz * 1.8, 4, 23)
    n3 = fbm(cx * 0.18 + 7, cz * 0.18 + 3, 3, 31)
    hgt = n1 * 0.52 + n2 * 0.13 + n3 * 0.50
    lx, lz = math.cos(math.radians(-72)), math.sin(math.radians(-72))
    eps = 0.08
    hx = (fbm((cx + eps) * 0.55, cz * 0.55, 5, 11) - n1) / eps
    hz = (fbm(cx * 0.55, (cz + eps) * 0.55, 5, 11) - n1) / eps
    shade = np.clip(0.54 - 1.0 * (hx * lx + hz * lz), 0, 1)
    t = np.clip(0.40 + (hgt - 0.42) * 2.5, 0, 1)
    light_c = np.array((240, 240, 238), np.float32)
    mid_c = np.array((198, 202, 206), np.float32)
    shad_c = np.array((84, 118, 152), np.float32)
    col = mid_c + (light_c - mid_c) * t[..., None]
    sm = np.clip((shade - 0.40) * 2.2, 0, 1)
    col = col * (1 - sm[..., None]) + shad_c * sm[..., None]
    hz_f = np.clip(1 + er / np.radians(7.0), 0, 1) * 0.60
    col = col * (1 - hz_f[..., None]) + np.array((224, 218, 208), np.float32) * hz_f[..., None]
    blend = np.clip((0.1 - el_eff) / 0.9, 0, 1)
    sky = sky * (1 - blend[..., None]) + col * blend[..., None]
    # the designs above are display (sRGB) colours; Poser treats the env JPG as linear, so store linear values
    px = (np.clip(sky / 255.0, 0, 1) ** 2.2 * 255.0 + 0.5).astype(np.uint8)
    os.makedirs(os.path.dirname(SKY_JPG), exist_ok=True)
    Image.fromarray(px, "RGB").save(SKY_JPG, quality=95)


if not os.path.exists(SKY_JPG):
    build_sky()


# ----------------------------------------------------------------------------------------------- geometry helpers
def rrect_path(x0, x1, y0, y1, r, nc=8):
    """Closed rounded-rectangle path (ccw in XY) -> list of (x, y, nx, ny) with outward unit normals."""
    pts = []
    def line(ax, ay, bx, by, nx, ny):
        pts.append((ax, ay, nx, ny))
    def arc(cx, cy, a0, a1):
        for k in range(nc + 1):
            a = math.radians(a0 + (a1 - a0) * k / nc)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)))
    line_right = (1, 0); line_top = (0, 1); line_left = (-1, 0); line_bot = (0, -1)
    pts.append((x0 + r, y0, 0, -1))
    pts.append((x1 - r, y0, 0, -1))
    arc(x1 - r, y0 + r, -90, 0)
    pts.append((x1, y0 + r, 1, 0)); pts.append((x1, y1 - r, 1, 0))
    arc(x1 - r, y1 - r, 0, 90)
    pts.append((x1 - r, y1, 0, 1)); pts.append((x0 + r, y1, 0, 1))
    arc(x0 + r, y1 - r, 90, 180)
    pts.append((x0, y1 - r, -1, 0)); pts.append((x0, y0 + r, -1, 0))
    arc(x0 + r, y0 + r, 180, 270)
    return pts


def sweep_tube(geo, path, a, b, zc, K_sec=12, mi=0):
    """Sweep an elliptical cross-section (half-width a in-plane, half-depth b in Z) along a closed/open XY path."""
    n = len(path)
    base = len(geo.v)
    for i in range(n):
        x, y, nx, ny = path[i]
        for k in range(K_sec):
            th = 2 * math.pi * k / K_sec
            dd = a * math.cos(th); dz = b * math.sin(th)
            geo.v.append([x + nx * dd, y + ny * dd, zc + dz])
    closed = (abs(path[0][0] - path[-1][0]) < 1e-9 and abs(path[0][1] - path[-1][1]) < 1e-9)
    segs = n if closed else n - 1
    for i in range(segs):
        i2 = (i + 1) % n
        for k in range(K_sec):
            k2 = (k + 1) % K_sec
            a0 = base + i * K_sec + k; a1 = base + i * K_sec + k2
            b0 = base + i2 * K_sec + k; b1 = base + i2 * K_sec + k2
            geo.f.append([a0, a1, b1, b0]); geo.fm.append(mi)


def build_frame(geo, win, a=0.070, b=0.046, zc=-2.5 + 0.015, ma=0.046, mb=0.042):
    """Rounded-rect gasket ring + mullion bars for one window (outer rect x0,x1,y0,y1)."""
    x0, x1, y0, y1, r, vbar, hbars = win
    path = rrect_path(x0 + a, x1 - a, y0 + a, y1 - a, max(0.05, r - a))
    sweep_tube(geo, path, a, b, zc)
    for hy in hbars:
        sweep_tube(geo, [(x0 + 0.02, hy, 0, 1), (x1 - 0.02, hy, 0, 1)], ma, mb, zc)
    if vbar is not None:
        sweep_tube(geo, [(vbar, y0 + 0.02, 1, 0), (vbar, y1 - 0.02, 1, 0)], ma, mb, zc)


# ----------------------------------------------------------------------------------------------- build scene
def build():
    call("scene_new")
    call("camera_set", name="Main Camera", far=20000 * K)

    # ---- environment: cloud-sea sky (also lights the cabin) ----
    world(environment_image=SKY_JPG, environment_strength=0.38, cast_light=True)

    # ---- cream pod shell: floor, ceiling, cylindrical wall ----
    cyl("Floor", 0, -0.08, 0.8, 4.6, 0.08, 64, preset="glossy_plastic", color=[0.95, 0.93, 0.88], roughness=0.20)
    cyl("Ceiling", 0, 3.42, 0.8, 4.62, 0.10, 64, preset="matte", color=[0.55, 0.53, 0.48])
    # pod wall: 280-degree arc around the back (open toward the front wall, so the windows show the sky)
    pw = Geo(); NARC = 72
    a0, a1 = math.radians(40), math.radians(320)
    for i in range(NARC):
        t0 = a0 + (a1 - a0) * i / NARC; t1 = a0 + (a1 - a0) * (i + 1) / NARC
        x0, z0 = 4.6 * math.sin(t0), 0.8 - 4.6 * math.cos(t0)
        x1, z1 = 4.6 * math.sin(t1), 0.8 - 4.6 * math.cos(t1)
        pw.quad((x0, 0.0, z0), (x1, 0.0, z1), (x1, 3.42, z1), (x0, 3.42, z0))
    pw.flush("PodWall", preset="matte", color=[0.64, 0.62, 0.56], smooth=True)

    # ---- front wall at z=-2.5 with three window holes ----
    ZW = -2.5
    WINS = [
        (-2.735, -1.443, 0.244, 2.573, 0.30, -2.089, [1.731, 1.001]),   # left
        (-0.667, 0.726, 0.294, 2.285, 0.26, 0.237, [1.620, 0.916]),     # centre
        (0.778, 2.063, 0.254, 2.399, 0.29, 1.166, [1.647, 0.916]),      # right
    ]
    wg = Geo()
    edges = [-3.5, -2.735, -1.443, -0.667, 0.726, 0.778, 2.063, 3.5]
    holes = {-2.735: (-1.443, 0.244, 2.573), -0.667: (0.726, 0.294, 2.285), 0.778: (2.063, 0.254, 2.399)}
    for i in range(len(edges) - 1):
        xa, xb = edges[i], edges[i + 1]
        xm = (xa + xb) / 2; sx = xb - xa
        if xa in holes:
            _, yb, yt = holes[xa]
            wg.box(xm, yb / 2, ZW, sx, yb, 0.10)
            wg.box(xm, (yt + 3.42) / 2, ZW, sx, 3.42 - yt, 0.10)
        else:
            wg.box(xm, 3.42 / 2, ZW, sx, 3.42, 0.10)
    wg.flush("FrontWall", preset="matte", color=[0.71, 0.69, 0.62])

    fg = Geo()
    for w in WINS:
        build_frame(fg, w)
    fg.flush("WindowFrames", preset="matte", color=[0.16, 0.16, 0.155], smooth=True)

    # ---- fake windows around the back of the pod (for the 360 orbit video) ----
    bands = [(2.25, (8, 62, 124)), (2.02, (2, 84, 146)), (1.80, (0, 108, 168)), (1.58, (8, 126, 180)),
             (1.36, (34, 146, 180)), (1.14, (185, 172, 158)), (0.95, (236, 214, 186)), (0.74, (222, 228, 232)),
             (0.50, (196, 204, 212)), (0.28, (214, 219, 224))]
    fw = Geo(); bw = Geo()
    # place 6 bays on the back arc (+Z side): angle phi from +Z axis
    for k in range(6):
        phi = math.radians(-75 + k * 30)               # spread -75..+75 deg around +Z
        px_ = 4.55 * math.sin(phi); pz_ = 0.8 + 4.55 * math.cos(phi)
        ryaw = -math.degrees(phi)                      # rotate bay so its +Z normal faces the pod centre
        # bay: flat window 1.25 wide x 1.9 tall centered at y=1.28, built facing +Z then rotated about Y
        for bi in range(len(bands) - 1):
            top, bot = bands[bi][0], bands[bi + 1][0]
            # local quad at z=0.. facing +Z? build in local XY, then place via rotation
            g = Geo()
            g.quad((-0.58, bot, 0), (0.58, bot, 0), (0.58, top, 0), (-0.58, top, 0))
            # rotate by ryaw about Y then translate
            ca, sa = math.cos(math.radians(ryaw)), math.sin(math.radians(ryaw))
            for pv in g.v:
                vx, vy, vz = pv
                g2x = vx * ca + vz * sa; g2z = -vx * sa + vz * ca
                pv[0] = px_ + g2x * 0.90; pv[1] = vy; pv[2] = pz_ + g2z * 0.90
            kk = len(bw.v)
            bw.v += g.v; bw.f.append([kk, kk + 1, kk + 2, kk + 3]); bw.fm.append(bi)
        # frame ring (local XY, z=0), then rotate+translate
        g = Geo()
        sweep_tube(g, rrect_path(-0.625, 0.625, 0.30, 2.30, 0.24), 0.055, 0.04, 0.0)
        sweep_tube(g, [(0.0, 0.32, 1, 0), (0.0, 2.28, 1, 0)], 0.035, 0.035, 0.0)
        sweep_tube(g, [(-0.60, 1.34, 0, 1), (0.60, 1.34, 0, 1)], 0.035, 0.035, 0.0)
        ca, sa = math.cos(math.radians(ryaw)), math.sin(math.radians(ryaw))
        kk = len(fw.v)
        for pv in g.v:
            vx, vy, vz = pv
            fw.v.append([px_ + (vx * ca + vz * sa) * 0.90, vy, pz_ + (-vx * sa + vz * ca) * 0.90])
        for f in g.f:
            fw.f.append([kk + i for i in f]); fw.fm.append(0)
    bw.flush_multi("BackSky", [("Sky%d" % i, dict(preset="matte", color=[c[0] / 255.0, c[1] / 255.0, c[2] / 255.0]))
                                for i, c in enumerate([b[1] for b in bands[:-1]])])
    fw.flush("BackFrames", preset="matte", color=[0.16, 0.16, 0.155], smooth=True)

    # ---- the great white ring ----
    import woman
    rv, rq = woman.ring_mesh()
    g = Geo(); g.v = rv.tolist(); g.f = rq.tolist(); g.fm = [0] * len(rq)
    g.flush("Ring", preset="glossy_plastic", color=[0.74, 0.755, 0.775], roughness=0.05, smooth=True)

    # ---- red scoop chair (swept U-channel matched to the reference outline, examples/woman.py) ----
    import woman
    cv, cq = woman.chair_mesh()
    g = Geo(); g.v = cv.tolist(); g.f = cq.tolist(); g.fm = [0] * len(cq)
    g.flush("RedChair", preset="velvet", color=[0.40, 0.010, 0.018], roughness=0.40, specular=0.5, smooth=True)

    # ---- the woman: sculpted from scratch (examples/woman.py), posed to the reference silhouette ----
    build_woman()

    # ---- lights & softboxes (all behind the splash camera) ----
    panel("SoftKey", 0.95, 2.05, 2.72, 1.7, 1.25, rot=(90, 0, 0), color=(1.0, 0.96, 0.92), strength=2.0)
    panel("SoftFill", -1.95, 1.65, 2.62, 1.2, 1.6, rot=(90, 0, 0), color=(0.84, 0.91, 1.0), strength=1.1)
    light("point", "Key", translate=[1.1, 2.8, 2.5], intensity=0.28, color=[1.0, 0.97, 0.93], shadow=True)
    light("point", "Fill", translate=[-1.8, 1.5, 2.7], intensity=0.15, color=[1.0, 0.93, 0.84], shadow=False)
    light("point", "Top", translate=[0.2, 3.1, 0.2], intensity=0.15, color=[0.88, 0.94, 1.0], shadow=False)

    # ---- camera: level, looking straight at the front wall 4.4 m away ----
    cam([0.0, 1.23, 1.90], [0.0, 1.23, -2.5], focal=27.6)


def build_woman(voxel=0.0016):
    import woman
    vts, fcs, fm = woman.mesh(voxel=voxel)
    print("woman: %d verts, %d faces" % (len(vts), len(fcs)))
    g = Geo()
    g.v = vts.tolist(); g.f = fcs.tolist(); g.fm = fm.tolist()
    g.flush_multi("Woman", [
        ("Skin", dict(preset="skin", color=[0.80, 0.56, 0.46], translucence=0.3)),
        ("Suit", dict(preset="latex", color=[0.84, 0.845, 0.86], roughness=0.08)),
        ("Band", dict(preset="rubber", color=[0.012, 0.012, 0.012], roughness=0.35, specular=0.4)),
        ("Hair", dict(preset="hair")),
        ("Lips", dict(preset="skin", color=[0.62, 0.30, 0.30], roughness=0.3)),
        ("Lash", dict(preset="matte", color=[0.02, 0.014, 0.012])),
        ("Earring", dict(preset="plastic", color=[0.60, 0.02, 0.03], roughness=0.2)),
        ("Sole", dict(preset="latex", color=[0.84, 0.845, 0.86])),
    ], smooth=True)


# ----------------------------------------------------------------------------------------------- overlay composite
def trial_text(draw):
    from PIL import ImageFont
    fonts = [r"C:\Windows\Fonts\segoeuii.ttf", r"C:\Windows\Fonts\ariali.ttf", r"C:\Windows\Fonts\calibrii.ttf"]
    fpath = next((f for f in fonts if os.path.exists(f)), None)
    lines = ["Peter Gay", "FREE TRIAL", "14.0.516", "Software \u00a9 1991-2025 Bondware, Inc."]
    size = 17
    font = ImageFont.truetype(fpath, size) if fpath else None
    x, y = 28, 948
    for i, ln in enumerate(lines):
        yy = y + i * 21
        draw.text((x + 1, yy + 1), ln, font=font, fill=(0, 0, 0, 90))
        draw.text((x, yy), ln, font=font, fill=(255, 255, 255, 235))


def compose(raw_path, out_name="30_poser14_loading_screen"):
    from PIL import Image, ImageDraw
    im = Image.open(raw_path).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    logo = Image.open(os.path.join(ASSETS, "poser14_logo.png")).convert("RGB")
    im.paste(logo, (859, 853))
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    trial_text(ImageDraw.Draw(over))
    im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
    dst = os.path.join(OUT, out_name + ".png")
    im.save(dst)
    return dst


if __name__ == "__main__":
    build()
    if "--build-only" in sys.argv:
        print("scene30 built")
    elif "--preview" in sys.argv:
        preview("_preview30", 790, 545)
    elif "--test" in sys.argv:
        r = render("tests/s30_test", w=790, h=545, samples=10, superfly={"GlossyBounces": 3, "MaxBounces": 6})
        print("test render", r.get("seconds"))
    else:
        raw = render("30_poser14_loading_screen_raw", w=W, h=H, samples=24)
        print("render", raw.get("seconds"))
        print(compose(os.path.join(OUT, "30_poser14_loading_screen_raw.png")))
