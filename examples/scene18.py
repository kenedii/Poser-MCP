"""Scene 18: EMPTY AIRPORT GATE AT SUNSET - a chrome android waits alone on the departure seats as the sun sets behind a parked airliner."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat(FIG, material="Body", preset="chrome")
print(pose_preset("sit").get("errors"))
call("figure_set", name=FIG, drop_to_floor=True)
hip = center_of("Hip")
SEAT_X, SEAT_Z, SEAT_TOP = 0.58, -2.32, 0.49
call("actor_set", name="Body", figure=FIG,
     translate=[(SEAT_X - hip[0]) * K, (SEAT_TOP - (hip[1] - 0.075)) * K, (SEAT_Z - 0.04 - hip[2]) * K])
pose({"Head": {"Twist": -20, "Bend": -4}, "Chest": {"Twist": 7}, "Right Shoulder": {"Up-Down": 46, "Back-Front": 38}, "Right Forearm": {"Bend": 70},
      "Left Shoulder": {"Down-Up": -44, "Front-Back": -46}, "Left Forearm": {"Bend": -62}})
print("hip after seat", [round(c, 2) for c in center_of("Hip")], "head", [round(c, 2) for c in center_of("Head")])

# ---- sunset sky outside the window wall ----
env_sky("airport_sunset", top=(0.06, 0.10, 0.30), horizon=(1.0, 0.50, 0.24), bottom=(0.16, 0.13, 0.12),
        sun={"azimuth": 282, "elevation": 4.2, "color": [1.0, 0.72, 0.38], "size": 5.5, "glow": 0.75},
        glow=(1.0, 0.32, 0.40), stars=40, strength=1.25)

# ---- polished terminal floor + ceiling ----
box("Floor", 0, -0.05, -2, 40, 0.10, 40, preset="glossy_plastic", color=[0.60, 0.62, 0.65], roughness=0.07, reflectivity=0.35)
# floor guide stripe toward the gate
box("FloorStripe", 0, 0.004, 0.5, 0.16, 0.008, 12.0, preset="glossy_plastic", color=[0.1, 0.45, 0.55])
box("Ceiling", 0, 5.25, 0.5, 26, 0.2, 16, preset="matte", color=[0.84, 0.82, 0.78])
lights = Geo()
for z in (-4.2, -1.6, 1.0, 3.6):
    for x in (-7.0, -2.4, 2.4, 7.0):
        lights.box(x, 5.10, z, 3.4, 0.06, 0.34)
lights.flush("CeilStrips", preset="neon", emission_color=[1.0, 0.9, 0.74], emission_strength=6)
# side wall (left) with a closed kiosk shutter
box("WallLeft", -9.2, 2.6, 0.5, 0.2, 5.4, 16, preset="matte", color=[0.76, 0.74, 0.68])
box("WallRight", 9.2, 2.6, 0.5, 0.2, 5.4, 16, preset="matte", color=[0.76, 0.74, 0.68])
box("WallFront", 0, 2.6, 8.6, 18.6, 5.4, 0.2, preset="matte", color=[0.72, 0.70, 0.64])
box("KioskShutter", -9.05, 1.5, -2.0, 0.08, 2.6, 3.4, preset="brushed_steel", color=[0.55, 0.56, 0.58])
box("KioskSign", -9.0, 3.15, -2.0, 0.10, 0.55, 3.2, preset="black_gloss")
for k in range(3):
    box("KioskSignBar%d" % k, -8.93, 3.15, -3.0 + k * 0.95, 0.05, 0.32, 0.62, preset="neon", emission_color=[1.0, 0.5, 0.2], emission_strength=6)

# ---- window wall at z=-6: sill, mullions, header ----
box("Sill", 0, 0.16, -6.0, 19.0, 0.32, 0.5, preset="ceramic", color=[0.85, 0.84, 0.8])
box("Header", 0, 5.05, -6.0, 19.0, 0.45, 0.5, preset="matte", color=[0.80, 0.78, 0.72])
for k in range(-5, 6):
    x = k * 1.9
    box("Mullion%d" % (k + 5), x, 2.65, -6.0, 0.14, 4.75, 0.28, preset="chrome")
for y in (1.15, 3.45):
    box("Transom%.1f" % y, 0, y, -5.98, 19.0, 0.09, 0.12, preset="chrome")
# glass tint sheet (subtle, keeps sunset visible)
box("GlassTint", 0, 2.65, -6.05, 18.8, 4.7, 0.02, preset="clear_plastic", color=[0.75, 0.85, 1.0], opacity=0.90)

# ---- outside: apron, runway lights, parked airliner, control tower ----
box("Apron", 0, -0.22, -30, 90, 0.1, 60, preset="matte", color=[0.13, 0.13, 0.15], roughness=0.8)
box("TaxiLine", 2.0, -0.165, -16, 0.25, 0.02, 26, preset="glossy_plastic", color=[0.85, 0.72, 0.2])
rwy = Geo(); rwyC = Geo()
for k in range(16):
    rwyC.sphere(-12 + k * 2.2, 0.1, -22, 0.16, 8, 5)
for k in range(14):
    rwyC.sphere(-8 + k * 2.0, 0.1, -34, 0.14, 8, 5)
for k in range(7):
    rwy.box(-18 + k * 5.5, -0.16, -27, 2.4, 0.02, 0.22)
rwy.flush("RunwayMarks", preset="glossy_plastic", color=[0.85, 0.85, 0.85])
rwyC.flush("RunwayLights", preset="neon", emission_color=[0.35, 0.9, 1.0], emission_strength=14)
# airliner (nose toward +Z / the terminal)
AX, AZ = 3.6, -15.5
cyl("PlaneFuselage", AX, 1.9, AZ - 4.2, 0.95, 8.4, 32, rx=90, preset="pearl", color=[0.94, 0.94, 0.96])
sph("PlaneNose", AX, 1.9, AZ + 4.2, 0.94, 32, 16, preset="pearl", color=[0.94, 0.94, 0.96])
prim("sphere", "PlaneTailCone", t=[AX, 2.05, AZ - 4.4], s=[0.55, 0.9, 1.5], params={"radius": 0.95, "segments": 24, "rings": 12})
mat("PlaneTailCone", preset="pearl", color=[0.94, 0.94, 0.96])
box("PlaneStripe", AX - 0.94, 1.85, AZ - 0.2, 0.06, 0.24, 8.0, preset="glossy_plastic", color=[0.08, 0.35, 0.65])
box("PlaneWing", AX, 1.55, AZ - 0.8, 11.5, 0.16, 1.7, ry=0, rz=4, preset="aluminum")
box("PlaneWingFar", AX + 0.0, 1.6, AZ - 0.8, 1.7, 0.14, 3.2, preset="aluminum")
box("PlaneTailFin", AX, 4.0, AZ - 4.9, 0.16, 2.6, 1.9, preset="glossy_plastic", color=[0.08, 0.35, 0.65])
for i, ex in enumerate((AX - 3.0, AX + 3.0)):
    cyl("PlaneEngine%d" % i, ex, 1.15, AZ - 0.2, 0.42, 1.7, 24, rx=90, preset="aluminum")
    cyl("PlaneEngineIn%d" % i, ex, 1.15, AZ + 1.48, 0.33, 0.06, 24, rx=90, preset="black_gloss")
for k in range(14):
    box("PlaneWin%d" % k, AX + 0.955 * 0, 2.12, AZ - 3.4 + k * 0.52, 0.03, 0.12, 0.20, preset="neon", emission_color=[1.0, 0.82, 0.48], emission_strength=5)
# nose gear + landing lights
cyl("PlaneStrut", AX, 0.0, AZ + 3.2, 0.07, 0.75, 12, preset="brushed_steel")
sph("PlaneBeacon", AX, 4.0, AZ + 0.5, 0.09, 12, 6, preset="neon", emission_color=[1.0, 0.2, 0.2], emission_strength=18)
sph("PlaneHeadlight", AX, 1.6, AZ + 5.1, 0.13, 12, 6, preset="neon", emission_color=[1.0, 0.95, 0.8], emission_strength=22)
# control tower far left
cyl("TowerShaft", -14.5, -0.2, -34, 0.7, 11, 20, preset="matte", color=[0.55, 0.52, 0.5])
cyl("TowerCab", -14.5, 10.8, -34, 1.9, 1.6, 20, preset="matte", color=[0.35, 0.4, 0.46])
cyl("TowerCabGlass", -14.5, 11.2, -34, 1.95, 0.7, 20, preset="neon", emission_color=[0.45, 0.9, 1.0], emission_strength=6)
cyl("TowerRoof", -14.5, 12.4, -34, 1.4, 0.4, 20, preset="dark_chrome")
sph("TowerBeacon", -14.5, 13.05, -34, 0.16, 12, 6, preset="neon", emission_color=[1.0, 0.15, 0.15], emission_strength=18)
# distant terminal / hangar silhouettes
box("Hangar", 16, 2.2, -46, 26, 4.6, 8, preset="matte", color=[0.25, 0.26, 0.3])
for k in range(6):
    box("HangarWin%d" % k, 6 + k * 4, 2.6, -41.9, 1.8, 0.7, 0.1, preset="neon", emission_color=[0.95, 0.85, 0.6], emission_strength=3)

# ---- airport seating: rows of teal shells on chrome beams ----
shell = Geo(); frame = Geo()
def seat_row(x0, z, n, dx=0.62):
    for i in range(n):
        x = x0 + i * dx
        shell.box(x, 0.455, z + 0.02, 0.54, 0.075, 0.50)
        shell.box(x, 0.77, z - 0.245, 0.54, 0.58, 0.08)
    frame.box(x0 + (n - 1) * dx / 2, 0.13, z - 0.16, (n - 1) * dx + 0.56, 0.08, 0.10)
    for xe in (x0 - 0.15, x0 + (n - 1) * dx + 0.15):
        frame.box(xe, 0.07, z - 0.16, 0.10, 0.14, 0.50)
    for i in range(n + 1):
        xa = x0 - 0.31 + i * dx
        frame.box(xa, 0.64, z - 0.06, 0.06, 0.05, 0.46)
        frame.box(xa, 0.52, z - 0.12, 0.05, 0.22, 0.05)
seat_row(-0.62, SEAT_Z, 5)
seat_row(-3.1, -4.4, 5)
seat_row(-3.1, -0.1, 4)
seat_row(2.9, -0.1, 3)
shell.flush("SeatShells", preset="glossy_plastic", color=[0.07, 0.34, 0.42], roughness=0.18)
frame.flush("SeatFrames", preset="chrome")

# ---- the traveller's suitcase and backpack beside the seat ----
box("Suitcase", 1.42, 0.34, -2.05, 0.44, 0.64, 0.26, ry=-14, preset="glossy_plastic", color=[0.80, 0.32, 0.14])
box("SuitcaseTrim", 1.42, 0.34, -2.05, 0.46, 0.06, 0.28, ry=-14, preset="dark_chrome")
box("SuitcaseHandle", 1.42, 0.70, -2.05, 0.22, 0.05, 0.06, ry=-14, preset="chrome")
box("SuitcaseStickerA", 1.29, 0.44, -1.905, 0.10, 0.13, 0.01, ry=-14, preset="ceramic", color=[0.95, 0.9, 0.75])
box("SuitcaseStickerB", 1.50, 0.26, -1.84, 0.12, 0.08, 0.01, ry=-14, preset="glossy_plastic", color=[0.1, 0.5, 0.8])
box("Backpack", 0.02, 0.20, -2.12, 0.32, 0.40, 0.22, ry=10, preset="matte", color=[0.12, 0.13, 0.18])
box("BackpackPocket", 0.02, 0.16, -1.99, 0.24, 0.22, 0.06, ry=10, preset="matte", color=[0.16, 0.17, 0.23])

# ---- gate sign, departure board, flight pillar ----
box("GateBox", 0.2, 4.15, -4.4, 2.9, 0.62, 0.12, preset="black_gloss")
for k, w in enumerate((0.34, 0.26, 0.1, 0.26, 0.34)):
    box("GateChar%d" % k, -0.72 + [0, 0.5, 1.02, 1.16, 1.66][k], 4.15, -4.33, w, 0.34, 0.04, preset="neon", emission_color=[0.25, 0.95, 1.0], emission_strength=9)
for s in (-1.1, 1.1):
    cyl("GateHanger%d" % (1 if s > 0 else 0), 0.2 + s, 4.46, -4.4, 0.025, 0.75, 10, preset="brushed_steel")
# departure board on the left hanging from the ceiling
box("BoardFrame", -3.6, 3.7, -4.6, 3.2, 1.15, 0.14, preset="black_gloss")
box("BoardHeader", -3.6, 4.18, -4.52, 2.9, 0.14, 0.03, preset="neon", emission_color=[0.25, 0.95, 1.0], emission_strength=7)
bars = Geo()
for r in range(6):
    for c, (xo, w) in enumerate([(-1.28, 0.55), (-0.55, 0.72), (0.62, 0.95)]):
        if (r * 3 + c) % 5 == 4:
            continue
        bars.box(-3.6 + xo + w / 2, 3.98 - r * 0.145, -4.52, w, 0.055, 0.03)
bars.flush("BoardText", preset="neon", emission_color=[1.0, 0.72, 0.25], emission_strength=8)
for s in (-1.3, 1.3):
    cyl("BoardHanger%d" % (1 if s > 0 else 0), -3.6 + s, 4.6, -4.6, 0.025, 0.55, 10, preset="brushed_steel")
# flight info pillar / self check-in kiosk on the right
box("KioskBody", 3.7, 0.72, -3.9, 0.62, 1.44, 0.5, preset="ceramic", color=[0.85, 0.86, 0.88])
box("KioskScreen", 3.7, 1.12, -3.63, 0.46, 0.6, 0.03, preset="neon", emission_color=[0.25, 0.6, 1.0], emission_strength=4.5)
box("KioskBase", 3.7, 0.08, -3.9, 0.7, 0.16, 0.56, preset="dark_chrome")

# ---- columns ----
for i, (x, z) in enumerate([(-4.6, -2.2), (4.8, -2.2)]):
    cyl("Column%d" % i, x, 0.0, z, 0.44, 5.2, 40, preset="ceramic", color=[0.86, 0.84, 0.78])
    tor("ColumnBand%d" % i, x, 1.15, z, 0.46, 0.05, 40, 10, preset="chrome")
    tor("ColumnBandB%d" % i, x, 4.25, z, 0.46, 0.05, 40, 10, preset="chrome")
    cyl("ColumnBase%d" % i, x, 0.0, z, 0.56, 0.22, 40, preset="dark_chrome")

# ---- soft fill panels for chrome reflections (cool from interior, warm from window) ----
panel("RimWarm", 0.4, 2.0, -5.6, 5.5, 2.6, rot=(90, 0, 0), color=(1.0, 0.62, 0.35), strength=5.0)
panel("FillL", -5.6, 2.2, 0.6, 4.0, 4.0, rot=(0, 60, 90), color=(0.75, 0.85, 1.0), strength=4.0)
panel("FillR", 5.8, 2.2, 0.8, 4.0, 4.0, rot=(0, -60, -90), color=(1.0, 0.9, 0.82), strength=4.0)
panel("FillFront", 0.4, 2.6, 5.2, 5.0, 3.0, rot=(90, 0, 0), color=(0.85, 0.9, 1.0), strength=2.0)
world(world_color=[0.16, 0.14, 0.16], background_color=[0.16, 0.12, 0.14])
call("camera_set", name="Main Camera", far=9000 * K)
cam([1.95, 1.32, 3.55], [0.1, 1.42, -3.6], focal=23)
print(render("18_airport_terminal_sunset")["seconds"])
