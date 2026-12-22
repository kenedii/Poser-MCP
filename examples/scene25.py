"""Scene 25: BOWLING ALLEY (1998) - the chrome android follows through on lane 2, pins wait at the far end under a retro neon masking unit."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = rmod.Random(25)
new_scene(figure=True)
mat(FIG, material="Body", preset="chrome")

H = 3.35
# ---- floor: wood approach + lanes + gutters ----
box("Approach", 0, -0.03, 2.8, 7.8, 0.06, 7.4, preset="wood", color=[0.58, 0.38, 0.19], roughness=0.18, reflectivity=0.22)
box("FloorRest", 0, -0.04, -13.0, 7.8, 0.06, 26.0, preset="matte", color=[0.07, 0.06, 0.09])
LANES = [-1.775, -0.675, 0.425, 1.525]
gl = Geo(); gg = Geo(); gd = Geo(); gt = Geo()
for i, cx in enumerate(LANES):
    gl.quad((cx - 0.525, 0.004, -0.45), (cx + 0.525, 0.004, -0.45), (cx + 0.525, 0.004, -19.9), (cx - 0.525, 0.004, -19.9), mi=i % 2)
    # lane arrows + approach dots
    for k in range(3):
        gd.box(cx + (k - 1) * 0.17, 0.008, -2.7 - abs(k - 1) * 0.28, 0.05, 0.006, 0.16)
    for k in range(5):
        gd.box(cx + (k - 2) * 0.19, 0.008, -1.05, 0.035, 0.006, 0.035)
for gx in (-2.375, -1.275, -0.175, 0.925, 2.025):
    gd.box(gx, 0.006, -10.2, 0.16, 0.012, 19.5) if False else None
    gg.box(gx, -0.035, -10.2, 0.17, 0.09, 19.5)
gl.flush_multi("Lanes", [("LaneA", {"preset": "wood", "color": [0.80, 0.55, 0.27], "roughness": 0.12, "reflectivity": 0.25}),
                        ("LaneB", {"preset": "wood", "color": [0.76, 0.51, 0.24], "roughness": 0.12, "reflectivity": 0.25})])
gg.flush("Gutters", preset="black_gloss", color=[0.03, 0.03, 0.04], roughness=0.08)
gd.flush("LaneMarks", preset="wood", color=[0.32, 0.18, 0.08], roughness=0.3)
box("FoulLine", 0.0, 0.008, -0.45, 6.5, 0.012, 0.045, preset="neon", emission_color=[0.95, 0.15, 0.12], emission_strength=1.5)

# ---- pins at the far end (one merged mesh) ----
pins = Geo()
for cx in LANES:
    for r in range(4):
        for i in range(r + 1):
            px = cx + (i - r / 2.0) * 0.30
            pz = -16.55 - r * 0.30
            pins.sphere(px, 0.082, pz, 0.074, 10, 6, mi=0)
            pins.sphere(px, 0.168, pz, 0.046, 10, 6, mi=1)
            pins.sphere(px, 0.218, pz, 0.044, 10, 6, mi=0)
pins.flush_multi("Pins", [("PinWhite", {"preset": "glossy_plastic", "color": [0.96, 0.95, 0.92], "roughness": 0.1, "reflectivity": 0.2}),
                          ("PinRed", {"preset": "glossy_plastic", "color": [0.9, 0.12, 0.12], "roughness": 0.15})])

# ---- masking unit above the pin decks: dark panel with big retro shapes per lane ----
box("Masking", 0.0, 2.15, -19.95, 7.8, 2.45, 0.22, preset="glossy_plastic", color=[0.06, 0.07, 0.20], roughness=0.3)
SHAPE_COL = [(1.0, 0.82, 0.2), (1.0, 0.32, 0.45), (0.2, 0.85, 0.95), (0.55, 0.45, 1.0)]
TRI_COL = [(1.0, 0.3, 0.2), (0.2, 0.55, 1.0), (1.0, 0.55, 0.15), (0.3, 0.9, 0.5)]
for i, cx in enumerate(LANES):
    cyl("MaskCircle%d" % i, cx, 2.35, -19.82, 0.44, 0.05, 36, rx=90, preset="neon", emission_color=list(SHAPE_COL[i]), emission_strength=3.6)
    cyl("MaskKey%d" % i, cx, 1.55, -19.80, 0.42, 0.05, 3, rx=90, rz=180, preset="neon", emission_color=list(TRI_COL[i]), emission_strength=3.4)
    box("MaskStripeA%d" % i, cx, 1.12, -19.81, 2.4, 0.07, 0.04, preset="neon", emission_color=[0.95, 0.95, 1.0], emission_strength=3.0)
    box("MaskStripeB%d" % i, cx, 1.0, -19.81, 2.4, 0.035, 0.04, preset="neon", emission_color=list(SHAPE_COL[(i + 1) % 4]), emission_strength=3.0)
# roof fascia above the masking unit
box("MaskFascia", 0.0, 3.26, -19.9, 7.8, 0.2, 0.5, preset="glossy_plastic", color=[0.72, 0.12, 0.14])
# pinsetter hoods visible just above pin decks / behind masking top
box("MaskTopTrim", 0.0, 3.03, -19.80, 7.6, 0.10, 0.06, preset="neon", emission_color=[0.25, 0.85, 1.0], emission_strength=5)

# ---- walls + ceiling ----
box("WallL", -3.95, H / 2, -7, 0.14, H, 28, preset="matte", color=[0.36, 0.20, 0.30])
box("WallR", 3.95, H / 2, -7, 0.14, H, 28, preset="matte", color=[0.36, 0.20, 0.30])
box("WallFront", 0, H / 2, 6.5, 8.0, H, 0.14, preset="matte", color=[0.30, 0.17, 0.25])
box("WallBack", 0, H / 2, -20.3, 8.0, H, 0.14, preset="matte", color=[0.05, 0.05, 0.10])
box("Ceiling", 0, H + 0.07, -7, 8.0, 0.14, 28, preset="matte", color=[0.10, 0.09, 0.13])
# wood wainscot + trim on the left wall
box("WainscotL", -3.86, 0.55, -7, 0.05, 1.1, 27.6, preset="wood", color=[0.32, 0.18, 0.10], roughness=0.4)
box("RailL", -3.83, 1.12, -7, 0.06, 0.06, 27.6, preset="wood", color=[0.42, 0.26, 0.14], roughness=0.3)
# ceiling fluorescent fixtures over the lanes
fx = Geo()
for z in (-16.0, -12.0, -8.0, -4.0, 0.0, 3.4):
    for x in (-2.4, -0.6, 1.2):
        fx.box(x, H - 0.04, z, 0.34, 0.06, 1.9)
fx.flush("CeilTubes", preset="neon", emission_color=[0.95, 0.93, 0.86], emission_strength=6.5)

# ---- neon "BOWL" sign + arrow on the left wall ----
box("SignBoard", -3.84, 2.35, -5.2, 0.06, 0.95, 3.6, preset="black_gloss")
for k, (z, w, col) in enumerate([(-6.55, 0.42, [1.0, 0.2, 0.6]), (-5.95, 0.36, [0.15, 0.85, 1.0]), (-5.3, 0.42, [1.0, 0.85, 0.25]), (-4.6, 0.44, [1.0, 0.2, 0.6])]):
    box("SignGlyph%d" % k, -3.78, 2.35, z, 0.05, 0.62, w, preset="neon", emission_color=col, emission_strength=11)
for k in range(3):   # chevrons pointing to the lanes (-x side wall sign, arrows show in perspective)
    box("SignChev%d" % k, -3.78, 1.55, -3.9 - k * 0.5, 0.05, 0.34, 0.16, rz=0, preset="neon", emission_color=[0.2, 0.9, 1.0], emission_strength=9)

# ---- ball return + rack of house balls ----
def ball_return(name, x, z):
    box(name + "_hood", x, 0.30, z, 0.62, 0.42, 1.55, preset="glossy_plastic", color=[0.10, 0.10, 0.15], roughness=0.2, reflectivity=0.2)
    prim("sphere", name + "_end", t=[x, 0.42, z - 0.72], s=[0.40, 0.36, 0.31], params={"radius": 0.80, "segments": 24, "rings": 12})
    mat(name + "_end", preset="glossy_plastic", color=[0.10, 0.10, 0.15], roughness=0.2, reflectivity=0.2)
    box(name + "_trim", x, 0.30, z + 0.785, 0.56, 0.36, 0.03, preset="dark_chrome")
    box(name + "_neon", x, 0.47, z + 0.80, 0.40, 0.035, 0.02, preset="neon", emission_color=[1.0, 0.3, 0.6], emission_strength=8)
    box(name + "_base", x, 0.04, z, 0.72, 0.08, 1.7, preset="dark_chrome")
ball_return("ReturnA", -1.25, 0.35)
for k, (dx, dz, col) in enumerate([(-0.15, -0.35, [1.0, 0.42, 0.1]), (0.14, -0.45, [0.15, 0.35, 0.85]), (-0.05, -0.05, [0.5, 0.2, 0.75]), (0.16, 0.15, [0.15, 0.75, 0.4]), (-0.12, 0.38, [0.12, 0.12, 0.14])]):
    sph("RetBall%d" % k, -1.25 + dx, 0.625 + (0.07 if k in (1, 3) else 0.0), 0.35 + dz, 0.105, 24, 12, preset="glossy_plastic", color=col, roughness=0.08, reflectivity=0.3)
ball_return("ReturnB", 0.78, 0.55)
# house ball rack on the left near the approach
box("BallRack", -3.35, 0.35, 1.6, 0.5, 0.64, 1.8, preset="dark_chrome")
box("BallRackTop", -3.35, 0.68, 1.6, 0.56, 0.05, 1.9, preset="glossy_plastic", color=[0.12, 0.12, 0.16])
for k, col in enumerate([[0.95, 0.4, 0.1], [0.15, 0.35, 0.8], [0.85, 0.15, 0.25], [0.2, 0.7, 0.45], [0.55, 0.25, 0.8], [1.0, 0.8, 0.2]]):
    sph("RackBall%d" % k, -3.35, 0.80 + (0.09 if k % 2 else 0.0), 0.85 + k * 0.30, 0.102, 24, 12, preset="glossy_plastic", color=col, roughness=0.1, reflectivity=0.3)

# ---- seating along the right wall + formica table ----
for b, bz in enumerate((-2.4, -6.2)):
    box("BenchSeat%d" % b, 3.15, 0.46, bz, 0.95, 0.13, 3.0, preset="glossy_plastic", color=[0.68, 0.08, 0.12], roughness=0.3)
    box("BenchBack%d" % b, 3.62, 0.80, bz, 0.16, 0.62, 3.0, preset="glossy_plastic", color=[0.60, 0.07, 0.11], roughness=0.3)
    for sz in (-1.25, 1.25):
        box("BenchLeg%d_%d" % (b, 1 if sz > 0 else 0), 3.15, 0.22, bz + sz, 0.08, 0.44, 0.30, preset="dark_chrome")
cyl("TableTop", 2.25, 0.74, -1.1, 0.46, 0.05, 28, preset="glossy_plastic", color=[0.92, 0.86, 0.68], roughness=0.15)
cyl("TablePost", 2.25, 0.02, -1.1, 0.045, 0.74, 16, preset="chrome")
cyl("TableFoot", 2.25, 0.0, -1.1, 0.26, 0.03, 24, preset="dark_chrome")
cyl("SodaCup", 2.15, 0.79, -1.15, 0.042, 0.15, 18, r_top=0.055, preset="glossy_plastic", color=[0.92, 0.15, 0.2])
cyl("SodaStraw", 2.2, 0.94, -1.15, 0.008, 0.13, 8, rz=10, preset="ceramic", color=[0.95, 0.95, 0.9])

# ---- hanging score console (CRT, blue screen) ----
box("ScoreArm", 1.65, H - 0.22, 0.6, 0.10, 0.34, 0.10, preset="dark_chrome")
box("ScoreCRT", 1.65, 2.62, 0.6, 1.05, 0.72, 0.5, rx=8, preset="glossy_plastic", color=[0.12, 0.12, 0.14], roughness=0.3)
box("ScoreBezel", 1.65, 2.62, 0.865, 0.94, 0.60, 0.03, rx=8, preset="black_gloss")
box("ScoreScreen", 1.65, 2.62, 0.885, 0.80, 0.46, 0.02, rx=8, preset="neon", emission_color=[0.12, 0.38, 0.85], emission_strength=4.0)
for k, (x, y, w, col) in enumerate([(1.42, 2.74, 0.22, [1.0, 0.9, 0.3]), (1.42, 2.62, 0.22, [1.0, 0.9, 0.3]), (1.42, 2.50, 0.18, [1.0, 0.5, 0.2]), (1.86, 2.70, 0.26, [0.35, 0.95, 1.0]), (1.86, 2.55, 0.26, [0.35, 0.95, 1.0])]):
    box("ScoreGlyph%d" % k, x, y, 0.90, w, 0.055, 0.012, rx=8, preset="neon", emission_color=col, emission_strength=8)

# ---- the chrome bowler (Andy) in follow-through, seen from behind-right ----
HX, HZ = -0.62, 0.62
POSEF = {
    "Right Shoulder": {"Up-Down": -18, "Back-Front": 78}, "Right Forearm": {"Bend": 12}, "Right Hand": {"RightGrasp": 0.6},
    "Left Shoulder": {"Down-Up": 28, "Front-Back": 38}, "Left Forearm": {"Bend": -30},
    "Chest": {"Bend": 20, "Twist": -14}, "Head": {"Bend": -16, "Twist": -6}, "Hip": {"xRotate": 6},
    "Left Thigh": {"Bend": 40}, "Left Shin": {"Bend": 46}, "Left Foot": {"Bend": 12},
    "Right Thigh": {"Bend": -30}, "Right Shin": {"Bend": 34}, "Right Foot": {"Bend": 34},
}
pose_free(POSEF)
call("actor_set", name="Body", figure=FIG, translate=[HX * K, 0, HZ * K])
call("actor_set", name="Body", figure=FIG, rotate=[0, 168, 0])
# the ball is away, rolling down lane 2
sph("BowlBall", -0.675, 0.112, -3.2, 0.108, 28, 14, preset="car_paint", color=[0.05, 0.05, 0.09], roughness=0.05, reflectivity=0.4)
for k, (dx, dz) in enumerate([(0.0, 0.045), (-0.045, -0.02), (0.045, -0.02)]):
    sph("BallHole%d" % k, -0.675 + dx * 0.9, 0.185, -3.2 + dz * 0.9 + 0.05, 0.022, 12, 6, preset="black_gloss")

# ---- softboxes / light ----
panel("SoftBowL", -2.8, 1.8, 1.2, 2.2, 1.8, rot=(0, 55, 90), color=(1.0, 0.75, 0.6), strength=4.5)
panel("SoftBowR", 3.1, 1.8, 2.5, 2.2, 1.8, rot=(0, -55, -90), color=(0.6, 0.85, 1.0), strength=4.5)
panel("SoftBowTop", -0.5, 3.0, 1.9, 2.8, 2.2, rot=(180, 0, 0), color=(1.0, 0.95, 0.9), strength=4.0)
light("point", "MaskGlow", translate=[0.0, 2.1, -17.5], intensity=1.4, color=[1.0, 0.6, 0.5], shadow=False)
light("point", "SignGlow", translate=[-3.0, 2.3, -5.2], intensity=1.0, color=[1.0, 0.3, 0.65], shadow=False)
world(world_color=[0.17, 0.13, 0.18], background_color=[0.03, 0.02, 0.05])
cam([1.55, 1.46, 3.85], [-0.62, 1.05, -8.0], focal=22)
print(render("25_bowling_alley_90s")["seconds"])
