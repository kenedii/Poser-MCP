"""Scene 2: Vaporwave neon server-room, robot with arms raised."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat("Andy2", material="Body", preset="chrome")
pose({"Right Shoulder": {"Up-Down": -60}, "Left Shoulder": {"Down-Up": 60},   # arms raised
      "Right Forearm": {"Bend": 20}, "Left Forearm": {"Bend": 20},
      "Head": {"Bend": -12}, "Right Thigh": {"Side-Side": 8}, "Left Thigh": {"Side-Side": -8}})
prim("plane", "Floor", params={"width": 40, "depth": 40}); mat("Floor", preset="black_gloss")
# server racks along both sides
import random; random.seed(4)
cols = [[1.0, 0.1, 0.7], [0.1, 0.9, 1.0], [0.6, 0.2, 1.0]]
for side, x in (("L", -2.6), ("R", 2.6)):
    for i in range(6):
        z = 1.5 - i * 1.3
        n = "Rack%s%d" % (side, i)
        prim("box", n, t=[x, 1.1, z], params={"sx": 0.9, "sy": 2.2, "sz": 1.0}); mat(n, preset="black_gloss")
        for j in range(4):   # glowing light bars on the front face
            c = cols[(i + j) % 3]; nn = "LED%s%d_%d" % (side, i, j)
            fx = x + (0.46 if side == "L" else -0.46)
            prim("box", nn, t=[fx, 0.4 + j * 0.45, z], params={"sx": 0.02, "sy": 0.05, "sz": 0.7}); mat(nn, preset="neon", emission_color=c, emission_strength=18)
prim("box", "Sun", t=[0, 2.2, -9], params={"sx": 0.1, "sy": 0.1, "sz": 0.1}); 
prim("sphere", "SunDisc", t=[0, 2.6, -10], params={"radius": 2.4, "segments": 64, "rings": 32}); mat("SunDisc", preset="neon", emission_color=[1.0, 0.35, 0.55], emission_strength=7)
for k, y in enumerate([1.2, 1.6, 2.0]):   # retro sun stripes
    prim("box", "Stripe%d" % k, t=[0, y, -7.9], params={"sx": 6, "sy": 0.06 + 0.04 * k, "sz": 0.05}); mat("Stripe%d" % k, preset="black_gloss")
prim("plane", "SoftboxTop", t=[0, 4.5, 0], r=[180, 0, 0], params={"width": 5, "depth": 5}); mat("SoftboxTop", preset="emissive", emission_color=[1.0, 0.6, 1.0], emission_strength=3)
world(world_color=[0.12, 0.03, 0.2], background_color=[0.12, 0.03, 0.2])
cam([0.0, 0.6, 5.0], [0, 1.1, -2], focal=26)
print(render("02_neon_server_room_robot", w=1280, h=960, samples=96)["seconds"])
