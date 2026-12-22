"""Scene 28: EMPTY CINEMA - one chrome android sits alone among rows of red seats, lit by a giant robot movie on the screen."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene(figure=True)
mat(FIG, material="Body", preset="chrome")

H = 5.1
# ---- raked seating platforms (10 rows stepping down to the screen) ----
def row_z(k): return 5.55 - k * 1.06
def row_y(k): return 0.96 - k * 0.105
gd = Geo(); seats = Geo(); arms = Geo(); steps = Geo()
for k in range(10):
    zk, yk = row_z(k), row_y(k)
    gd.box(0, yk / 2.0, zk + 0.02, 10.7, yk, 1.10, mi=0)
    for s in (-1, 1):
        steps.box(s * 0.68, max(0.06, yk - 0.055), zk + 0.575, 0.10, 0.07, 0.05)
    for s in (-1, 1):
        for i in range(5):
            sx = s * (0.95 + i * 0.58)
            if k == 4 and s == 1 and i == 0:
                continue   # Andy's seat
            seats.box(sx, yk + 0.40, zk + 0.02, 0.50, 0.13, 0.50)
            seats.box(sx, yk + 0.79, zk + 0.27, 0.50, 0.68, 0.12)
            seats.box(sx, yk + 1.13, zk + 0.285, 0.52, 0.07, 0.15)      # head roll
            for sd in (-1, 1):
                arms.box(sx + sd * 0.275, yk + 0.60, zk + 0.02, 0.055, 0.06, 0.52)
                arms.box(sx + sd * 0.275, yk + 0.47, zk + 0.10, 0.055, 0.26, 0.06)
gd.flush("Platforms", material="PlatCarpet", preset="carpet", color=[0.09, 0.08, 0.14], roughness=0.9)
seats.flush("Seats", material="SeatRed", preset="glossy_plastic", color=[0.52, 0.045, 0.07], roughness=0.32)
arms.flush("Armrests", material="ArmDark", preset="glossy_plastic", color=[0.06, 0.05, 0.07], roughness=0.3)
steps.flush("StepLights", material="StepAmber", preset="neon", emission_color=[1.0, 0.58, 0.22], emission_strength=7)
box("FloorBase", 0, -0.06, 0, 10.8, 0.10, 19.0, preset="matte", color=[0.03, 0.03, 0.05])

# ---- the android, seated alone in row 5 ----
print(pose_preset("sit").get("errors"))
call("figure_set", name=FIG, drop_to_floor=True)
K4 = 4
SEAT_X, SEAT_Z, SEAT_TOP = 0.95, row_z(K4) + 0.02, row_y(K4) + 0.465
hip = center_of("Hip")
call("actor_set", name="Body", figure=FIG,
     translate=[(SEAT_X - hip[0]) * K, (SEAT_TOP - (hip[1] - 0.075)) * K, (SEAT_Z - 0.04 - hip[2]) * K])
call("actor_set", name="Body", figure=FIG, rotate=[0, 180, 0])
pose({"Right Shoulder": {"Up-Down": 52, "Back-Front": 24}, "Right Forearm": {"Bend": 64},
      "Left Shoulder": {"Down-Up": -52, "Front-Back": -24}, "Left Forearm": {"Bend": -64},
      "Head": {"Bend": 6, "Twist": 16}, "Chest": {"Bend": -4}})
# popcorn bucket on the empty seat beside him
PX_, PZ_ = 1.53, row_z(K4) + 0.06
cyl("PopBucket", PX_, row_y(K4) + 0.47, PZ_, 0.085, 0.20, 20, r_top=0.115, preset="glossy_plastic", color=[0.92, 0.92, 0.9], roughness=0.3)
for k in range(2):
    tor("PopStripe%d" % k, PX_, row_y(K4) + 0.53 + k * 0.075, PZ_, 0.095 + k * 0.008, 0.022, 24, 8, preset="glossy_plastic", color=[0.82, 0.08, 0.1])
for k in range(7):
    a = k * 0.9
    sph("PopCorn%d" % k, PX_ + 0.05 * math.cos(a), row_y(K4) + 0.665 + 0.025 * (k % 3), PZ_ + 0.05 * math.sin(a), 0.036, 12, 6, preset="matte", color=[1.0, 0.9, 0.58])

# ---- room shell: acoustic side walls, ceiling ----
box("WallR", 5.42, H / 2, 0, 0.2, H, 19.0, preset="matte", color=[0.13, 0.045, 0.075])
box("WallL", -5.42, H / 2, 0, 0.2, H, 19.0, preset="matte", color=[0.13, 0.045, 0.075])
pl = Geo()
for k in range(46):
    z = -8.8 + k * 0.40
    for s in (-1, 1):
        pl.box(s * (5.27 + 0.025 * (k % 2)), H / 2, z, 0.07, H, 0.26)
pl.flush("WallPleats", material="PleatMaroon", preset="carpet", color=[0.19, 0.055, 0.09], roughness=0.85)
box("Ceiling", 0, H + 0.06, 0, 11.0, 0.12, 19.0, preset="matte", color=[0.035, 0.03, 0.055])
box("BackWall", 0, H / 2, 9.15, 11.0, H, 0.2, preset="matte", color=[0.05, 0.04, 0.07])

# ---- stage + giant screen wall ----
box("ScreenWall", 0, H / 2, -9.1, 11.0, H, 0.3, preset="matte", color=[0.03, 0.03, 0.06])
box("Stage", 0, 0.20, -7.15, 9.9, 0.40, 3.3, preset="wood", color=[0.07, 0.05, 0.06], roughness=0.5)
box("StageEdge", 0, 0.41, -5.52, 9.9, 0.045, 0.08, preset="chrome")
# screen: gradient bands + sun + giant robot silhouette (a retro sci-fi matinee)
box("ScreenBase", 0, 2.50, -8.92, 8.6, 4.3, 0.05, preset="neon", emission_color=[0.44, 0.62, 0.95], emission_strength=2.5, roughness=0.4)
box("ScreenBandLo", 0, 0.82, -8.885, 8.5, 0.56, 0.02, preset="neon", emission_color=[0.16, 0.26, 0.72], emission_strength=2.2)
box("ScreenBandLo2", 0, 1.30, -8.88, 8.5, 0.30, 0.02, preset="neon", emission_color=[0.24, 0.38, 0.85], emission_strength=2.3)
box("ScreenBandHi", 0, 4.36, -8.885, 8.5, 0.52, 0.02, preset="neon", emission_color=[0.70, 0.82, 1.0], emission_strength=3.0)
cyl("ScreenSun", -0.35, 3.55, -8.86, 1.62, 0.03, 48, rx=90, preset="neon", emission_color=[0.93, 0.97, 1.0], emission_strength=5.0)
# robot silhouette (dark cut-out against the bright sun)
SIL = dict(preset="glossy_plastic", color=[0.025, 0.03, 0.08], roughness=0.5)
box("Sil_antenna", -0.35, 4.75, -8.82, 0.07, 0.85, 0.03, rz=0, **SIL)
sph("Sil_antip", -0.35, 5.16, -8.82, 0.09, 16, 8, preset="neon", emission_color=[0.55, 0.95, 1.0], emission_strength=10)
box("Sil_head", -0.35, 3.92, -8.81, 1.62, 1.18, 0.03, **SIL)
box("Sil_earL", -1.22, 3.92, -8.81, 0.22, 0.44, 0.03, **SIL)
box("Sil_earR", 0.52, 3.92, -8.81, 0.22, 0.44, 0.03, **SIL)
box("Sil_eyeL", -0.68, 4.06, -8.79, 0.30, 0.17, 0.02, preset="neon", emission_color=[0.70, 0.96, 1.0], emission_strength=10)
box("Sil_eyeR", -0.02, 4.06, -8.79, 0.30, 0.17, 0.02, preset="neon", emission_color=[0.70, 0.96, 1.0], emission_strength=10)
box("Sil_mouth", -0.35, 3.55, -8.785, 0.78, 0.14, 0.02, preset="neon", emission_color=[0.70, 0.96, 1.0], emission_strength=5)
for k in range(4):
    box("Sil_tooth%d" % k, -0.62 + k * 0.18, 3.55, -8.775, 0.05, 0.15, 0.02, preset="black_gloss")
box("Sil_neck", -0.35, 3.26, -8.81, 0.46, 0.22, 0.03, **SIL)
box("Sil_torso", -0.35, 2.36, -8.81, 2.15, 1.62, 0.03, **SIL)
box("Sil_hip", -0.35, 1.46, -8.81, 1.65, 0.30, 0.03, **SIL)
box("Sil_shL", -1.68, 2.55, -8.81, 0.52, 0.95, 0.03, rz=-16, **SIL)
box("Sil_shR", 0.98, 2.55, -8.81, 0.52, 0.95, 0.03, rz=16, **SIL)
box("Sil_armL", -2.05, 1.72, -8.81, 0.44, 1.05, 0.03, rz=-6, **SIL)
box("Sil_armR", 1.35, 1.72, -8.81, 0.44, 1.05, 0.03, rz=6, **SIL)
for k, (bx, by, bw, bh) in enumerate([(-2.28, 1.2, 0.15, 0.42), (-1.95, 1.14, 0.15, 0.42), (1.25, 1.2, 0.15, 0.42), (1.58, 1.14, 0.15, 0.42)]):
    box("Sil_claw%d" % k, bx, by, -8.81, bw, bh, 0.03, **SIL)
box("Sil_legL", -0.86, 0.92, -8.81, 0.50, 1.0, 0.03, rz=-3, **SIL)
box("Sil_legR", 0.16, 0.92, -8.81, 0.50, 1.0, 0.03, rz=3, **SIL)
box("Sil_chestLight", -0.35, 2.42, -8.79, 0.52, 0.20, 0.02, preset="neon", emission_color=[0.55, 0.95, 1.0], emission_strength=8)
for k in range(3):
    box("Sil_btn%d" % k, -0.75 + k * 0.40, 2.02, -8.79, 0.20, 0.20, 0.02, preset="neon",
        emission_color=[[1.0, 0.45, 0.55], [1.0, 0.85, 0.35], [0.55, 0.95, 1.0]][k], emission_strength=8)
# screen frame
for nm, x, y, w, h in (("ScrFrameT", 0, 4.72, 8.9, 0.22), ("ScrFrameB", 0, 0.28, 8.9, 0.22), ("ScrFrameL", -4.42, 2.5, 0.22, 4.6), ("ScrFrameR", 4.42, 2.5, 0.22, 4.6)):
    box(nm, x, y, -8.86, w, h, 0.10, preset="black_gloss")

# ---- wall sconces (amber) along both side walls ----
for s in (-1, 1):
    for k, z in enumerate((-6.2, -2.8, 0.6, 4.0, 7.0)):
        box("SconceBody%d_%d" % (s, k), s * 5.16, 2.55, z, 0.10, 0.42, 0.22, preset="dark_chrome")
        box("SconceGlow%d_%d" % (s, k), s * 5.11, 2.55, z, 0.05, 0.32, 0.16, preset="neon", emission_color=[1.0, 0.60, 0.28], emission_strength=5.5)

# ---- lights ----
light("point", "ScreenSpill", translate=[0, 2.6, -6.6], intensity=1.6, color=[0.55, 0.72, 1.0], shadow=False)
light("point", "SconceSpillL", translate=[-4.4, 2.6, 0.6], intensity=1.0, color=[1.0, 0.55, 0.3], shadow=False)
light("point", "SconceSpillR", translate=[4.4, 2.6, 0.6], intensity=1.0, color=[1.0, 0.55, 0.3], shadow=False)
panel("FillBack", -0.4, 3.2, 8.5, 4.2, 2.6, rot=(90, 0, 0), color=(0.50, 0.68, 1.0), strength=3.2)
panel("RimWarm", 4.6, 2.6, 6.2, 1.4, 1.2, rot=(0, -50, -90), color=(1.0, 0.62, 0.38), strength=3.2)
world(world_color=[0.05, 0.06, 0.14], background_color=[0.01, 0.01, 0.03])
cam([-2.75, 2.45, 8.35], [0.45, 1.55, -8.6], focal=21)
print(render("28_empty_cinema_android")["seconds"])
