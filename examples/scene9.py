"""Scene 9: Orbital Y2K station - chrome robot floating in zero-G among 600k+ faces of asteroids, rings and a spiral galaxy."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = rmod.Random(9)
new_scene()
mat("Andy2", material="Body", preset="chrome")
call("figure_set", name="Andy2", ik={"LeftLeg": False, "RightLeg": False})
pose({"Right Shoulder": {"Up-Down": -50, "Back-Front": 30}, "Left Shoulder": {"Down-Up": 25, "Front-Back": -20}, "Right Forearm": {"Bend": 30},
      "Left Forearm": {"Bend": 60}, "Left Thigh": {"Bend": -45, "Side-Side": -12}, "Left Shin": {"Bend": 60}, "Right Thigh": {"Bend": 15, "Side-Side": 8},
      "Head": {"Bend": -8, "Twist": -30}, "Chest": {"Twist": 15, "Bend": 5}})
call("actor_set", name="Body", figure="Andy2", translate=[0, 0.5 * K, 0], rotate=[-12, -25, 8])
total = 0
# ---- spiral galaxy dust (quads) ----
cols = [[1.0, 0.35, 0.75], [0.35, 0.8, 1.0], [0.8, 0.6, 1.0], [1.0, 0.95, 0.85]]
gal = [Geo() for _ in cols]
tilt = math.radians(62)
for i in range(260000):
    arm = R.randrange(3); r = 40 + 900 * R.random() ** 0.8
    th = arm * 2 * math.pi / 3 + r / 140.0 + R.gauss(0, 0.28 * (1 + r / 500))
    x, y, z = r * math.cos(th), R.gauss(0, 8 + r * 0.02), r * math.sin(th)
    y2, z2 = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
    cx, cy, cz = x - 150, y2 + 140, z2 - 1100
    s = R.uniform(0.6, 2.2) * (1.4 if r < 120 else 1)
    k = (0 if arm == 0 else 1 if arm == 1 else 2) if R.random() < 0.8 else 3
    if r < 150 and R.random() < 0.6: k = 3
    gal[k].quad((cx - s, cy - s, cz), (cx + s, cy - s, cz), (cx + s, cy + s, cz), (cx - s, cy + s, cz))
for k in range(4): total += gal[k].flush("Galaxy%d" % k, preset="neon", emission_color=cols[k], emission_strength=3)
# ---- stars ----
st = Geo()
for i in range(40000):
    d = R.uniform(1500, 2500); a = R.uniform(0, 6.28); e = R.uniform(-0.3, 1.2)
    cx, cy, cz = d * math.cos(a) * math.cos(e), d * math.sin(e), -abs(d * math.sin(a) * math.cos(e)) - 300
    s = R.uniform(0.8, 3.2); st.quad((cx - s, cy - s, cz), (cx + s, cy - s, cz), (cx + s, cy + s, cz), (cx - s, cy + s, cz))
total += st.flush("Stars", preset="neon", emission_color=[1, 1, 1], emission_strength=12)
# ---- asteroid field: tumbling boxes and low-poly rocks, three materials ----
ast = [Geo(), Geo(), Geo()]
for i in range(30000):
    d = R.uniform(8, 160); a = R.gauss(0, 1.0) + math.pi * 0.5; ex = R.gauss(0, 14 + d * 0.15)
    z = R.uniform(-500, -20); x = R.gauss(0, 110 + abs(z) * 0.2); y = R.gauss(0, 30 + abs(z) * 0.1)
    if abs(x) < 28 + abs(z) * 0.08 and abs(y) < 18 + abs(z) * 0.05: continue
    s = R.uniform(0.3, 2.0) * (1 + 5 * (R.random() < 0.01 and z < -150))
    g = ast[R.randrange(3)]
    if R.random() < 0.5: g.box(x, y, z, s * R.uniform(.6, 1.4), s * R.uniform(.6, 1.4), s * R.uniform(.6, 1.4), R.uniform(0, 6.28))
    else: g.sphere(x, y, z, s * 0.7, 6, 4)
for g, kw in zip(ast, [dict(preset="chrome"), dict(preset="dark_chrome"), dict(preset="gold")]):
    total += g.flush("Rocks_%d" % id(g), **kw)
# ---- giant ring structures ----
for i, (t, rr, rot) in enumerate([([0, 1.0, -9], 5.5, [80, 10, 0]), ([-12, 6, -45], 16, [25, 55, 10]), ([30, -8, -110], 40, [80, -15, 25])]):
    n = "Ring%d" % i
    prim("torus", n, t=t, r=rot, params={"major": rr, "minor": rr * 0.07, "segments": 220, "sides": 48}); mat(n, preset="chrome")
    n2 = "RingGlow%d" % i
    prim("torus", n2, t=t, r=rot, params={"major": rr, "minor": rr * 0.012, "segments": 220, "sides": 10}); mat(n2, preset="neon", emission_color=[[1, .3, .8], [.3, .9, 1], [1, .85, .4]][i], emission_strength=25)
# ---- planet with atmosphere ----
prim("sphere", "Planet", t=[-90, -330, -260], params={"radius": 300, "segments": 128, "rings": 64}); mat("Planet", preset="pearl", color=[0.15, 0.45, 0.9])
prim("sphere", "Atmos", t=[-90, -330, -260], params={"radius": 306, "segments": 96, "rings": 48}); mat("Atmos", preset="glass", opacity=0.25, color=[0.4, 0.8, 1.0])
prim("sphere", "Sun", t=[260, 160, -700], params={"radius": 40, "segments": 48, "rings": 24}); mat("Sun", preset="neon", emission_color=[1, 0.9, 0.7], emission_strength=60)
# lighting panels + sun key
prim("plane", "FillL", t=[-14, 4, 16], r=[0, 150, 90], params={"width": 16, "depth": 16}); mat("FillL", preset="emissive", emission_color=[1, 0.4, 0.85], emission_strength=7)
prim("plane", "FillR", t=[14, 5, 16], r=[0, -150, -90], params={"width": 16, "depth": 16}); mat("FillR", preset="emissive", emission_color=[0.3, 0.9, 1], emission_strength=7)
prim("plane", "Top", t=[0, 18, 4], r=[180, 0, 0], params={"width": 20, "depth": 20}); mat("Top", preset="emissive", emission_color=[1, 1, 1], emission_strength=2.5)
world(world_color=[0.05, 0.03, 0.12], background_color=[0.0, 0.0, 0.02])
call("camera_set", name="Main Camera", far=9000 * K)
cam([2.2, 1.1, 5.2], [0, 1.0, 0], focal=30)
print("TOTAL FACES", total)
print(render("09_orbital_station_galaxy_robot", w=1600, h=1200, samples=160)["seconds"])
