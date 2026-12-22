"""Scene 14: TWIN-SUNSET DUNES - a chrome explorer android and a dome-headed utility droid watch two suns set over an alien desert."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(14)
new_scene()
mat(FIG, material="Body", preset="chrome")
call("figure_set", name=FIG, ik={"LeftLeg": False, "RightLeg": False})
print(pose_preset("stand").get("errors"))
pose({"Head": {"Twist": 24, "Bend": -5, "Side-Side": -4}, "Chest": {"Twist": 8}, "Right Shoulder": {"Up-Down": 66, "Back-Front": 14},
      "Right Forearm": {"Bend": 34}, "Left Shoulder": {"Down-Up": -70, "Front-Back": -6}, "Left Forearm": {"Bend": -18},
      "Left Thigh": {"Side-Side": -5}, "Right Thigh": {"Side-Side": 7}})
call("actor_set", name="Body", figure=FIG, translate=[-0.62 * K, 0, -0.15 * K], rotate=[0, -14, 0])
call("figure_set", name=FIG, drop_to_floor=True)
hip = center_of("Hip")
# cooling unit on the android's back + a small chest core
if True:
    bp = center_of("Chest")
    box("Backpack", -0.62, bp[1] + 0.14, -0.30, 0.26, 0.30, 0.12, preset="brushed_steel")
    for s in (-0.07, 0.07):
        cyl("PackTank%d" % (1 if s > 0 else 0), -0.62 + s, bp[1] + 0.12, -0.37, 0.045, 0.30, 14, preset="gold")

# ---- two suns: env sky holds the big orange sun, a second smaller sun is a real glowing sphere on the horizon ----
env_sky("dune_sunset", top=(0.04, 0.05, 0.24), horizon=(0.95, 0.42, 0.24), bottom=(0.40, 0.22, 0.12),
        sun={"azimuth": 274, "elevation": 7.5, "color": [1.0, 0.66, 0.32], "size": 4.2, "glow": 0.42},
        glow=(0.95, 0.26, 0.42), stars=90, star_brightness=0.9, strength=0.95)
prim("sphere", "SmallSun", t=[10.0, 13.5, -84], params={"radius": 2.6, "segments": 32, "rings": 16})
mat("SmallSun", preset="neon", emission_color=[1.0, 0.95, 0.72], emission_strength=26)

# ---- sand floor + rolling dunes ----
box("Sand", 0, -0.05, -10, 160, 0.10, 140, preset="matte", color=[0.78, 0.52, 0.30], roughness=0.85, bump=0.25)
dunes = [(0, -22, 12, 3.2, 6), (-14, -16, 9, 2.4, 5), (16, -19, 11, 2.8, 6), (-28, -34, 16, 5.0, 8), (26, -40, 20, 6.5, 9),
         (4, -38, 15, 4.2, 7), (-10, -60, 30, 9.0, 12), (20, -68, 32, 10.0, 12), (-36, -12, 8, 2.0, 5), (34, -14, 8, 2.2, 5)]
for i, (x, z, r, sy, sz) in enumerate(dunes):
    prim("sphere", "Dune%d" % i, t=[x, -r * sy * 0.18, z], s=[1.0, sy / r, sz / r], params={"radius": r, "segments": 36, "rings": 16})
    mat("Dune%d" % i, preset="matte", color=[0.80, 0.54 - 0.01 * i, 0.31 + 0.005 * i], roughness=0.9, bump=0.15)
# near sand ripples (thin waves of darker sand) and scattered rocks
rip = Geo()
for k in range(26):
    z = -1.5 - k * 0.35
    rip.box(-2.6 + R.uniform(-0.4, 0.4), 0.004, z, R.uniform(2.2, 4.4), 0.012, 0.10, rot=R.uniform(-0.08, 0.08))
rip.flush("Ripples", preset="matte", color=[0.68, 0.44, 0.25], roughness=0.9)
rocks = Geo()
for k in range(70):
    x = R.uniform(-9, 9); z = R.uniform(-26, 2.5)
    if abs(x + 0.3) < 1.3 and z > -2.5: continue
    s_ = R.uniform(0.06, 0.34) * (1.0 if z > -8 else 2.2)
    rocks.box(x, s_ * 0.25, z, s_ * R.uniform(0.8, 1.6), s_ * R.uniform(0.5, 0.9), s_ * R.uniform(0.8, 1.5), rot=R.uniform(0, 3))
rocks.flush("Rocks", preset="matte", color=[0.30, 0.20, 0.16], roughness=0.8)
# far ridge silhouette
for i, (x, z, r, sy) in enumerate([(-30, -85, 34, 0.30), (0, -92, 30, 0.22), (32, -88, 36, 0.28)]):
    prim("sphere", "Ridge%d" % i, t=[x, -r * sy * 0.25, z], s=[1.0, sy / r * 1.0, 0.35], params={"radius": r, "segments": 28, "rings": 12})
    mat("Ridge%d" % i, preset="matte", color=[0.30, 0.20, 0.30], roughness=0.9)

# ---- the droid companion + a half-buried pod/crawler in the sand ----
bot = astro_bot("DuneDroid", 0.62, 0.35, h=0.92, body=(0.88, 0.86, 0.80), accent=(0.13, 0.38, 0.78), metal="aluminum", eye=(0.25, 0.95, 1.0))
prim("sphere", "PodDome", t=[2.6, 0.16, -3.4], s=[1.0, 0.55, 1.0], params={"radius": 0.85, "segments": 32, "rings": 14})
mat("PodDome", preset="brushed_steel")
box("PodFin", 2.6, 0.72, -3.4, 0.10, 0.75, 0.6, preset="dark_chrome")
box("PodSlit", 2.2, 0.35, -2.75, 0.16, 0.07, 0.04, preset="neon", emission_color=[1.0, 0.5, 0.2], emission_strength=8)
# footprints / droid tracks in the sand
tr = Geo()
for k in range(10):
    z = 0.7 + k * 0.42
    tr.box(0.62 + 0.10 * math.sin(k * 0.7), 0.006, z, 0.42, 0.012, 0.10, rot=0.12 * math.sin(k))
tr.flush("DroidTracks", preset="matte", color=[0.62, 0.40, 0.23], roughness=0.9)

# ---- rim lights for chrome reflections (warm sunset behind, cool sky fill) ----
panel("FillFront", 0.3, 1.7, 4.8, 3.2, 2.0, rot=(90, 0, 0), color=(1.0, 0.72, 0.52), strength=3.2)
panel("FillCoolL", -3.6, 1.8, 1.8, 3.0, 3.0, rot=(0, 60, 90), color=(0.45, 0.6, 1.0), strength=3.2)
panel("FillWarmR", 3.8, 1.6, 2.0, 3.0, 3.0, rot=(0, -60, -90), color=(1.0, 0.75, 0.55), strength=3.6)
cam([0.35, 0.80, 4.25], [0.08, 1.30, -1.0], focal=26)
print(render("14_twin_sunset_droid")["seconds"])
