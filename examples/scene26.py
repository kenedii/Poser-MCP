"""Scene 26: LIMINAL SUBWAY PLATFORM AT NIGHT - a lone orb bot waits with its suitcase as an empty train pulls in."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
new_scene(figure=False)

env_sky("subway_night", top=(0.008, 0.012, 0.045), horizon=(0.13, 0.10, 0.24), bottom=(0.03, 0.03, 0.05),
        stars=240, strength=0.55)
H = 3.4
# ---- platform floor: cream tiles + tactile yellow edge strip ----
box("Grout", -0.9, -0.06, -7, 5.4, 0.10, 36, preset="matte", color=[0.28, 0.27, 0.24])
tile_floor("PlatformTiles", -3.4, -25, 1.6, 11, 0.8, [
    ("TileA", dict(preset="glossy_plastic", color=[0.82, 0.80, 0.71], roughness=0.22, reflectivity=0.14)),
    ("TileB", dict(preset="glossy_plastic", color=[0.78, 0.76, 0.67], roughness=0.22, reflectivity=0.14))], y=0.002, gap=0.022)
box("TactileStrip", 1.30, 0.006, -7, 0.34, 0.012, 35.5, preset="matte", color=[0.92, 0.74, 0.10], roughness=0.65)
box("EdgeStrip", 1.50, 0.008, -7, 0.16, 0.014, 35.5, preset="ceramic", color=[0.85, 0.85, 0.82])
box("PlatformFace", 1.66, -0.6, -7, 0.12, 1.2, 36, preset="matte", color=[0.16, 0.16, 0.17], roughness=0.8)

# ---- track bed, sleepers, rails ----
box("TrackBed", 3.9, -1.26, -7, 4.8, 0.12, 38, preset="matte", color=[0.06, 0.06, 0.07], roughness=0.9)
sl = Geo()
for k in range(48):
    sl.box(3.85, -1.16, -25 + k * 0.78, 2.9, 0.13, 0.26)
sl.flush("Sleepers", preset="wood", color=[0.14, 0.10, 0.07], roughness=0.7)
for r, rx in enumerate((3.05, 4.65)):
    box("Rail%d" % r, rx, -1.03, -7, 0.10, 0.15, 36, preset="brushed_steel", roughness=0.25)
    box("RailHead%d" % r, rx, -0.955, -7, 0.13, 0.03, 36, preset="chrome")
box("ThirdRail", 5.45, -0.75, -7, 0.14, 0.10, 36, preset="dark_chrome")
box("ThirdRailCover", 5.45, -0.64, -7, 0.26, 0.03, 36, preset="glossy_plastic", color=[0.85, 0.72, 0.1])

# ---- opposite platform (dim distance) ----
box("OppPlatform", 7.6, -0.06, -7, 1.9, 0.12, 38, preset="glossy_plastic", color=[0.55, 0.53, 0.48], roughness=0.3)
box("OppWall", 8.62, H / 2, -7, 0.16, H, 38, preset="glossy_plastic", color=[0.55, 0.52, 0.45], roughness=0.25)
box("OppBand", 8.53, 1.35, -7, 0.04, 0.26, 38, preset="glossy_plastic", color=[0.10, 0.34, 0.30])
ob = Geo()
for z in (-20, -14, -8, -2, 4):
    ob.box(8.5, 2.2, z, 0.04, 0.42, 2.0)
ob.flush("OppSigns", preset="glossy_plastic", color=[0.10, 0.18, 0.42])

# ---- the arriving train (track centre x=3.85) ----
TXc = 3.85
box("TrainBody", TXc, 0.52, -18.0, 2.5, 2.9, 21.0, preset="glossy_plastic", color=[0.80, 0.82, 0.85], roughness=0.18, reflectivity=0.3)
box("TrainRoof", TXc, 2.04, -18.0, 2.1, 0.16, 20.6, preset="glossy_plastic", color=[0.68, 0.70, 0.73], roughness=0.3)
box("TrainStripeOrange", TXc - 1.255, 0.72, -18.0, 0.02, 0.26, 21.0, preset="glossy_plastic", color=[1.0, 0.45, 0.10], roughness=0.25)
box("TrainStripeBlue", TXc - 1.26, 0.46, -18.0, 0.02, 0.14, 21.0, preset="glossy_plastic", color=[0.10, 0.30, 0.75], roughness=0.25)
box("TrainSkirt", TXc, -0.75, -18.0, 2.3, 0.4, 20.8, preset="dark_chrome")
# front face (z = -7.5 + small offsets)
ZF = -7.45
box("TrainFrontPanel", TXc, 1.30, ZF, 2.1, 0.92, 0.06, rx=-6, preset="glossy_plastic", color=[0.04, 0.06, 0.10], roughness=0.03, reflectivity=0.7)
box("TrainDest", TXc, 1.86, ZF + 0.03, 1.05, 0.24, 0.04, preset="neon", emission_color=[1.0, 0.62, 0.15], emission_strength=8)
for k in range(4):
    box("TrainDestGlyph%d" % k, TXc - 0.36 + k * 0.24, 1.86, ZF + 0.055, 0.15, 0.09, 0.015, preset="black_gloss")
for s in (-1, 1):
    cyl("Headlight%d" % (1 if s > 0 else 0), TXc + s * 0.76, 0.42, ZF + 0.04, 0.17, 0.06, 28, rx=90, preset="neon", emission_color=[1.0, 0.95, 0.82], emission_strength=30)
    tor("HeadRim%d" % (1 if s > 0 else 0), TXc + s * 0.76, 0.42, ZF + 0.075, 0.18, 0.035, 28, 10, rot=[90, 0, 0], preset="chrome")
    box("TailMarker%d" % (1 if s > 0 else 0), TXc + s * 1.12, 0.25, ZF + 0.04, 0.14, 0.10, 0.04, preset="neon", emission_color=[1.0, 0.12, 0.1], emission_strength=12)
box("TrainBumper", TXc, -0.62, ZF + 0.02, 2.4, 0.22, 0.14, preset="dark_chrome")
box("TrainCoupler", TXc, -0.82, ZF + 0.10, 0.34, 0.24, 0.24, preset="black_gloss")
# side windows + doors along the platform side (x = TXc - 1.27)
SX = TXc - 1.27
wins = Geo(); doors = Geo(); doorwin = Geo()
for k in range(11):
    z = -9.4 - k * 1.65
    if k in (1, 6):
        doors.box(SX - 0.005, 0.34, z, 0.03, 2.14, 1.26)
        for s in (-0.34, 0.34):
            doorwin.box(SX - 0.02, 1.38, z + s * 0.5, 0.02, 0.72, 0.42)
            doorwin.box(SX - 0.02, 0.62, z + s * 0.5, 0.02, 0.30, 0.42)
    else:
        wins.box(SX - 0.02, 1.42, z, 0.025, 0.74, 1.02)
wins.flush("TrainWindows", preset="neon", emission_color=[1.0, 0.88, 0.62], emission_strength=3.6)
doorwin.flush("TrainDoorWin", preset="neon", emission_color=[1.0, 0.9, 0.68], emission_strength=2.6)
doors.flush("TrainDoors", preset="glossy_plastic", color=[0.56, 0.58, 0.62], roughness=0.22, reflectivity=0.25)
# carriage gaps (dark bands) + roof units
gap = Geo()
for z in (-10.8, -17.4, -24.0):
    gap.box(TXc, 0.55, z, 2.53, 2.9, 0.14)
gap.flush("TrainGaps", preset="black_gloss")
for z in (-12.5, -20.5):
    box("RoofUnit%.0f" % abs(z), TXc, 2.22, z, 1.3, 0.24, 2.6, preset="glossy_plastic", color=[0.5, 0.52, 0.55], roughness=0.4)

# ---- platform ceiling, lights, fascia ----
box("Ceiling", -0.9, H + 0.08, -7, 5.3, 0.16, 36, preset="matte", color=[0.62, 0.61, 0.56], roughness=0.8)
box("Fascia", 1.82, H - 0.30, -7, 0.18, 0.62, 36, preset="glossy_plastic", color=[0.40, 0.42, 0.40], roughness=0.4)
box("FasciaStripe", 1.74, H - 0.30, -7, 0.03, 0.10, 36, preset="glossy_plastic", color=[0.10, 0.38, 0.30])
fix = Geo()
for iz, z in enumerate((-23.0, -18.6, -14.2, -9.8, -5.4, -1.0, 3.4, 7.8)):
    for ix, x in enumerate((-2.55, -0.75, 1.0)):
        fix.box(x, H - 0.02, z, 0.34, 0.05, 1.25)
fix.flush("CeilLights", preset="neon", emission_color=[0.88, 1.0, 0.94], emission_strength=6.5)

# ---- left wall: glossy cream tiles, green mosaic band, signs, posters, clock ----
box("WallL", -3.48, H / 2, -7, 0.14, H, 36, preset="glossy_plastic", color=[0.80, 0.78, 0.70], roughness=0.22, reflectivity=0.12)
box("WallBase", -3.40, 0.16, -7, 0.04, 0.32, 36, preset="glossy_plastic", color=[0.10, 0.26, 0.24], roughness=0.25)
box("WallBand", -3.405, 1.55, -7, 0.04, 0.30, 36, preset="glossy_plastic", color=[0.08, 0.36, 0.31], roughness=0.2)
box("WallBandGold", -3.40, 1.75, -7, 0.03, 0.045, 36, preset="gold")
box("WallBandGold2", -3.40, 1.35, -7, 0.03, 0.045, 36, preset="gold")
# station name boards (white on blue) along the wall
for i, z in enumerate((-4.2, -13.2, 2.0)):
    box("NameBoard%d" % i, -3.385, 2.32, z, 0.06, 0.52, 2.6, preset="glossy_plastic", color=[0.08, 0.16, 0.42], roughness=0.3)
    for k in range(5):
        box("NameGlyph%d_%d" % (i, k), -3.345, 2.32, z - 0.95 + k * 0.47, 0.03, 0.28, 0.34, preset="ceramic", color=[0.94, 0.94, 0.90])
# posters
for i, (z, col, col2) in enumerate([(-0.8, [0.92, 0.48, 0.16], [0.10, 0.42, 0.55]), (-8.6, [0.15, 0.32, 0.62], [0.95, 0.45, 0.65]), (-17.2, [0.85, 0.25, 0.35], [0.95, 0.82, 0.35])]):
    box("PosterFrame%d" % i, -3.39, 1.85, z, 0.05, 1.28, 0.94, preset="dark_chrome")
    box("PosterImg%d" % i, -3.355, 1.85, z, 0.03, 1.14, 0.80, preset="matte", color=col)
    box("PosterShape%d" % i, -3.335, 2.02, z - 0.08, 0.02, 0.42, 0.42, ry=0, preset="matte", color=col2)
    box("PosterText%d" % i, -3.335, 1.50, z, 0.02, 0.10, 0.56, preset="ceramic", color=[0.94, 0.93, 0.88])
# clock
cyl("ClockRim", -3.36, 2.72, -2.6, 0.30, 0.06, 32, rx=90, preset="dark_chrome")
cyl("ClockFace", -3.32, 2.72, -2.6, 0.26, 0.03, 32, rx=90, preset="ceramic", color=[0.96, 0.95, 0.9])
box("ClockHandA", -3.28, 2.78, -2.6, 0.012, 0.14, 0.028, preset="black_gloss")
box("ClockHandB", -3.28, 2.72, -2.5, 0.012, 0.028, 0.18, preset="black_gloss")

# ---- benches (wood slats) + bin + vending machine + pillars ----
for b, bz in enumerate((-7.4, 0.6)):
    for k in range(4):
        box("BenchSeat%d_%d" % (b, k), -3.02, 0.44, bz + (k - 1.5) * 0.14, 0.62, 0.045, 0.11, preset="wood", color=[0.42, 0.25, 0.12], roughness=0.35)
    for k in range(3):
        box("BenchBack%d_%d" % (b, k), -3.32 + 0.0, 0.72 + k * 0.15, bz, 0.05, 0.11, 2.3, preset="wood", color=[0.42, 0.25, 0.12], roughness=0.35)
    for s in (-0.9, 0.9):
        box("BenchLeg%d_%d" % (b, 1 if s > 0 else 0), -3.02, 0.22, bz + s, 0.58, 0.44, 0.07, preset="dark_chrome")
cyl("Bin", -2.95, 0.0, -4.4, 0.24, 0.78, 24, preset="glossy_plastic", color=[0.10, 0.30, 0.26], roughness=0.3)
prim("dome", "BinLid", t=[-2.95, 0.78, -4.4], params={"radius": 0.26, "height": 0.16, "segments": 24, "rings": 8}, material="BinLidM")
mat("BinLidM", preset="brushed_steel")
# vending machine
VX, VZ = -2.92, 4.2
box("Vend", VX, 0.98, VZ, 0.95, 1.92, 0.76, preset="glossy_plastic", color=[0.86, 0.86, 0.88], roughness=0.25)
box("VendSideA", VX - 0.485, 0.98, VZ, 0.02, 0.9, 0.70, preset="glossy_plastic", color=[0.92, 0.25, 0.22])
box("VendSideB", VX - 0.485, 0.45, VZ, 0.02, 0.5, 0.70, preset="glossy_plastic", color=[0.15, 0.45, 0.85])
box("VendTop", VX, 1.99, VZ, 1.0, 0.16, 0.80, preset="neon", emission_color=[0.55, 0.9, 1.0], emission_strength=6)
box("VendWin", VX, 1.30, VZ + 0.385, 0.76, 1.02, 0.03, preset="neon", emission_color=[0.85, 0.95, 1.0], emission_strength=3.2)
for r in range(3):
    for c in range(5):
        box("VendItem%d_%d" % (r, c), VX - 0.28 + c * 0.14, 0.94 + r * 0.31, VZ + 0.405, 0.10, 0.21, 0.02, preset="glossy_plastic",
            color=[[0.95, 0.2, 0.25], [0.2, 0.6, 0.95], [1.0, 0.82, 0.2], [0.35, 0.85, 0.45], [0.85, 0.4, 0.9]][(r * 2 + c) % 5])
box("VendKeypad", VX + 0.32, 0.72, VZ + 0.39, 0.20, 0.30, 0.03, preset="dark_chrome")
box("VendSlot", VX, 0.26, VZ + 0.39, 0.5, 0.14, 0.04, preset="black_gloss")
# tiled steel pillars along the platform
for k, z in enumerate((-21.0, -15.0, -9.0, -3.0, 3.0, 9.0)):
    cyl("Pillar%d" % k, -0.55, 0.0, z, 0.15, H, 20, preset="glossy_plastic", color=[0.20, 0.42, 0.38], roughness=0.25)
    cyl("PillarBase%d" % k, -0.55, 0.0, z, 0.22, 0.22, 20, preset="dark_chrome")
    box("PillarBand%d" % k, -0.55, 1.55, z, 0.33, 0.30, 0.33, preset="ceramic", color=[0.92, 0.9, 0.84])
    box("PillarCap%d" % k, -0.55, H - 0.10, z, 0.42, 0.20, 0.42, preset="dark_chrome")

# ---- the waiting passenger: orb bot + suitcase ----
bot = orb_bot("WaitingBot", 0.62, 1.34, 1.15, r=0.31, body_preset="chrome", eye=(0.25, 1.0, 1.0), accent=(1.0, 0.30, 0.72))
# suitcase (retro brown, two belts, chrome handle, stickers)
SXc, SZc = -0.02, 1.42
box("Suitcase", SXc, 0.21, SZc, 0.56, 0.38, 0.21, ry=14, preset="matte", color=[0.36, 0.20, 0.10], roughness=0.55)
for s in (-0.16, 0.16):
    box("SuitBelt%d" % (1 if s > 0 else 0), SXc + s * math.cos(math.radians(14)), 0.21, SZc - s * math.sin(math.radians(14)), 0.05, 0.385, 0.215, ry=14, preset="matte", color=[0.22, 0.12, 0.06], roughness=0.5)
box("SuitHandleBar", SXc, 0.46, SZc, 0.20, 0.035, 0.04, ry=14, preset="chrome")
for s in (-0.075, 0.075):
    box("SuitHandlePost%d" % (1 if s > 0 else 0), SXc + s * math.cos(math.radians(14)), 0.425, SZc - s * math.sin(math.radians(14)), 0.028, 0.075, 0.03, ry=14, preset="chrome")
box("SuitStickerA", SXc - 0.14, 0.27, SZc + 0.11, 0.13, 0.09, 0.012, ry=14, rx=-6, preset="ceramic", color=[0.95, 0.82, 0.25])
box("SuitStickerB", SXc + 0.13, 0.15, SZc + 0.10, 0.10, 0.08, 0.012, ry=14, preset="ceramic", color=[0.35, 0.65, 0.9])
box("SuitCorner%d" % 0, SXc - 0.255 * math.cos(math.radians(14)), 0.035, SZc + 0.255 * math.sin(math.radians(14)), 0.07, 0.06, 0.23, ry=14, preset="dark_chrome")
# empty soda can on the bench + a dropped newspaper (little signs of life)
cyl("Can", -2.98, 0.465, -7.0, 0.033, 0.12, 16, preset="brushed_steel")
cyl("CanRed", -2.98, 0.49, -7.0, 0.0335, 0.07, 16, preset="glossy_plastic", color=[0.9, 0.15, 0.15])
box("Newspaper", 0.35, 0.012, 2.6, 0.42, 0.012, 0.30, ry=-24, preset="ceramic", color=[0.85, 0.84, 0.78])
box("NewsHeadline", 0.35, 0.020, 2.58, 0.32, 0.004, 0.05, ry=-24, preset="black_gloss")

# ---- lights / reflections ----
panel("SoftBotL", -1.3, 1.8, 10.3, 2.0, 1.8, rot=(0, 55, 90), color=(0.75, 0.95, 0.85), strength=4.5)
panel("SoftBotR", 1.4, 1.8, 10.3, 2.0, 1.8, rot=(0, -50, -90), color=(1.0, 0.8, 0.55), strength=4.5)
light("point", "HeadGlowA", translate=[3.1, 0.45, -6.4], intensity=2.2, color=[1.0, 0.9, 0.72], shadow=False)
light("point", "HeadGlowB", translate=[4.6, 0.45, -6.4], intensity=2.2, color=[1.0, 0.9, 0.72], shadow=False)
light("point", "TrainWinGlow", translate=[2.2, 1.5, -11.0], intensity=1.3, color=[1.0, 0.82, 0.55], shadow=False)
light("point", "VendGlow", translate=[-2.4, 1.4, 4.6], intensity=0.8, color=[0.6, 0.9, 1.0], shadow=False)
call("camera_set", name="Main Camera", far=9000 * K)
cam([0.30, 1.58, 8.6], [0.35, 1.18, -9.0], focal=24)
print(render("26_liminal_subway_platform")["seconds"])
