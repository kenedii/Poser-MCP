"""Scene 21: Y2K CYBER CAFE - translucent bondi-blue iMac-style PCs, neon signs, and a floating orb-bot waiter carrying a tray."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(21)
new_scene(figure=False)

# ---- room ----
box("Floor", 0, -0.05, 0, 16, 0.10, 16, preset="black_gloss", color=[0.02, 0.025, 0.045], roughness=0.03, reflectivity=0.65)
box("WallBack", 0, 1.7, -4.4, 14, 3.4, 0.16, preset="matte", color=[0.09, 0.08, 0.20])
box("WallL", -5.0, 1.7, 0, 0.16, 3.4, 10, preset="matte", color=[0.08, 0.07, 0.18])
box("WallR", 5.6, 1.7, 0, 0.16, 3.4, 10, preset="matte", color=[0.08, 0.07, 0.18])
box("Ceiling", 0, 3.45, 0, 14, 0.14, 10, preset="matte", color=[0.05, 0.05, 0.10])
# neon grid on the floor
grid = Geo()
for i in range(-12, 13):
    grid.box(i * 0.45, 0.004, 0.0, 0.014, 0.006, 11.0)
    grid.box(0.3, 0.004, i * 0.45 - 0.5, 10.5, 0.006, 0.014)
grid.flush("FloorGrid", preset="neon", emission_color=[0.10, 0.55, 0.95], emission_strength=1.6)
# ceiling neon strips
strips = Geo(); strips2 = Geo()
for iz, z in enumerate((-3.6, -1.8, 0.0, 1.8)):
    strips.box(0.3, 3.34, z, 9.0, 0.06, 0.10)
for ix in (-3.6, -1.2, 1.2, 3.6):
    strips2.box(0.3 + ix, 3.30, -0.9, 0.10, 0.06, 5.6)
strips.flush("NeonPink", preset="neon", emission_color=[1.0, 0.20, 0.65], emission_strength=9)
strips2.flush("NeonCyan", preset="neon", emission_color=[0.15, 0.85, 1.0], emission_strength=8)

# ---- translucent Y2K all-in-one computers ----
BONDI = [0.10, 0.55, 0.85]; GRAPE = [0.50, 0.25, 0.80]; TANG = [1.0, 0.45, 0.12]; LIME = [0.35, 0.82, 0.35]
def imac(name, x, z, color, screen=(0.35, 0.7, 1.0), strength=4.0, ry=0.0, scale=1.0):
    s = scale
    # foot + chin base
    box(name + "_foot", x, 0.02 * s, z, 0.34 * s, 0.045 * s, 0.30 * s, preset="clear_plastic", color=color)
    box(name + "_chin", x, 0.10 * s, z + 0.02 * s, 0.36 * s, 0.14 * s, 0.36 * s, preset="clear_plastic", color=color)
    # CRT shell (translucent back) + front bezel
    box(name + "_shell", x, 0.40 * s, z - 0.02 * s, 0.41 * s, 0.40 * s, 0.44 * s, preset="clear_plastic", color=color)
    box(name + "_bezel", x, 0.40 * s, z + 0.205 * s, 0.36 * s, 0.34 * s, 0.03 * s, preset="glossy_plastic", color=[0.88, 0.9, 0.92])
    box(name + "_screen", x, 0.405 * s, z + 0.222 * s, 0.29 * s, 0.25 * s, 0.02 * s, preset="neon", emission_color=list(screen), emission_strength=strength)
    box(name + "_logo", x, 0.115 * s, z + 0.205 * s, 0.07 * s, 0.03 * s, 0.02 * s, preset="chrome")
    # keyboard + mouse
    box(name + "_kb", x, 0.03 * s, z + 0.42 * s, 0.34 * s, 0.03 * s, 0.14 * s, preset="clear_plastic", color=color, opacity=0.65)
    box(name + "_keys", x, 0.048 * s, z + 0.42 * s, 0.28 * s, 0.012 * s, 0.10 * s, preset="beige_plastic")
    prim("sphere", name + "_mouse", t=[x + 0.28 * s, 0.03 * s, z + 0.42 * s], s=[1.0, 0.5, 1.0], params={"radius": 0.055 * s, "segments": 14, "rings": 8})
    mat(name + "_mouse", preset="clear_plastic", color=color, opacity=0.75)

def desk(name, x, z, w=2.2, d=0.95):
    box(name + "_top", x, 0.76, z, w, 0.06, d, preset="glossy_plastic", color=[0.82, 0.84, 0.9], roughness=0.2)
    box(name + "_edge", x, 0.72, z + d / 2 - 0.02, w, 0.05, 0.05, preset="neon", emission_color=[0.2, 0.8, 1.0], emission_strength=4)
    for s in (-1, 1):
        box("%s_leg%d" % (name, 1 if s > 0 else 0), x + s * (w / 2 - 0.08), 0.37, z, 0.08, 0.74, d - 0.14, preset="chrome")
desk("DeskL", -2.55, -2.7, 2.6, 1.0)
desk("DeskB", -0.3, -3.1, 1.9, 0.9)
imac("MacL1", -3.35, -2.75, BONDI, screen=(0.3, 0.65, 1.0), ry=10)
imac("MacL2", -2.45, -2.7, GRAPE, screen=(0.85, 0.45, 1.0), ry=4)
imac("MacL3", -1.62, -2.72, TANG, screen=(1.0, 0.6, 0.3), ry=-6)
imac("MacB1", -0.75, -3.15, LIME, screen=(0.35, 1.0, 0.55), ry=6)
imac("MacB2", 0.15, -3.1, BONDI, screen=(0.35, 0.75, 1.0), ry=-4)
# gaming chairs (simple) in front of desks
for i, (x, z, col) in enumerate([(-3.1, -1.85, [0.12, 0.12, 0.14]), (-1.95, -1.85, [0.12, 0.12, 0.14]), (-0.3, -2.25, [0.12, 0.12, 0.14])]):
    box("ChairSeat%d" % i, x, 0.48, z, 0.5, 0.09, 0.5, preset="matte", color=col)
    box("ChairBack%d" % i, x, 0.85, z + 0.24, 0.48, 0.66, 0.09, preset="matte", color=col)
    box("ChairTrim%d" % i, x, 0.85, z + 0.19, 0.36, 0.5, 0.03, preset="neon", emission_color=[[1, 0.2, 0.6], [0.2, 0.85, 1], [1, 0.2, 0.6]][i], emission_strength=3)
    cyl("ChairPost%d" % i, x, 0.06, z, 0.04, 0.42, 14, preset="chrome")
    for k in range(5):
        a = k * 2 * math.pi / 5
        box("ChairStar%d_%d" % (i, k), x + math.cos(a) * 0.24, 0.045, z + math.sin(a) * 0.24, 0.48, 0.035, 0.05, ry=math.degrees(a), preset="dark_chrome")

# ---- service counter on the right with espresso machine + register ----
CX, CZ = 2.35, -1.35
box("CounterBody", CX, 0.52, CZ, 3.4, 1.04, 0.85, preset="glossy_plastic", color=[0.10, 0.10, 0.16], roughness=0.15)
box("CounterTop", CX, 1.08, CZ, 3.56, 0.08, 1.0, preset="glossy_plastic", color=[0.85, 0.87, 0.92], roughness=0.1, reflectivity=0.3)
box("CounterNeon", CX, 0.98, CZ + 0.435, 3.4, 0.06, 0.03, preset="neon", emission_color=[1.0, 0.2, 0.65], emission_strength=9)
box("CounterPanelA", CX - 0.9, 0.55, CZ + 0.43, 1.2, 0.5, 0.03, preset="glossy_plastic", color=[0.15, 0.55, 0.85], roughness=0.2)
box("CounterPanelB", CX + 0.55, 0.55, CZ + 0.43, 1.1, 0.5, 0.03, preset="glossy_plastic", color=[0.55, 0.3, 0.85], roughness=0.2)
# espresso machine
box("Espresso", 1.35, 1.32, CZ - 0.05, 0.62, 0.40, 0.46, preset="chrome")
box("EspressoTop", 1.35, 1.55, CZ - 0.05, 0.66, 0.06, 0.50, preset="dark_chrome")
box("EspressoTray", 1.35, 1.12, CZ + 0.14, 0.5, 0.03, 0.18, preset="brushed_steel")
for s in (-0.14, 0.14):
    cyl("EspressoGroup%d" % (1 if s > 0 else 0), 1.35 + s, 1.13, CZ + 0.18, 0.05, 0.09, 14, preset="dark_chrome")
    cyl("EspressoCup%d" % (1 if s > 0 else 0), 1.35 + s, 1.12, CZ + 0.26, 0.042, 0.07, 14, preset="ceramic", color=[0.95, 0.93, 0.88])
for k, col in enumerate([[1.0, 0.5, 0.2], [0.9, 0.2, 0.3], [0.4, 0.85, 0.4]]):
    cyl("Syrup%d" % k, 1.0 + k * 0.09, 1.14, CZ - 0.3, 0.03, 0.24, 12, preset="glossy_plastic", color=col)
# cash register
box("RegisterBase", 3.25, 1.20, CZ - 0.05, 0.52, 0.20, 0.46, preset="beige_plastic")
box("RegisterKeypad", 3.25, 1.31, CZ + 0.02, 0.42, 0.06, 0.3, preset="dark_chrome")
box("RegisterScreen", 3.25, 1.48, CZ - 0.12, 0.42, 0.20, 0.10, rx=-14, preset="black_gloss")
box("RegisterLcd", 3.25, 1.49, CZ - 0.055, 0.34, 0.11, 0.02, rx=-14, preset="neon", emission_color=[0.3, 1.0, 0.5], emission_strength=7)
box("RegisterDrawer", 3.25, 1.115, CZ + 0.18, 0.5, 0.09, 0.04, preset="brushed_steel")
# tips jar + stack of cups + a slice of cake under a dome
cyl("CupStack", 2.75, 1.12, CZ - 0.28, 0.045, 0.22, 16, preset="ceramic", color=[0.95, 0.93, 0.88])
cyl("CupStack2", 2.86, 1.12, CZ - 0.32, 0.045, 0.16, 16, preset="ceramic", color=[0.95, 0.93, 0.88])
cyl("CakeStand", 1.95, 1.12, CZ - 0.22, 0.16, 0.03, 24, preset="ceramic", color=[0.95, 0.95, 0.95])
prim("dome", "CakeDome", t=[1.95, 1.15, CZ - 0.22], params={"radius": 0.16, "height": 0.16, "segments": 24, "rings": 8}, material="GlassDome")
mat("CakeDome", preset="glass")
cyl("Cake", 1.95, 1.15, CZ - 0.22, 0.11, 0.09, 20, preset="glossy_plastic", color=[1.0, 0.55, 0.7])

# ---- wall decor: neon signs, posters, wall-mounted TV ----
box("SignBackBox", -2.3, 2.55, -4.28, 3.6, 1.15, 0.10, preset="black_gloss")
for k, (x, w) in enumerate([(-3.55, 0.42), (-3.02, 0.30), (-2.55, 0.42), (-2.0, 0.34), (-1.5, 0.42), (-1.02, 0.30)]):
    box("SignGlyph%d" % k, x, 2.55, -4.20, w, 0.62, 0.05, preset="neon",
        emission_color=[[1.0, 0.2, 0.65], [0.15, 0.85, 1.0]][k % 2], emission_strength=11)
tor("SignAt", -0.5, 2.55, -4.20, 0.28, 0.05, 32, 10, rot=[90, 0, 0], preset="neon", emission_color=[1.0, 0.82, 0.2], emission_strength=11)
# wall TV showing a bright screen (top right of back wall)
box("WallTVFrame", 3.1, 2.5, -4.26, 1.9, 1.15, 0.12, preset="black_gloss")
box("WallTVScreen", 3.1, 2.5, -4.18, 1.68, 0.94, 0.03, preset="neon", emission_color=[0.15, 0.25, 0.8], emission_strength=3.4)
for k, col in enumerate([[1.0, 0.3, 0.5], [0.3, 0.9, 1.0], [1.0, 0.85, 0.3]]):
    box("WallTVGlyph%d" % k, 2.55 + k * 0.55, 2.52, -4.15, 0.36, 0.36, 0.02, preset="neon", emission_color=col, emission_strength=7)
# framed posters on the left wall
for i, (z, col, col2) in enumerate([(-2.6, [0.85, 0.2, 0.45], [1.0, 0.85, 0.3]), (-1.1, [0.15, 0.4, 0.75], [0.2, 0.95, 1.0])]):
    box("Poster%d" % i, -4.90, 2.0, z, 0.05, 1.3, 0.95, preset="glossy_plastic", color=[0.06, 0.06, 0.1])
    box("PosterIn%d" % i, -4.86, 2.0, z, 0.03, 1.15, 0.8, preset="glossy_plastic", color=col)
    prim("sphere", "PosterOrb%d" % i, t=[-4.83, 2.1, z], s=[0.03, 1.0, 1.0], params={"radius": 0.3, "segments": 20, "rings": 10})
    mat("PosterOrb%d" % i, preset="neon", emission_color=col2, emission_strength=2.2)

# ---- the waiter: floating orb bot with a tray ----
BOTX, BOTY, BOTZ = 1.55, 1.62, 0.35
bot = orb_bot("WaiterBot", BOTX, BOTY, BOTZ, r=0.30, body_preset="chrome", eye=(1.0, 0.35, 0.75), accent=(0.2, 0.9, 1.0), pods=True)
# tray held in front-right, with a glowing drink
TX_, TY_, TZ_ = BOTX + 0.10, BOTY - 0.34, BOTZ + 0.56
box("TrayArm", BOTX + 0.08, BOTY - 0.24, BOTZ + 0.32, 0.06, 0.06, 0.26, rx=22, preset="dark_chrome")
cyl("Tray", TX_, TY_, TZ_, 0.27, 0.028, 32, preset="chrome")
sph("TrayRim", TX_, TY_ + 0.035, TZ_, 0.045, 14, 8, preset="neon", emission_color=[0.2, 0.9, 1.0], emission_strength=10) if False else None
tor("TrayLip", TX_, TY_ + 0.028, TZ_, 0.27, 0.016, 32, 8, preset="gold")
cyl("DrinkCup", TX_ - 0.09, TY_ + 0.03, TZ_ + 0.05, 0.05, 0.15, 20, r_top=0.065, preset="clear_plastic", color=[0.4, 0.9, 1.0], opacity=0.6)
cyl("DrinkLiquid", TX_ - 0.09, TY_ + 0.035, TZ_ + 0.05, 0.042, 0.09, 16, preset="neon", emission_color=[1.0, 0.3, 0.65], emission_strength=4.5)
cyl("Straw", TX_ - 0.07, TY_ + 0.12, TZ_ + 0.05, 0.008, 0.17, 8, rz=12, preset="neon", emission_color=[1.0, 0.9, 0.3], emission_strength=6)
cyl("CoffeeCup", TX_ + 0.11, TY_ + 0.03, TZ_ - 0.08, 0.045, 0.08, 16, preset="ceramic", color=[0.96, 0.94, 0.9])
tor("CoffeeHandle", TX_ + 0.11, TY_ + 0.08, TZ_ - 0.08, 0.035, 0.012, 16, 6, rot=[0, 0, 90], preset="ceramic", color=[0.96, 0.94, 0.9])
# little hover glow under the bot
prim("sphere", "HoverGlow", t=[BOTX, 0.02, BOTZ], s=[1.0, 0.05, 1.0], params={"radius": 0.5, "segments": 20, "rings": 8})
mat("HoverGlow", preset="neon", emission_color=[1.0, 0.25, 0.7], emission_strength=2.0)

# ---- plants / details ----
cyl("PlantPot", 4.4, 0.0, 2.4, 0.3, 0.45, 24, r_top=0.36, preset="glossy_plastic", color=[0.15, 0.15, 0.2])
for k in range(7):
    a = k * 0.9
    prim("sphere", "PlantLeaf%d" % k, t=[4.4 + math.cos(a) * 0.25, 1.05 + 0.18 * (k % 3), 2.4 + math.sin(a) * 0.25],
         r=[0, -math.degrees(a), 20 + 10 * (k % 2)], s=[0.55, 1.0, 0.32], params={"radius": 0.44, "segments": 14, "rings": 8})
    mat("PlantLeaf%d" % k, preset="matte", color=[0.10, 0.35 + 0.04 * (k % 2), 0.2])

# ---- lights / reflections ----
panel("SoftBotL", -1.7, 1.7, 5.6, 1.8, 1.8, rot=(0, 45, 90), color=(1.0, 0.35, 0.75), strength=5.0)
panel("SoftBotR", 2.9, 1.7, 5.6, 1.8, 1.8, rot=(0, -45, -90), color=(0.3, 0.85, 1.0), strength=5.0)
panel("SoftTop", 1.3, 3.2, 1.8, 3.0, 2.4, rot=(180, 0, 0), color=(0.7, 0.8, 1.0), strength=3.0)
light("point", "CounterGlow", translate=[2.4, 2.2, -0.6], intensity=1.0, color=[1.0, 0.55, 0.8], shadow=False)
world(world_color=[0.10, 0.10, 0.22], background_color=[0.02, 0.02, 0.05])
cam([0.35, 1.36, 4.25], [0.75, 1.22, -1.6], focal=24)
print(render("21_cyber_cafe_y2k")["seconds"])
