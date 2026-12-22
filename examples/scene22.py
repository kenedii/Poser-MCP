"""Scene 22: Y2K UTOPIA SKYWAY (daytime) - jetpack android soaring over a gleaming white-and-chrome city of tomorrow."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(22)
new_scene(figure=True)

env_sky("utopia_day", top=(0.10, 0.34, 0.88), horizon=(0.72, 0.88, 1.0), bottom=(0.55, 0.68, 0.86),
        sun={"azimuth": 205, "elevation": 38, "color": [1.0, 0.97, 0.9], "size": 4.5, "glow": 0.4}, strength=1.55)

# ---- plaza floor (white polished) with inlaid rings ----
box("Plaza", 0, -0.1, -12, 200, 0.2, 180, preset="glossy_plastic", color=[0.90, 0.92, 0.95], roughness=0.12, reflectivity=0.25)
for k, (rad, col) in enumerate([(7.5, [0.15, 0.65, 0.95]), (5.2, [1.0, 0.62, 0.15]), (3.0, [0.9, 0.94, 0.98])]):
    tor("PlazaRing%d" % k, 0.0, 0.015, -8.0, rad, 0.16, 72, 8, preset="glossy_plastic", color=col, roughness=0.1)
sph("PlazaCore", 0.0, 0.05, -8.0, 1.1, 32, 10, preset="chrome")

# ---- city skyline (one Geo mesh, multi-material) ----
city = Geo()
MI = {"white": 0, "glass": 1, "pearl": 2, "gold": 3, "dark": 4, "slate": 5}
def tower(x, z, w, d, h, style="white"):
    city.box(x, h / 2, z, w, h, d, mi=MI[style])
    # vertical glass stripes on the front (+Z) face
    n = max(2, int(w / 2.2))
    for i in range(n):
        gx = x - w / 2 + (i + 0.5) * w / n
        city.box(gx, h * 0.52, z + d / 2 + 0.03, w / n * 0.55, h * 0.82, 0.06, mi=MI["glass"])
    # setback crown
    if style in ("white", "pearl"):
        city.box(x, h + 1.3, z, w * 0.55, 2.6, d * 0.55, mi=MI[style])
        city.sphere(x, h + 2.6, z, min(w, d) * 0.34, 12, 6, mi=MI["pearl"] if style == "white" else MI["glass"])
    elif style == "glass":
        city.box(x, h + 0.9, z, w * 0.7, 1.8, d * 0.7, mi=MI["white"])
        city.box(x, h + 3.4, z, 0.22, 4.4, 0.22, mi=MI["gold"])
    elif style == "slate":
        city.box(x, h + 1.0, z, w * 0.8, 2.0, d * 0.8, mi=MI["gold"])
city.box(0, -0.6, -40, 260, 1.2, 180, mi=MI["slate"])   # distant ground band
# ---- mid-ground district (visible behind the plaza) ----
specs = [(-30, -48, 9, 9, 30, "white"), (-18, -44, 7, 7, 22, "glass"), (-8, -56, 10, 10, 40, "pearl"), (4, -50, 8, 8, 27, "white"),
         (15, -46, 7, 7, 19, "slate"), (25, -52, 10, 9, 34, "glass"), (-42, -58, 12, 10, 44, "pearl"), (38, -60, 11, 11, 42, "white"),
         (-22, -72, 14, 12, 56, "white"), (-3, -78, 13, 12, 62, "glass"), (16, -74, 12, 12, 50, "pearl"), (34, -82, 15, 12, 60, "white"),
         (-48, -80, 13, 12, 52, "glass"), (52, -84, 14, 13, 58, "pearl"), (-12, -100, 18, 14, 80, "white"), (24, -104, 16, 14, 78, "glass"),
         (-38, -108, 17, 14, 74, "pearl"), (48, -110, 18, 15, 82, "white"), (2, -112, 20, 15, 92, "white"), (-64, -104, 15, 14, 64, "slate"),
         (68, -100, 15, 14, 66, "glass"),
         # side towers framing the plaza
         (-34, -22, 8, 8, 24, "glass"), (-40, -6, 7, 9, 16, "white"), (-44, 10, 9, 9, 20, "pearl"),
         (33, -24, 8, 8, 22, "white"), (39, -8, 8, 8, 17, "pearl"), (44, 8, 9, 9, 21, "glass")]
for (x, z, w, d, h, st) in specs:
    tower(x, z, w, d, h, st)
city.flush_multi("City", [("CityWhite", {"preset": "glossy_plastic", "color": [0.92, 0.93, 0.95], "roughness": 0.15, "reflectivity": 0.2}),
                          ("CityGlass", {"preset": "glass", "color": [0.10, 0.42, 0.62], "roughness": 0.04}),
                          ("CityPearl", {"preset": "glossy_plastic", "color": [0.93, 0.88, 0.80], "roughness": 0.2, "reflectivity": 0.2}),
                          ("CityGold", {"preset": "gold", "roughness": 0.2}),
                          ("CityDark", {"preset": "dark_chrome"}),
                          ("CitySlate", {"preset": "glossy_plastic", "color": [0.55, 0.62, 0.72], "roughness": 0.25})])

# ---- elevated monorail track crossing behind the plaza ----
box("TrackBeam", 0, 7.2, -24, 150, 0.5, 1.1, preset="glossy_plastic", color=[0.92, 0.93, 0.95], roughness=0.2)
box("TrackStripe", 0, 7.2, -23.42, 150, 0.16, 0.06, preset="glossy_plastic", color=[0.10, 0.6, 0.95])
box("TrackStripe2", 0, 6.96, -23.42, 150, 0.06, 0.06, preset="gold")
for k in range(-6, 7):
    x = k * 12.0
    cyl("TrackPylon%d" % k, x, 0.0, -24, 0.55, 6.95, 20, r_top=0.38, preset="glossy_plastic", color=[0.90, 0.91, 0.94], roughness=0.2)
    box("TrackPylonCap%d" % k, x, 6.9, -24, 1.5, 0.36, 1.3, preset="glossy_plastic", color=[0.85, 0.86, 0.9])
# monorail pods (3 cars, sleek rounded white with teal window band)
for k, x in enumerate([-16.0, -9.0, -2.0]):
    prim("sphere", "Mono%d" % k, t=[x, 8.15, -24], s=[5.6, 1.0, 1.15], params={"radius": 0.95, "segments": 28, "rings": 14})
    mat("Mono%d" % k, preset="glossy_plastic", color=[0.94, 0.95, 0.97], roughness=0.12, reflectivity=0.25)
    for s in (-1, 1):
        prim("sphere", "MonoWin%d_%d" % (k, 1 if s > 0 else 0), t=[x + s * 2.5, 8.2, -24 + 0.42], s=[1.4, 0.62, 0.8], params={"radius": 0.95, "segments": 20, "rings": 10})
        mat("MonoWin%d_%d" % (k, 1 if s > 0 else 0), preset="glossy_plastic", color=[0.05, 0.16, 0.28], roughness=0.02, reflectivity=0.6)
    box("MonoGlow%d" % k, x, 7.9, -24 + 1.08, 4.0, 0.10, 0.06, preset="neon", emission_color=[0.25, 0.85, 1.0], emission_strength=6)

# ---- plaza details: planters with lollipop trees, blobject sculptures, fountains, lamps ----
def planter(x, z, col=[0.95, 0.96, 0.98]):
    cyl("Planter_%d_%d" % (int(x * 10), int(z * 10)), x, 0.0, z, 0.75, 0.75, 28, r_top=0.9, preset="glossy_plastic", color=col, roughness=0.25)
    cyl("Trunk_%d_%d" % (int(x * 10), int(z * 10)), x, 0.75, z, 0.14, 2.2, 14, preset="ceramic", color=[0.85, 0.82, 0.78])
    for k, (dx, dy, dz, rr, g) in enumerate([(0, 3.3, 0, 1.15, 0.45), (0.5, 2.9, 0.3, 0.8, 0.5), (-0.45, 2.95, -0.2, 0.82, 0.4)]):
        sph("Foliage_%d_%d_%d" % (int(x * 10), int(z * 10), k), x + dx, dy, z + dz, rr, 20, 12, preset="matte", color=[0.16, g, 0.24])
for (x, z) in [(-7.5, -12.5), (-13.0, -6.0), (9.5, -13.0), (14.5, -5.5), (-16.0, -17.0), (17.0, -17.5), (-6.0, -19.0), (7.5, -20.0)]:
    planter(x, z)
# blobject sculptures hovering / resting on pedestals (Y2K translucent squishy shapes)
blobs = [(-9.5, 0.9, -5.0, 1.5, [1.0, 0.5, 0.15], "glossy_plastic"), (11.5, 0.9, -3.5, 1.35, [0.15, 0.65, 0.95], "clear_plastic"),
         (-12.5, 3.2, -15.0, 1.8, [0.92, 0.25, 0.55], "glossy_plastic"), (12.5, 4.2, -15.5, 1.6, [0.45, 0.86, 0.3], "glossy_plastic")]
for k, (x, y, z, r, col, pr) in enumerate(blobs):
    prim("sphere", "Blob%d" % k, t=[x, y, z], s=[1.3, 0.85, 1.0], r=[0, k * 35, 12], params={"radius": r, "segments": 32, "rings": 18})
    mat("Blob%d" % k, preset=pr, color=col, roughness=0.08, reflectivity=0.3)
# pedestals
for k, (x, z, r) in enumerate([(-9.5, -5.0, 1.2), (11.5, -3.5, 1.1)]):
    cyl("BlobPed%d" % k, x, 0.0, z, r, 0.32, 28, r_top=r * 0.9, preset="glossy_plastic", color=[0.93, 0.94, 0.96], roughness=0.15)
    tor("BlobPedRing%d" % k, x, 0.34, z, r * 0.92, 0.06, 36, 8, preset="neon", emission_color=[0.2, 0.85, 1.0], emission_strength=7)
# floating ring sculpture
tor("BigRing", 0.0, 11.5, -30.0, 6.5, 0.42, 72, 16, rot=[68, 0, 14], preset="gold")
# fountain jets near the plaza centre
for k, (x, z, h) in enumerate([(-3.2, -8.8, 2.2), (3.2, -8.8, 2.2), (0.0, -11.2, 3.0), (-1.8, -10.3, 1.8), (1.8, -10.3, 1.8)]):
    cyl("Jet%d" % k, x, 0.0, z, 0.07, h, 10, r_top=0.02, preset="clear_plastic", color=[0.55, 0.85, 1.0], opacity=0.55)
# flying cars in the distance + light trails
cars = [(-22, 13.5, -34, 3.2), (16, 16.0, -44, 3.6), (32, 11.0, -30, 2.9), (-38, 18.0, -56, 3.8), (-6, 20.0, -66, 4.2), (44, 21.0, -70, 4.4), (8, 10.5, -26, 2.4)]
trail = Geo()
for k, (x, y, z, s) in enumerate(cars):
    prim("sphere", "FlyCar%d" % k, t=[x, y, z], s=[2.2 * s / 3, 0.9 * s / 3, s / 3], params={"radius": 1.0, "segments": 20, "rings": 10})
    mat("FlyCar%d" % k, preset="glossy_plastic", color=[[0.95, 0.95, 0.97], [0.95, 0.55, 0.2], [0.2, 0.6, 0.95]][k % 3], roughness=0.12)
    prim("sphere", "FlyWin%d" % k, t=[x + 0.2 * s, y + 0.12 * s, z + 0.36 * s], s=[1.0 * s / 3, 0.5 * s / 3, 0.55 * s / 3], params={"radius": 1.0, "segments": 14, "rings": 8})
    mat("FlyWin%d" % k, preset="glossy_plastic", color=[0.05, 0.15, 0.26], roughness=0.03)
    trail.box(x - 0.9 * s + 0.0, y - 0.38 * s, z, 7.0 * s, 0.05, 0.05, mi=0)
    trail.box(x - 1.0 * s, y - 0.40 * s, z + 0.18 * s, 7.0 * s, 0.05, 0.05, mi=1)
trail.flush_multi("FlyTrails", [("TrailA", {"preset": "neon", "emission_color": [1.0, 0.45, 0.15], "emission_strength": 5}),
                                ("TrailB", {"preset": "neon", "emission_color": [0.2, 0.85, 1.0], "emission_strength": 5})])

# ---- the jetpack android hero (Andy) ----
HX, HY, HZ = 0.2, 3.05, 1.6
POSEF = {
    "Right Shoulder": {"Up-Down": -118, "Back-Front": 8}, "Right Forearm": {"Bend": 14}, "Right Hand": {"RightGrasp": 1.0},
    "Left Shoulder": {"Down-Up": -62, "Front-Back": -18}, "Left Forearm": {"Bend": -28},
    "Chest": {"Bend": -10}, "Head": {"Bend": -10, "Twist": 16},
    "Left Thigh": {"Bend": 28}, "Left Shin": {"Bend": 62}, "Left Foot": {"Bend": 28},
    "Right Thigh": {"Bend": -22}, "Right Shin": {"Bend": 38}, "Right Foot": {"Bend": 36},
}
pose_free(POSEF)
call("actor_set", name="Body", figure=FIG, translate=v([HX, HY, HZ]), rotate=[10, 14, -5])
# jetpack: chrome twin-thruster backpack (mounted on the back, spans waist to shoulders; HY = hip height)
for s in (-1, 1):
    cyl("JetTank%d" % (1 if s > 0 else 0), HX + s * 0.12, HY + 0.54, HZ - 0.24, 0.105, 0.56, 24, r_top=0.075, preset="chrome")
    cyl("JetNozzle%d" % (1 if s > 0 else 0), HX + s * 0.12, HY + 0.38, HZ - 0.24, 0.085, 0.16, 20, r_top=0.115, preset="dark_chrome")
    cyl("JetFlame%d" % (1 if s > 0 else 0), HX + s * 0.12, HY - 0.08, HZ - 0.24, 0.03, 0.46, 16, r_top=0.10, preset="neon", emission_color=[0.3, 0.85, 1.0], emission_strength=16)
    cyl("JetFlameCore%d" % (1 if s > 0 else 0), HX + s * 0.12, HY + 0.10, HZ - 0.24, 0.02, 0.28, 12, r_top=0.06, preset="neon", emission_color=[1.0, 0.95, 0.8], emission_strength=24)
    tor("JetBand%d" % (1 if s > 0 else 0), HX + s * 0.12, HY + 0.74, HZ - 0.24, 0.095, 0.022, 24, 8, preset="gold")
box("JetPack", HX, HY + 0.80, HZ - 0.19, 0.40, 0.50, 0.16, preset="glossy_plastic", color=[0.92, 0.93, 0.95], roughness=0.15)
box("JetPackLed", HX, HY + 0.94, HZ - 0.105, 0.20, 0.07, 0.02, preset="neon", emission_color=[1.0, 0.45, 0.15], emission_strength=10)
box("JetStrapL", HX - 0.16, HY + 0.86, HZ - 0.08, 0.07, 0.06, 0.24, preset="dark_chrome")
box("JetStrapR", HX + 0.16, HY + 0.86, HZ - 0.08, 0.07, 0.06, 0.24, preset="dark_chrome")
for s in (-1, 1):   # small swept wings
    box("JetWing%d" % (1 if s > 0 else 0), HX + s * 0.36, HY + 0.84, HZ - 0.22, 0.42, 0.05, 0.22, rz=-s * 18, preset="chrome")
    box("JetWingTip%d" % (1 if s > 0 else 0), HX + s * 0.55, HY + 0.78, HZ - 0.22, 0.05, 0.16, 0.18, preset="glossy_plastic", color=[1.0, 0.45, 0.15])
    box("JetWingGlow%d" % (1 if s > 0 else 0), HX + s * 0.575, HY + 0.78, HZ - 0.22, 0.02, 0.10, 0.12, preset="neon", emission_color=[1.0, 0.45, 0.15], emission_strength=12)

# ---- robot friends watching from the plaza: astro bot + orb bot ----
astro_bot("SkyPal", -4.6, -4.2, h=1.0, body=(0.92, 0.93, 0.95), accent=(1.0, 0.5, 0.15), metal="chrome", eye=(0.25, 1.0, 1.0))
orb_bot("RingPal", 5.0, 1.9, -3.4, r=0.34, body_preset="chrome", eye=(1.0, 0.35, 0.2), accent=(0.2, 0.9, 1.0))

# ---- softboxes for chrome reflections ----
panel("SkyTop", 0.2, 12.0, 4.0, 9.0, 7.0, rot=(180, 0, 0), color=(0.85, 0.93, 1.0), strength=4.0)
panel("SoftL", -8.0, 4.2, 2.0, 5.5, 5.5, rot=(0, 60, 90), color=(1.0, 0.85, 0.7), strength=5.0)
panel("SoftR", 8.0, 4.2, 2.0, 5.5, 5.5, rot=(0, -60, -90), color=(0.65, 0.85, 1.0), strength=5.0)
light("point", "JetGlow", translate=[HX, HY + 0.35, HZ - 0.3], intensity=1.4, color=[0.35, 0.8, 1.0], shadow=False)
call("camera_set", name="Main Camera", far=12000 * K)
cam([0.9, 2.9, 11.5], [-0.5, 4.1, -12.0], focal=24)
print(render("22_y2k_utopia_skyway")["seconds"])
