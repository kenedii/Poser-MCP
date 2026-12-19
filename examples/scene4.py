"""Scene 4: Y2K 'blobject' plaza - chrome rings, orbs and a dancing robot on a pastel pink stage."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat("Andy2", material="Body", preset="chrome")
pose({"Right Shoulder": {"Up-Down": -70, "Back-Front": 20}, "Left Shoulder": {"Down-Up": 20},
      "Right Forearm": {"Bend": 40}, "Left Forearm": {"Bend": 70}, "Chest": {"Twist": 25, "Side-Side": 10},
      "Head": {"Twist": -25, "Side-Side": 8}, "Hip": {"yRotate": -20},
      "Left Thigh": {"Bend": -35}, "Left Shin": {"Bend": 45}, "Right Thigh": {"Side-Side": 6}})
prim("plane", "Floor", params={"width": 40, "depth": 40}); mat("Floor", preset="glossy_plastic", color=[1.0, 0.55, 0.8])
prim("cylinder", "Stage", t=[0, 0.05, 0], params={"radius": 2.0, "height": 0.1, "segments": 64}); mat("Stage", preset="mirror")
for i, (x, y, z, R, rx, rz, p) in enumerate([(-2.6, 1.6, -1.0, 0.9, 80, 20, "chrome"), (2.8, 2.3, -2.0, 1.1, 20, -30, "chrome"), (0.4, 3.4, -4.0, 1.6, 70, 0, "gold")]):
    n = "Ring%d" % i
    prim("torus", n, t=[x, y, z], r=[rx, 0, rz], params={"major": R, "minor": R * 0.28, "segments": 64, "sides": 24}); mat(n, preset=p)
for i, (x, y, z, r, c) in enumerate([(-1.6, 0.35, 1.4, 0.35, [1.0, 0.4, 0.8]), (1.9, 0.5, 1.2, 0.5, [0.4, 0.9, 1.0]), (-3.5, 0.6, -3.0, 0.6, [0.8, 0.6, 1.0]), (3.8, 0.45, -4.0, 0.45, [1.0, 0.9, 0.4]), (0.0, 0.25, -2.6, 0.25, [1, 1, 1])]):
    n = "Blob%d" % i
    prim("sphere", n, t=[x, y, z], params={"radius": r, "segments": 48, "rings": 24}); mat(n, preset="pearl" if i % 2 else "chrome", color=c)
for i in range(7):   # floating little stars (octahedron-ish cones)
    a = i * 0.9
    n = "Star%d" % i
    prim("cone", n, t=[math.cos(a) * 3.5, 3.0 + (i % 3) * 0.6, -3 - math.sin(a) * 1.5], r=[i * 40, i * 25, 0], params={"radius": 0.12, "height": 0.4, "segments": 4}); mat(n, preset="neon", emission_color=[1, 1, 0.6], emission_strength=10)
prim("plane", "SoftboxL", t=[-5, 3, 3], r=[0, 65, 90], params={"width": 4, "depth": 4}); mat("SoftboxL", preset="emissive", emission_color=[1.0, 0.9, 1.0], emission_strength=7)
prim("plane", "SoftboxR", t=[5, 3, 2], r=[0, -65, -90], params={"width": 4, "depth": 4}); mat("SoftboxR", preset="emissive", emission_color=[0.9, 1.0, 1.0], emission_strength=7)
world(world_color=[1.0, 0.82, 0.92], background_color=[1.0, 0.82, 0.92])
cam([0.9, 0.9, 5.4], [0, 1.3, -0.5], focal=30)
print(render("04_blobject_plaza_dance", w=1280, h=960, samples=96)["seconds"])
