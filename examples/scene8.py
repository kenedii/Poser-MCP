"""Scene 8: Giant Y2K ball pit - ~1M faces of glossy balls, chrome robot cheering from the middle."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = rmod.Random(2000)
new_scene()
mat("Andy2", material="Body", preset="chrome")
call("figure_set", name="Andy2", ik={"LeftLeg": False, "RightLeg": False})
pose({"Left Thigh": {"Bend": -80, "Side-Side": -10}, "Right Thigh": {"Bend": -70, "Side-Side": 10},
      "Left Shin": {"Bend": 70}, "Right Shin": {"Bend": 60},
      "Right Shoulder": {"Up-Down": -80, "Back-Front": 10}, "Left Shoulder": {"Down-Up": 80},
      "Right Forearm": {"Bend": 25}, "Left Forearm": {"Bend": 25}, "Head": {"Bend": -15, "Twist": 20}, "Chest": {"Bend": -5}})
call("figure_set", name="Andy2", drop_to_floor=True)
hip = center_of("Hip")
prim("plane", "Floor", params={"width": 60, "depth": 60}); mat("Floor", preset="glossy_plastic", color=[1, 1, 1])
W = 7.0   # half size of pit (m)
for n, (x, y, z, sx, sy, sz) in {"WallB": (0, 0.7, -W, 2 * W + 1, 1.4, 0.5), "WallL": (-W, 0.7, 0, 0.5, 1.4, 2 * W), "WallR": (W, 0.7, 0, 0.5, 1.4, 2 * W),
                                  "WallF": (0, 0.7, W, 2 * W + 1, 1.4, 0.5)}.items():
    prim("box", n, t=[x, y, z], params={"sx": sx, "sy": sy, "sz": sz}); mat(n, preset="glossy_plastic", color=[0.15, 0.4, 1.0])
# backdrop wall with big emissive stripes
prim("plane", "Back", t=[0, 4, -W - 3], r=[90, 0, 0], params={"width": 40, "depth": 8}); mat("Back", preset="matte", color=[1.0, 0.8, 0.9])
for i, c in enumerate([[1, 0.2, 0.7], [0.2, 0.9, 1], [1, 0.9, 0.2]]):
    prim("box", "Stripe%d" % i, t=[0, 1.6 + i * 1.1, -W - 2.9], params={"sx": 30, "sy": 0.5, "sz": 0.05}); mat("Stripe%d" % i, preset="neon", emission_color=c, emission_strength=5)
cols = [("Chrome", dict(preset="chrome")), ("Pink", dict(preset="glossy_plastic", color=[1, 0.2, 0.6])), ("Cyan", dict(preset="glossy_plastic", color=[0.1, 0.8, 1])),
        ("Yellow", dict(preset="glossy_plastic", color=[1, 0.85, 0.1])), ("Purple", dict(preset="pearl", color=[0.6, 0.3, 1])), ("Lime", dict(preset="glossy_plastic", color=[0.5, 1, 0.2])),
        ("Gold", dict(preset="gold")), ("Red", dict(preset="glossy_plastic", color=[1, 0.1, 0.1]))]
geos = [Geo() for _ in cols]; total = 0; chunk = 0
rad = 0.075
def heap(x, z): return 0.55 + 0.12 * math.sin(x * 1.3) * math.cos(z * 1.1) + 0.25 * math.exp(-((x * x + (z + 0.5) ** 2) / 6)) - 0.2 * math.exp(-((x - 2.2) ** 2 + (z - 1.8) ** 2) / 1.5)
step = rad * 1.75
nx = int(2 * (W - 0.4) / step)
for layer in range(4):
    for i in range(nx):
        for k in range(nx):
            x = -W + 0.4 + i * step + R.uniform(-.4, .4) * step; z = -W + 0.4 + k * step + R.uniform(-.4, .4) * step
            y = heap(x, z) - layer * rad * 1.25 + R.uniform(-0.04, 0.04)
            if layer == 0: y += R.uniform(0, 0.08)
            r = rad * R.uniform(0.85, 1.1)
            geos[R.randrange(len(cols))].sphere(x, y, z, r, 8, 5)
    if sum(g.count() for g in geos) > 0:
        for (nm, kw), g in zip(cols, geos):
            n = g.flush("Ball_%s_%d" % (nm, chunk), **kw)
            if n: total += n
        chunk += 1
print("ball faces", total)
# confetti streamers
cf = Geo()
for i in range(3000):
    cf.box(R.uniform(-6, 6), R.uniform(1.2, 6), R.uniform(-6, 4), 0.12, 0.01, 0.04, R.uniform(0, 6.28))
total += cf.flush("Confetti", preset="neon", emission_color=[1, 0.9, 0.5], emission_strength=3)
prim("plane", "SoftL", t=[-6, 4, 6], r=[0, 140, 90], params={"width": 8, "depth": 8}); mat("SoftL", preset="emissive", emission_color=[1, 0.8, 0.95], emission_strength=5)
prim("plane", "SoftR", t=[6, 4, 6], r=[0, -140, -90], params={"width": 8, "depth": 8}); mat("SoftR", preset="emissive", emission_color=[0.85, 0.95, 1], emission_strength=5)
world(world_color=[1.0, 0.75, 0.9], background_color=[1.0, 0.75, 0.9])
cam([1.2, 1.5, 6.0], [0, hip[1] + 0.35, 0], focal=32)
print("TOTAL", total)
print(render("08_y2k_ball_pit_robot", w=1600, h=1200, samples=128)["seconds"])
