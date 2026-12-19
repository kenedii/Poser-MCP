"""Scene 1: Chrome robot butler in a Y2K sky mansion."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat("Andy2", material="Body", preset="chrome")
pose({"Right Shoulder": {"Up-Down": 55, "Back-Front": 10}, "Left Shoulder": {"Down-Up": -55},
      "Right Forearm": {"Bend": 95}, "Left Forearm": {"Bend": 25},
      "Head": {"Twist": -20, "Bend": 4}, "Chest": {"Twist": 10},
      "Right Thigh": {"Side-Side": 3}, "Left Thigh": {"Side-Side": -3}})
prim("plane", "Floor", params={"width": 40, "depth": 40}); checker("Floor", scale=12)
for i, x in enumerate([-3.5, 3.5]):
    for j, z in enumerate([-1.5, -5.5]):
        n = "Col%d%d" % (i, j)
        prim("cylinder", n, t=[x, 2.5, z], params={"radius": 0.28, "height": 5, "segments": 40}); mat(n, preset="chrome")
prim("box", "Ceil", t=[0, 5.1, -4], params={"sx": 12, "sy": 0.2, "sz": 10}); mat("Ceil", preset="chrome")
prim("box", "Neon1", t=[0, 4.9, -4], params={"sx": 9, "sy": 0.05, "sz": 0.12}); mat("Neon1", preset="neon", emission_color=[0.1, 0.9, 1.0], emission_strength=25)
prim("box", "Neon2", t=[0, 0.03, -7], params={"sx": 12, "sy": 0.04, "sz": 0.1}); mat("Neon2", preset="neon", emission_color=[1.0, 0.1, 0.8], emission_strength=25)
for k, (x, y, z, r, p) in enumerate([(-2.4, 2.8, -3, 0.45, "chrome"), (2.6, 2.0, -3.5, 0.6, "gold"), (1.2, 3.6, -6, 0.3, "chrome")]):
    n = "Orb%d" % k
    prim("sphere", n, t=[x, y, z], params={"radius": r, "segments": 48, "rings": 24}); mat(n, preset=p)
# glowing chest core
cp = center_of("Chest")
prim("sphere", "Core", t=[cp[0], cp[1] + 0.02, cp[2] + 0.12], params={"radius": 0.035, "segments": 24, "rings": 12})
mat("Core", preset="neon", emission_color=[0.2, 1.0, 1.0], emission_strength=40)
# big soft panels for reflections + light
prim("plane", "SoftboxL", t=[-4.5, 2.5, 3], r=[0, 70, 90], params={"width": 3, "depth": 4}); mat("SoftboxL", preset="emissive", emission_color=[1.0, 0.85, 0.95], emission_strength=6)
prim("plane", "SoftboxR", t=[4.5, 2.5, 3], r=[0, -70, -90], params={"width": 3, "depth": 4}); mat("SoftboxR", preset="emissive", emission_color=[0.8, 0.9, 1.0], emission_strength=6)
world(world_color=[0.55, 0.78, 1.0], background_color=[0.55, 0.78, 1.0])
cam([1.7, 0.55, 3.8], [-0.2, 1.05, 0], focal=28)
print(render("01_chrome_butler_sky_mansion", w=1280, h=960, samples=96)["seconds"])
