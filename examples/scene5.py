"""Scene 5: Cyber disco - three robots on a glowing dance floor under a mirror ball."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat("Andy2", material="Body", preset="chrome")
call("figure_set", name="Andy2")
# clone two more robots by loading Andy again
for nm in ("Andy3", "Andy4"):
    r = call("library_load", path=ANDY); print(r.get("figure"))
figs = [f["name"] for f in call("scene_info")["figures"]]; print(figs)
specs = {figs[0]: ("chrome", 0.0, 0.0, 0, {"Right Shoulder": {"Up-Down": -75}, "Left Shoulder": {"Down-Up": 75}, "Head": {"Bend": -10}}),
         figs[1]: ("gold", -1.4, -0.8, 30, {"Right Shoulder": {"Up-Down": -70}, "Left Shoulder": {"Down-Up": 20}, "Left Forearm": {"Bend": 80}, "Chest": {"Twist": 20}, "Left Thigh": {"Bend": -30}, "Left Shin": {"Bend": 40}}),
         figs[2]: ("chrome", 1.5, -0.6, -25, {"Left Shoulder": {"Down-Up": 70}, "Right Shoulder": {"Up-Down": 30}, "Right Forearm": {"Bend": 90}, "Head": {"Twist": 25}, "Right Thigh": {"Bend": -25}, "Right Shin": {"Bend": 35}})}
for f, (p, x, z, ry, ps) in specs.items():
    mat(f, material="Body", preset=p)
    call("actor_set", name="Body", figure=f, translate=[x * K, 0, z * K], rotate=[0, ry, 0])
    pose(ps, figure=f)
# dance floor: grid of emissive tiles
cols = [[1, 0.1, 0.6], [0.1, 0.9, 1], [0.7, 0.3, 1], [1, 0.8, 0.1]]
prim("plane", "Floor", params={"width": 40, "depth": 40}); mat("Floor", preset="black_gloss")
for i in range(-4, 5):
    for j in range(-4, 2):
        if (i + j) % 2: continue
        n = "T%d_%d" % (i + 4, j + 4)
        prim("box", n, t=[i * 0.7, 0.01, j * 0.7], params={"sx": 0.64, "sy": 0.02, "sz": 0.64}); mat(n, preset="neon", emission_color=cols[(i * 3 + j) % 4], emission_strength=3)
prim("sphere", "DiscoBall", t=[0, 3.0, -1.5], params={"radius": 0.5, "segments": 24, "rings": 14}, smooth=False); mat("DiscoBall", preset="chrome")
prim("cylinder", "Wire", t=[0, 4.5, -1.5], params={"radius": 0.01, "height": 3, "segments": 6}); mat("Wire", preset="chrome")
for i, (x, y, z, c) in enumerate([(-3, 3.2, -2.5, [1, 0.1, 0.6]), (3, 3.2, -2.5, [0.1, 0.9, 1]), (0, 3.6, -4, [0.7, 0.3, 1])]):
    n = "Beam%d" % i
    prim("cone", n, t=[x, y - 1.5, z], r=[0, 0, 0], params={"radius": 0.7, "height": 3.0, "segments": 24, "cap": False}, flip_normals=False) if False else None
    n = "Lamp%d" % i
    prim("sphere", n, t=[x, y, z], params={"radius": 0.18, "segments": 16, "rings": 8}); mat(n, preset="neon", emission_color=c, emission_strength=40)
prim("plane", "PanelL", t=[-4.5, 1.5, 2.5], r=[0, 65, 90], params={"width": 3, "depth": 3}); mat("PanelL", preset="emissive", emission_color=[1, 0.2, 0.7], emission_strength=9)
prim("plane", "PanelR", t=[4.5, 1.5, 2.5], r=[0, -65, -90], params={"width": 3, "depth": 3}); mat("PanelR", preset="emissive", emission_color=[0.2, 0.8, 1], emission_strength=9)
prim("plane", "PanelB", t=[0, 3.5, -5], r=[90, 0, 0], params={"width": 8, "depth": 3}); mat("PanelB", preset="emissive", emission_color=[0.7, 0.4, 1], emission_strength=5)
light("spot", "Spot1", translate=[-2, 5, 2], point_at=[0, 1, 0], intensity=1.5, color=[1, 0.3, 0.8])
light("spot", "Spot2", translate=[2, 5, 2], point_at=[0, 1, 0], intensity=1.5, color=[0.3, 0.9, 1])
world(world_color=[0.08, 0.04, 0.18], background_color=[0.08, 0.04, 0.18])
cam([0.0, 0.8, 5.6], [0, 1.0, -0.5], focal=30)
print(render("05_cyber_disco_trio", w=1280, h=960, samples=96)["seconds"])
