"""Scene 3: Windows-98 'Bliss' dreamscape - a robot on a green hill, floating CRT monitors and clouds."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
random.seed(7)
new_scene()
mat("Andy2", material="Body", preset="chrome")
pose({"Right Shoulder": {"Up-Down": 40}, "Left Shoulder": {"Down-Up": -15},
      "Right Forearm": {"Bend": 100}, "Head": {"Twist": 25, "Bend": -6}, "Chest": {"Twist": -12},
      "Left Thigh": {"Bend": -12}, "Right Thigh": {"Bend": 8}})
prim("terrain", "Hill", t=[0, -0.95, -3], params={"width": 60, "depth": 60, "seg_x": 120, "seg_z": 120, "height": 0.9, "frequency": 0.9, "seed": 3}, preset="matte")
mat("Hill", color=[0.3, 0.75, 0.08], roughness=0.8)
# cloud puffs
for i in range(14):
    cx, cy, cz = random.uniform(-14, 14), random.uniform(5, 11), random.uniform(-25, -8)
    for j in range(5):
        n = "Cl%d_%d" % (i, j)
        prim("sphere", n, t=[cx + j * 0.9 - 2, cy + random.uniform(-0.3, 0.3), cz], params={"radius": random.uniform(0.9, 1.6), "segments": 24, "rings": 12}); mat(n, preset="matte", color=[1, 1, 1], emission_color=[1, 1, 1], emission_strength=0.6)
# floating CRT monitors
for i, (x, y, z, rot) in enumerate([(-2.0, 2.2, -2.0, 25), (1.8, 2.8, -3.0, -20), (3.3, 1.4, -1.2, -35), (-3.5, 3.6, -4.5, 30), (0.2, 4.3, -5.5, 5)]):
    b, s = "CRT%d" % i, "Scr%d" % i
    prim("box", b, t=[x, y, z], r=[0, rot, 4 * (i % 3 - 1)], params={"sx": 1.0, "sy": 0.85, "sz": 0.9}); mat(b, preset="plastic", color=[0.85, 0.82, 0.7])
    dx, dz = -0.46 * __import__("math").sin(__import__("math").radians(-rot)), 0.46 * __import__("math").cos(__import__("math").radians(-rot))
    prim("box", s, t=[x + dx * 1.0, y + 0.02, z + dz * 1.0], r=[0, rot, 4 * (i % 3 - 1)], params={"sx": 0.8, "sy": 0.65, "sz": 0.05})
    mat(s, preset="neon", emission_color=[[0.2, 0.9, 0.3], [0.2, 0.6, 1.0], [1.0, 0.8, 0.2], [0.9, 0.3, 1.0], [0.3, 1.0, 0.9]][i], emission_strength=6)
light("sun", "Sun", translate=[6, 10, 6], point_at=[0, 0, 0], intensity=2.2) if False else None
world(world_color=[0.35, 0.62, 1.0], background_color=[0.35, 0.62, 1.0])
call("scene_set", background_color=[0.3, 0.55, 0.95])
cam([2.2, 0.7, 5.2], [0, 1.3, 0], focal=30)
print(render("03_bliss_dreamscape_crt_clouds", w=1280, h=960, samples=96)["seconds"])
