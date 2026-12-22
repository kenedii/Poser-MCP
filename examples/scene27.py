"""Scene 27: CHROME DINER AT DUSK - a dome-headed waiter droid serves a strawberry milkshake under neon, beside a glowing jukebox."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(27)
new_scene(figure=False)
H = 3.2

# ---- room: walls, checker floor, ceiling ----
box("FloorBase", 0, -0.06, 0, 9.3, 0.10, 11.0, preset="matte", color=[0.05, 0.05, 0.06])
tile_floor("DinerFloor", -4.6, -5.1, 4.7, 5.6, 0.64, [
    ("CheckerA", dict(preset="glossy_plastic", color=[0.045, 0.045, 0.055], roughness=0.08, reflectivity=0.35)),
    ("CheckerB", dict(preset="glossy_plastic", color=[0.88, 0.86, 0.78], roughness=0.08, reflectivity=0.3))], gap=0.02)
box("WallBack", 0, H / 2, -5.25, 9.4, H, 0.16, preset="glossy_plastic", color=[0.84, 0.80, 0.68], roughness=0.35)
box("WallCast", -4.72, H / 2, 0.2, 0.16, H, 11.0, preset="glossy_plastic", color=[0.80, 0.76, 0.64], roughness=0.35)
box("WallFront", 0, H / 2, 5.65, 9.4, H, 0.16, preset="glossy_plastic", color=[0.76, 0.72, 0.62], roughness=0.35)
box("Ceiling", 0, H + 0.07, 0.2, 9.4, 0.14, 11.2, preset="glossy_plastic", color=[0.86, 0.84, 0.78], roughness=0.5)
box("WainscotBack", 0, 0.48, -5.16, 9.2, 0.96, 0.05, preset="glossy_plastic", color=[0.10, 0.42, 0.40], roughness=0.2)
box("WainscotRail", 0, 0.99, -5.12, 9.2, 0.06, 0.06, preset="chrome")
# ceiling chrome band + red trim ring around the room
box("CeilBandA", 0, H - 0.03, -4.9, 9.2, 0.06, 0.10, preset="chrome")
box("CeilBandB", 0, H - 0.03, 2.2, 9.2, 0.06, 0.10, preset="chrome")

# ---- big dusk window wall on the right + booths ----
for i, (z0, z1) in enumerate([(-4.4, -2.1), (-2.1, 0.2), (0.2, 2.6)]):
    box("WinLight%d" % i, 4.78, 1.72, (z0 + z1) / 2, 0.04, 1.70, z1 - z0, preset="matte", color=[0.55, 0.52, 0.46])
    box("WinLow%d" % i, 4.76, 1.20, (z0 + z1) / 2, 0.03, 0.62, z1 - z0 - 0.14, preset="neon", emission_color=[1.0, 0.52, 0.22], emission_strength=2.2)
    box("WinMid%d" % i, 4.75, 1.62, (z0 + z1) / 2, 0.03, 0.34, z1 - z0 - 0.14, preset="neon", emission_color=[0.90, 0.34, 0.42], emission_strength=2.0)
    box("WinTop%d" % i, 4.74, 2.02, (z0 + z1) / 2, 0.03, 0.58, z1 - z0 - 0.14, preset="neon", emission_color=[0.22, 0.20, 0.55], emission_strength=1.5)
    box("WinMullion%d" % i, 4.70, 1.72, z1, 0.08, 1.86, 0.09, preset="chrome")
box("WinSill", 4.66, 0.84, -0.9, 0.16, 0.08, 7.2, preset="chrome")
box("WinTopFrame", 4.66, 2.62, -0.9, 0.16, 0.10, 7.3, preset="chrome")
box("NeonOpen", 4.62, 2.22, -1.2, 0.05, 0.30, 0.62, preset="neon", emission_color=[0.15, 0.85, 1.0], emission_strength=11)
box("NeonOpenFrame", 4.64, 2.22, -1.2, 0.03, 0.42, 0.76, preset="glossy_plastic", color=[0.1, 0.1, 0.14])

def booth(name, bz):
    box(name + "_table", 3.30, 0.78, bz, 0.72, 0.06, 1.0, preset="glossy_plastic", color=[0.92, 0.91, 0.86], roughness=0.12, reflectivity=0.25)
    box(name + "_tableEdge", 3.30, 0.78, bz, 0.80, 0.025, 1.08, preset="chrome")
    cyl(name + "_ped", 3.30, 0.04, bz, 0.06, 0.72, 18, preset="chrome")
    cyl(name + "_foot", 3.30, 0.0, bz, 0.28, 0.045, 24, preset="dark_chrome")
    for s in (-1, 1):
        zz = bz + s * 0.86
        box("%s_seat%d" % (name, s), 3.32, 0.45, zz, 0.72, 0.14, 0.46, preset="glossy_plastic", color=[0.62, 0.07, 0.10], roughness=0.22)
        box("%s_base%d" % (name, s), 3.32, 0.19, zz, 0.66, 0.38, 0.36, preset="dark_chrome")
        box("%s_back%d" % (name, s), 3.32, 0.82, zz + s * 0.25, 0.72, 0.74, 0.13, rx=-s * 8, preset="glossy_plastic", color=[0.58, 0.06, 0.09], roughness=0.22)
        for k in range(3):
            box("%s_ch%d_%d" % (name, s, k), 3.32 + (k - 1) * 0.22, 0.82, zz + s * 0.18, 0.045, 0.62, 0.06, rx=-s * 8, preset="glossy_plastic", color=[0.72, 0.10, 0.13], roughness=0.15)
        box("%s_backTrim%d" % (name, s), 3.32, 1.19, zz + s * 0.30, 0.76, 0.045, 0.15, rx=-s * 8, preset="chrome")
booth("BoothA", -3.05)
booth("BoothB", 0.75)
# sugar + ketchup + napkin caddy on booth B table
for k, col in enumerate([[0.90, 0.15, 0.12], [0.95, 0.82, 0.25]]):
    cyl("Bottle%d" % k, 3.18 + k * 0.13, 0.81, 0.62, 0.03, 0.14, 14, preset="glossy_plastic", color=col)
box("NapkinCaddy", 3.42, 0.88, 0.5, 0.10, 0.16, 0.12, preset="chrome")

# ---- counter along the back (parallel to camera) ----
CXa, CXb = -3.95, 0.65
CW = (CXb - CXa) / 2.0
CCX = (CXa + CXb) / 2.0
box("CounterBody", CCX, 0.55, -2.55, CXb - CXa, 1.02, 0.78, preset="glossy_plastic", color=[0.80, 0.12, 0.12], roughness=0.2)
box("CounterTop", CCX, 1.12, -2.56, CXb - CXa + 0.24, 0.08, 0.98, preset="glossy_plastic", color=[0.93, 0.92, 0.88], roughness=0.1, reflectivity=0.3)
box("CounterEdgeChrome", CCX, 1.12, -2.065, CXb - CXa + 26.0 * 0 + 0.24, 0.05, 0.05, preset="chrome")
box("CounterKick", CCX, 0.07, -2.14, CXb - CXa + 0.1, 0.14, 0.06, preset="dark_chrome")
box("CounterNeon", CCX, 0.99, -2.14, CXb - CXa, 0.045, 0.03, preset="neon", emission_color=[1.0, 0.30, 0.62], emission_strength=7)
# classic alternating white tile panels + chrome strips on the counter front
panel_cols = 8
for k in range(panel_cols):
    px = CXa + (k + 0.5) * (CXb - CXa) / panel_cols
    box("CountPanel%d" % k, px, 0.54, -2.145, (CXb - CXa) / panel_cols - 0.08, 0.62, 0.035, preset="glossy_plastic", color=[0.92, 0.90, 0.84], roughness=0.18)
for k in range(panel_cols + 1):
    px = CXa + k * (CXb - CXa) / panel_cols
    box("CountStrip%d" % k, px, 0.54, -2.12, 0.05, 0.66, 0.04, preset="chrome")
# foot rail
cyl("FootRail", CXa, 0.21, -1.92, 0.03, CXb - CXa, 14, rz=90, preset="chrome")
for k in range(4):
    box("FootBr%d" % k, CXa + 0.25 + k * 1.25, 0.21, -2.0, 0.05, 0.05, 0.2, preset="chrome")

# ---- chrome stools ----
for k, sx in enumerate((-3.35, -2.45, -1.55, -0.65)):
    cyl("StoolBase%d" % k, sx, 0.0, -1.42, 0.21, 0.045, 28, preset="dark_chrome")
    cyl("StoolPole%d" % k, sx, 0.045, -1.42, 0.036, 0.70, 18, preset="chrome")
    cyl("StoolSeat%d" % k, sx, 0.745, -1.42, 0.205, 0.105, 32, preset="glossy_plastic", color=[0.74, 0.08, 0.12], roughness=0.18)
    tor("StoolRim%d" % k, sx, 0.80, -1.42, 0.202, 0.022, 32, 10, preset="chrome")
    tor("StoolRing%d" % k, sx, 0.27, -1.42, 0.165, 0.017, 28, 8, preset="chrome")

# ---- waiter droid behind the counter ----
bot = astro_bot("Waiter", -1.45, -3.28, h=1.55, y=0.0, body=(0.95, 0.95, 0.97), accent=(0.88, 0.13, 0.13), metal="chrome", eye=(1.0, 0.72, 0.2))
# paper soda-jerk hat + bow tie + badge on the dome
cyl("HatBand", -1.45, 1.55, -3.28, 0.30, 0.09, 32, preset="ceramic", color=[0.96, 0.96, 0.94])
cyl("HatPuff", -1.45, 1.63, -3.28, 0.34, 0.10, 32, r_top=0.24, preset="ceramic", color=[0.96, 0.96, 0.94])
for s in (-1, 1):
    box("BowTie%d" % (1 if s > 0 else 0), -1.45 + s * 0.13, 1.24, -2.80, 0.17, 0.11, 0.05, rz=s * 16, preset="glossy_plastic", color=[0.85, 0.10, 0.12])
box("BowKnot", -1.45, 1.24, -2.79, 0.07, 0.08, 0.06, preset="glossy_plastic", color=[0.85, 0.10, 0.12])
cyl("Badge", -1.45 - 0.31, 1.06, -2.86, 0.07, 0.02, 20, rx=90, preset="gold")

# ---- hero: strawberry milkshake in front of the waiter + counter props ----
MX, MZ, TY = -1.05, -2.42, 1.16
cyl("ShakeBase", MX, TY, MZ, 0.075, 0.015, 24, preset="chrome")
cyl("ShakeGlass", MX, TY + 0.015, MZ, 0.052, 0.27, 24, r_top=0.068, preset="clear_plastic", color=[0.85, 0.95, 1.0], opacity=0.35)
cyl("ShakeDrink", MX, TY + 0.02, MZ, 0.048, 0.21, 24, r_top=0.062, preset="glossy_plastic", color=[0.96, 0.52, 0.62], roughness=0.2)
sph("Whip1", MX, TY + 0.275, MZ, 0.066, 24, 12, preset="ceramic", color=[0.97, 0.95, 0.90])
sph("Whip2", MX + 0.01, TY + 0.335, MZ, 0.042, 20, 10, preset="ceramic", color=[0.98, 0.96, 0.92])
sph("Cherry", MX - 0.005, TY + 0.385, MZ + 0.01, 0.028, 20, 10, preset="glossy_plastic", color=[0.85, 0.06, 0.10], roughness=0.08)
cyl("CherryStem", MX - 0.005, TY + 0.41, MZ + 0.01, 0.005, 0.07, 8, rx=18, preset="gold")
cyl("StrawA", MX + 0.035, TY + 0.17, MZ + 0.01, 0.011, 0.30, 10, r_top=0.011, rx=-8, rz=-12, preset="glossy_plastic", color=[0.95, 0.95, 0.98])
cyl("StrawB", MX + 0.072, TY + 0.455, MZ + 0.03, 0.011, 0.11, 10, rx=-10, rz=-38, preset="glossy_plastic", color=[0.95, 0.20, 0.32])
# second shake (chocolate) + coffee cup + pie + condiments
sph("ChocoGlass", -0.25, 1.16 + 0.14, -2.55, 0.075, 20, 12, preset="clear_plastic", color=[0.9, 0.85, 0.8], opacity=0.35) if False else None
cyl("CupB", -0.35, TY, -2.5, 0.045, 0.075, 20, r_top=0.055, preset="ceramic", color=[0.96, 0.95, 0.92])
tor("CupBHandle", -0.30, TY + 0.045, -2.5, 0.032, 0.010, 16, 6, rot=[90, 0, 0], preset="ceramic", color=[0.96, 0.95, 0.92])
cyl("CupBSaucer", -0.35, TY, -2.5, 0.085, 0.012, 24, preset="ceramic", color=[0.96, 0.95, 0.92])
cyl("CoffeeTop", -0.35, TY + 0.068, -2.5, 0.05, 0.008, 20, preset="glossy_plastic", color=[0.16, 0.08, 0.04], roughness=0.1)
# cherry pie slice on a plate
cyl("PiePlate", 0.15, TY, -2.45, 0.13, 0.016, 28, preset="ceramic", color=[0.96, 0.95, 0.92])
box("PieSlice", 0.15, TY + 0.03, -2.45, 0.12, 0.04, 0.12, ry=28, preset="matte", color=[0.82, 0.58, 0.26], roughness=0.6)
box("PieFilling", 0.15, TY + 0.054, -2.45, 0.095, 0.018, 0.095, ry=28, preset="glossy_plastic", color=[0.75, 0.08, 0.12], roughness=0.3)
sph("PieCream", 0.15, TY + 0.075, -2.45, 0.03, 16, 8, preset="ceramic", color=[0.97, 0.95, 0.9])
# ketchup, mustard, napkin dispenser, sugar pourer
for k, (kx, col) in enumerate([(0.45, [0.85, 0.08, 0.10]), (0.56, [0.95, 0.78, 0.15])]):
    cyl("Sauce%d" % k, kx, TY, -2.72, 0.032, 0.15, 16, preset="glossy_plastic", color=col, roughness=0.2)
    cyl("SauceCap%d" % k, kx, TY + 0.15, -2.72, 0.02, 0.035, 12, preset="ceramic", color=[0.9, 0.9, 0.88])
box("NapkinDisp", -3.6, TY + 0.07, -2.42, 0.15, 0.14, 0.10, preset="chrome")
box("NapkinPaper", -3.6, TY + 0.09, -2.365, 0.10, 0.08, 0.012, preset="ceramic", color=[0.95, 0.94, 0.9])
fn = Geo()
for k in range(4):   # chrome napkin holder stack on counter
    fn.box(-2.5, 1.30 + k * 0.07, -2.50, 0.05, 0.07, 0.06)
fn.flush("FriesBox", preset="glossy_plastic", color=[0.9, 0.1, 0.1])
box("StrawDispenser", -2.95, TY + 0.10, -2.62, 0.12, 0.20, 0.10, preset="chrome")
cyl("StrawDispTop", -2.95, TY + 0.20, -2.62, 0.045, 0.03, 16, preset="glossy_plastic", color=[0.9, 0.2, 0.3])

# ---- back wall: kitchen pass-through + menu boards + shelves ----
box("PassFrame", -2.0, 1.95, -5.12, 3.1, 1.12, 0.10, preset="chrome")
box("PassGlow", -2.0, 1.95, -5.06, 2.8, 0.86, 0.05, preset="neon", emission_color=[1.0, 0.80, 0.50], emission_strength=2.6)
box("PassShelf", -2.0, 1.62, -5.0, 2.8, 0.06, 0.22, preset="brushed_steel")
for k, px in enumerate((-2.9, -2.45, -1.2, -0.75)):
    cyl("PassPlate%d" % k, px, 1.66, -5.0, 0.12, 0.035, 20, preset="ceramic", color=[0.95, 0.94, 0.9])
for k, px in enumerate((-2.7, -1.3)):
    prim("cone", "HeatLamp%d" % k, t=[px, 2.30, -5.0], r=[180, 0, 0], params={"radius": 0.14, "height": 0.16, "segments": 20, "cap": True})
    mat("HeatLamp%d" % k, preset="neon", emission_color=[1.0, 0.35, 0.12], emission_strength=5)
# menu boards
for i, mx in enumerate((-3.1, -1.6)):
    box("MenuBoard%d" % i, mx, 2.80, -5.15, 1.34, 0.52, 0.05, preset="black_gloss")
    for k in range(3):
        box("MenuLine%d_%d" % (i, k), mx - 0.24, 2.92 - k * 0.15, -5.11, 0.62, 0.045, 0.02, preset="neon", emission_color=[[1.0, 0.9, 0.6], [0.5, 0.9, 1.0], [1.0, 0.6, 0.75]][k], emission_strength=6)
        box("MenuPrice%d_%d" % (i, k), mx + 0.45, 2.92 - k * 0.15, -5.11, 0.16, 0.045, 0.02, preset="neon", emission_color=[1.0, 0.85, 0.3], emission_strength=6)
# chrome shelf with mugs + coffee machine right of pass-through
box("BackShelf", 0.35, 1.75, -5.05, 1.4, 0.05, 0.32, preset="brushed_steel")
for k in range(4):
    px = -0.2 + k * 0.32
    cyl("ShelfMug%d" % k, px, 1.78, -5.02, 0.05, 0.10, 16, preset="ceramic", color=[[0.95, 0.95, 0.92], [0.9, 0.25, 0.3], [0.3, 0.65, 0.9], [0.95, 0.82, 0.3]][k])
box("CoffeeMach", 0.95, 0.98, -4.9, 0.55, 0.42, 0.42, preset="chrome")
cyl("CoffeePot", 0.78, 1.19, -4.84, 0.09, 0.20, 20, preset="clear_plastic", color=[0.5, 0.3, 0.2], opacity=0.5)
cyl("CoffeePotLid", 0.78, 1.39, -4.84, 0.085, 0.03, 20, preset="dark_chrome")

# ---- glowing retro jukebox at back right ----
JX, JZ = 2.45, -4.45
box("JukeBody", JX, 0.66, JZ, 1.0, 1.32, 0.60, preset="glossy_plastic", color=[0.42, 0.09, 0.08], roughness=0.2)
box("JukePlinth", JX, 0.07, JZ, 1.08, 0.14, 0.68, preset="dark_chrome")
cyl("JukeArch", JX, 1.32, JZ - 0.30, 0.50, 0.60, 48, rx=90, preset="glossy_plastic", color=[0.42, 0.09, 0.08], roughness=0.2)
cyl("JukeArchRim", JX, 1.32, JZ - 0.30, 0.52, 0.12, 48, rx=90, preset="chrome") if False else None
ZFJ = JZ + 0.305
tor("JukeArcChrome", JX, 1.32, ZFJ, 0.455, 0.04, 48, 12, rot=[90, 0, 0], preset="chrome")
tor("JukeArcPink", JX, 1.32, ZFJ, 0.36, 0.028, 48, 10, rot=[90, 0, 0], preset="neon", emission_color=[1.0, 0.22, 0.62], emission_strength=12)
tor("JukeArcCyan", JX, 1.32, ZFJ, 0.265, 0.024, 44, 10, rot=[90, 0, 0], preset="neon", emission_color=[0.15, 0.85, 1.0], emission_strength=12)
cyl("JukeDial", JX, 1.32, ZFJ - 0.01, 0.19, 0.03, 36, rx=90, preset="neon", emission_color=[1.0, 0.72, 0.25], emission_strength=7)
cyl("JukeDisc", JX, 1.32, ZFJ + 0.01, 0.10, 0.02, 28, rx=90, preset="black_gloss")
cyl("JukeLabel", JX, 1.32, ZFJ + 0.02, 0.038, 0.015, 20, rx=90, preset="neon", emission_color=[1.0, 0.3, 0.15], emission_strength=8)
for k, col in enumerate([[1.0, 0.22, 0.62], [1.0, 0.72, 0.25], [0.2, 0.9, 1.0], [1.0, 0.72, 0.25], [1.0, 0.22, 0.62]]):
    box("JukeTube%d" % k, JX - 0.36 + k * 0.18, 0.66, ZFJ + 0.01, 0.075, 0.74, 0.035, preset="neon", emission_color=col, emission_strength=11)
    box("JukeSpacer%d" % k, JX - 0.45 + k * 0.18, 0.66, ZFJ + 0.015, 0.035, 0.78, 0.045, preset="chrome")
for s in (-1, 1):
    box("JukePilaster%d" % (1 if s > 0 else 0), JX + s * 0.47, 0.66, ZFJ + 0.01, 0.075, 1.0, 0.06, preset="chrome")
    sph("JukeFinial%d" % (1 if s > 0 else 0), JX + s * 0.50, 1.36, JZ, 0.07, 20, 10, preset="neon", emission_color=[1.0, 0.5, 0.2], emission_strength=10)
box("JukeSongStrip", JX, 0.22, ZFJ + 0.02, 0.86, 0.10, 0.04, preset="ceramic", color=[0.95, 0.92, 0.82])
for k in range(5):
    box("JukeSongTxt%d" % k, JX - 0.32 + k * 0.16, 0.22, ZFJ + 0.045, 0.11, 0.035, 0.01, preset="black_gloss")

# ---- pendant lamps over the counter ----
for k, lx in enumerate((-3.3, -1.85, -0.4)):
    cyl("PendCord%d" % k, lx, 2.42, -2.45, 0.012, H - 2.42, 8, preset="dark_chrome")
    cyl("PendShade%d" % k, lx, 2.20, -2.45, 0.19, 0.24, 28, r_top=0.055, preset="glossy_plastic", color=[0.80, 0.10, 0.10], roughness=0.15)
    cyl("PendGlow%d" % k, lx, 2.205, -2.45, 0.165, 0.03, 24, preset="neon", emission_color=[1.0, 0.85, 0.6], emission_strength=9)
    sph("PendBulb%d" % k, lx, 2.16, -2.45, 0.05, 16, 8, preset="neon", emission_color=[1.0, 0.88, 0.65], emission_strength=14)

# ---- lights / reflections ----
panel("SoftDineL", -4.2, 1.9, 2.9, 2.0, 1.8, rot=(0, 60, 90), color=(1.0, 0.45, 0.65), strength=4.8)
panel("SoftDineR", 3.6, 1.9, 5.2, 2.2, 1.8, rot=(0, -55, -90), color=(0.45, 0.85, 1.0), strength=4.8)
light("point", "PendSpill", translate=[-1.8, 2.1, -2.2], intensity=1.0, color=[1.0, 0.82, 0.6], shadow=False)
light("point", "JukeGlow", translate=[2.45, 1.2, -3.5], intensity=1.1, color=[1.0, 0.35, 0.7], shadow=False)
light("point", "WindowGlow", translate=[3.9, 1.7, -1.2], intensity=0.9, color=[1.0, 0.55, 0.4], shadow=False)
light("point", "PassGlow", translate=[-2.0, 1.9, -4.6], intensity=0.8, color=[1.0, 0.8, 0.5], shadow=False)
world(world_color=[0.30, 0.26, 0.24], background_color=[0.05, 0.04, 0.06])
cam([1.75, 1.52, 4.5], [-0.55, 1.16, -3.1], focal=23)
print(render("27_chrome_diner_dusk")["seconds"])
