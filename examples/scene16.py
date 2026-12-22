"""Scene 16: 24H LAUNDROMAT - a dome-headed droid waits among rows of glowing front-load washers under humming fluorescent tubes."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(16)
new_scene(figure=False)

# ---- room shell ----
prim("plane", "GroutBase", t=[0, -0.012, 0], params={"width": 20, "depth": 20}, smooth=False); mat("GroutBase", preset="matte", color=[0.25, 0.28, 0.25])
tile_floor("Lino", -4.2, -4.6, 4.2, 5.0, 0.42, [
    ("TileA", dict(preset="glossy_plastic", color=[0.88, 0.90, 0.83])),
    ("TileB", dict(preset="glossy_plastic", color=[0.38, 0.58, 0.45]))], gap=0.02)
WALL = dict(preset="matte", color=[0.80, 0.86, 0.78])
box("WallBack", 0, 1.5, -4.6, 8.6, 3.0, 0.14, **WALL)
box("WallL", -4.2, 1.5, 0.2, 0.14, 3.0, 9.8, **WALL)
box("WallR", 4.2, 1.5, 0.2, 0.14, 3.0, 9.8, **WALL)
box("WallStripe", 0, 1.55, -4.52, 8.4, 0.22, 0.04, preset="glossy_plastic", color=[0.10, 0.5, 0.55])
box("WallStripeR", 4.12, 1.55, 0.2, 0.04, 0.22, 9.7, preset="glossy_plastic", color=[0.10, 0.5, 0.55])
box("Ceiling", 0, 3.08, 0.2, 8.6, 0.16, 9.8, preset="matte", color=[0.82, 0.83, 0.78])
# fluorescent tubes in ceiling
tubes = Geo()
for ix in (-2.4, 0.0, 2.4):
    for iz in (-3.2, -1.0, 1.2, 3.4):
        tubes.box(ix, 2.97, iz, 0.16, 0.05, 1.5)
tubes.flush("Tubes", preset="neon", emission_color=[0.86, 1.0, 0.86], emission_strength=12)
for ix in (-2.4, 0.0, 2.4):
    for iz in (-3.2, -1.0, 1.2, 3.4):
        box("TubeFrame_%d_%d" % (int(ix * 10), int(iz * 10)), ix, 3.0, iz, 0.34, 0.04, 1.75, preset="brushed_steel")

# ---- washing machines ----
glow_cols = [[0.25, 0.72, 1.0], [0.25, 0.72, 1.0], [0.35, 0.95, 0.85], [1.0, 0.55, 0.75], [0.25, 0.72, 1.0]]
def washer(name, x, z, glow):
    box(name + "_body", x, 0.56, z, 0.72, 0.98, 0.70, preset="ceramic", color=[0.93, 0.93, 0.90])
    box(name + "_base", x, 0.045, z, 0.72, 0.09, 0.70, preset="dark_chrome")
    box(name + "_panel", x, 0.955, z + 0.365, 0.66, 0.16, 0.05, preset="glossy_plastic", color=[0.85, 0.86, 0.84])
    box(name + "_dial", x - 0.2, 0.955, z + 0.395, 0.14, 0.09, 0.02, preset="brushed_steel")
    box(name + "_led", x + 0.16, 0.955, z + 0.395, 0.16, 0.045, 0.02, preset="neon", emission_color=[0.3, 1.0, 0.45], emission_strength=9)
    box(name + "_disp", x + 0.0, 0.955, z + 0.395, 0.09, 0.05, 0.02, preset="neon", emission_color=[1.0, 0.45, 0.2], emission_strength=6)
    tor(name + "_ring", x, 0.52, z + 0.36, 0.225, 0.045, 40, 12, rot=[90, 0, 0], preset="chrome")
    cyl(name + "_glass", x, 0.52, z + 0.345, 0.20, 0.03, 36, rx=90, preset="neon", emission_color=list(glow), emission_strength=3.6)
    tor(name + "_inner", x, 0.52, z + 0.385, 0.16, 0.018, 32, 8, rot=[90, 0, 0], preset="dark_chrome")
    # soap drawer lip
    box(name + "_lip", x, 0.86, z + 0.355, 0.30, 0.03, 0.04, preset="dark_chrome")

for i in range(8):      # back row
    x = -2.7 + i * 0.77
    washer("WashB%d" % i, x, -3.75, glow_cols[i % len(glow_cols)])
for i in range(5):      # island row facing camera
    x = -1.58 + i * 0.79
    washer("WashF%d" % i, x, -0.95, glow_cols[(i + 1) % len(glow_cols)])
box("IslandSideL", -1.98, 0.56, -0.95, 0.05, 1.0, 0.72, preset="ceramic", color=[0.9, 0.9, 0.87])
box("IslandSideR", 1.98, 0.56, -0.95, 0.05, 1.0, 0.72, preset="ceramic", color=[0.9, 0.9, 0.87])
# detergent vending machine on the right
box("Vend", 3.55, 0.98, -3.2, 0.85, 1.95, 0.62, preset="glossy_plastic", color=[0.15, 0.35, 0.75])
box("VendWin", 3.55, 1.25, -2.885, 0.66, 1.0, 0.03, preset="neon", emission_color=[0.85, 0.95, 1.0], emission_strength=4.5)
for r in range(3):
    for c in range(4):
        box("VendItem%d_%d" % (r, c), 3.30 + c * 0.165, 0.92 + r * 0.30, -2.862, 0.13, 0.2, 0.02, preset="glossy_plastic",
            color=[[1.0, 0.4, 0.5], [0.4, 0.8, 1.0], [1.0, 0.85, 0.3], [0.5, 0.95, 0.5]][(r + c) % 4])
box("VendSlot", 3.55, 0.42, -2.88, 0.5, 0.18, 0.03, preset="black_gloss")
box("VendPanel", 3.55, 0.65, -2.88, 0.62, 0.06, 0.03, preset="brushed_steel")
# "24H" neon sign on the back wall
box("SignBox", 2.72, 2.38, -4.51, 1.55, 0.52, 0.05, preset="black_gloss")
for k, w in enumerate((0.26, 0.30, 0.06, 0.30)):
    box("SignBar%d" % k, 2.12 + [0, 0.38, 0.74, 0.82][k], 2.38, -4.47, w, 0.32, 0.04, preset="neon",
        emission_color=[1.0, 0.25, 0.6], emission_strength=11)
# wall clock
cyl("ClockFace", -2.9, 2.25, -4.5, 0.24, 0.04, 32, rx=90, preset="ceramic", color=[0.95, 0.95, 0.92])
tor("ClockRim", -2.9, 2.25, -4.44, 0.24, 0.025, 32, 8, rot=[90, 0, 0], preset="chrome")
box("ClockHandH", -2.9, 2.33, -4.42, 0.025, 0.16, 0.02, preset="black_gloss")
box("ClockHandM", -2.83, 2.25, -4.42, 0.14, 0.02, 0.02, preset="black_gloss")

# ---- folding table, basket, stool, plants ----
box("TableTop", -2.95, 0.78, 1.5, 1.7, 0.05, 0.85, preset="glossy_plastic", color=[0.92, 0.92, 0.88])
for i, (x, z) in enumerate([(-3.7, 1.15), (-2.2, 1.15), (-3.7, 1.85), (-2.2, 1.85)]):
    cyl("TableLeg%d" % i, x, 0.0, z, 0.03, 0.76, 14, preset="chrome")
for k, col in enumerate([[0.95, 0.5, 0.6], [0.45, 0.7, 1.0], [0.95, 0.88, 0.45], [0.55, 0.9, 0.6]]):
    box("TowelFold%d" % k, -3.55 + k * 0.42, 0.845 + (0.03 if k % 2 else 0), 1.5, 0.36, 0.085, 0.5, ry=(-4 + 3 * k), preset="matte", color=col)
# laundry basket beside the droid + tumbling clothes
cyl("Basket", 2.05, 0.0, 0.55, 0.30, 0.46, 28, preset="glossy_plastic", color=[0.92, 0.78, 0.35], cap=True)
tor("BasketRim", 2.05, 0.46, 0.55, 0.30, 0.03, 28, 10, preset="glossy_plastic", color=[0.85, 0.7, 0.28])
for k, col in enumerate([[0.95, 0.35, 0.45], [0.35, 0.7, 0.95], [0.95, 0.9, 0.55], [0.4, 0.85, 0.55]]):
    prim("sphere", "Cloth%d" % k, t=[2.05 + R.uniform(-0.15, 0.15), 0.42 + R.uniform(-0.02, 0.08), 0.55 + R.uniform(-0.15, 0.15)],
         s=[1.0, 0.6, 1.0], params={"radius": R.uniform(0.11, 0.16), "segments": 14, "rings": 8})
    mat("Cloth%d" % k, preset="matte", color=col)
# stool + detergent box on top of a washer
cyl("Stool", -2.85, 0.0, 0.35, 0.03, 0.5, 14, preset="chrome")
cyl("StoolSeat", -2.85, 0.5, 0.35, 0.20, 0.06, 24, preset="glossy_plastic", color=[0.85, 0.3, 0.35])
box("Detergent", -1.55, 1.17, -0.95, 0.30, 0.22, 0.18, ry=14, preset="glossy_plastic", color=[0.15, 0.5, 0.9])
box("DetergentLabel", -1.55, 1.18, -0.855, 0.2, 0.12, 0.02, ry=14, preset="neon", emission_color=[1.0, 0.85, 0.25], emission_strength=0.8)
# potted plant in the corner
cyl("Pot", -3.6, 0.0, -3.9, 0.24, 0.42, 24, r_top=0.30, preset="ceramic", color=[0.75, 0.4, 0.3])
for k in range(5):
    a = k * 1.25
    prim("sphere", "PlantLeaf%d" % k, t=[-3.6 + math.cos(a) * 0.2, 0.85 + 0.1 * (k % 2), -3.9 + math.sin(a) * 0.2],
         r=[0, -math.degrees(a), 25], s=[0.6, 1.0, 0.35], params={"radius": 0.35, "segments": 14, "rings": 8})
    mat("PlantLeaf%d" % k, preset="matte", color=[0.15, 0.45, 0.2])

# ---- the droid: a cream/teal dome unit beside the basket, eye glowing ----
bot = astro_bot("WasherDroid", 2.15, -0.35, h=0.95, body=(0.90, 0.89, 0.84), accent=(0.08, 0.48, 0.52), metal="aluminum", eye=(0.3, 0.95, 1.0))

panel("FillCeil", 0.2, 2.9, 2.6, 4.0, 3.0, rot=(180, 0, 0), color=(0.9, 1.0, 0.9), strength=2.6)
world(world_color=[0.58, 0.64, 0.58], background_color=[0.05, 0.07, 0.06])
cam([0.55, 1.42, 4.35], [0.10, 1.02, -2.0], focal=26)
print(render("16_laundromat_astromech")["seconds"])
