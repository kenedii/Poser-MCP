"""Scene 7: MEGACITY - ~1M faces of towers, window lights, traffic trails and drones, with a giant chrome robot."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = rmod.Random(77)
new_scene()
mat("Andy2", material="Body", preset="chrome")
pose({"Right Shoulder": {"Up-Down": 35}, "Left Shoulder": {"Down-Up": -20}, "Right Forearm": {"Bend": 50},
      "Head": {"Twist": -15, "Bend": -8}, "Left Thigh": {"Bend": -10}, "Right Thigh": {"Bend": 6}})
call("actor_set", name="Body", figure="Andy2", scale=38.0, translate=[0, 0, 0])
call("figure_set", name="Andy2", drop_to_floor=True)
prim("plane", "Ground", params={"width": 4000, "depth": 4000}); mat("Ground", preset="black_gloss")

pal_win = [[1.0, 0.75, 0.35], [0.4, 0.9, 1.0], [1.0, 0.35, 0.75], [0.9, 0.95, 1.0]]
towers = Geo(); glass = Geo(); wins = [Geo() for _ in pal_win]
total = 0; chunk = 0
def flushall(tag):
    global total, chunk
    for nm, g, kw in [("Towers", towers, dict(preset="chrome")), ("Glass", glass, dict(preset="dark_chrome"))] + \
            [("Win%d" % k, wins[k], dict(preset="neon", emission_color=pal_win[k], emission_strength=5)) for k in range(4)]:
        n = g.flush("%s_%s%d" % (nm, tag, chunk), **kw)
        if n: total += n
    chunk += 1
# city grid - keep a clearing for the robot
step = 14.0
for gx in range(-40, 41):
    for gz in range(-70, 4):
        x, z = gx * step + R.uniform(-2, 2), gz * step + R.uniform(-2, 2)
        d = math.hypot(x, z)
        if (abs(x) < 36 and z > -420) or R.random() < 0.1: continue
        h = (14 + 120 * R.random() ** 2.4) * (0.55 + d / 300.0)
        w = R.uniform(6, 11); dp = R.uniform(6, 11); rot = R.uniform(-0.15, 0.15)
        tiers = R.choice([1, 2, 3, 3, 4]); y = 0; cw, cd, ch = w, dp, h
        for t in range(tiers):
            g = towers if R.random() < 0.55 else glass
            g.box(x, y + ch / 2, z, cw, ch, cd, rot)
            # window bands on +z and +x faces: many small lit quads
            wc = R.randrange(4); wg = wins[wc]
            floors = int(ch / 3.2)
            for fl in range(0, floors, 1):
                if R.random() < 0.45: continue
                yy = y + 1.2 + fl * 3.2
                nx = max(2, int(cw / 1.6))
                for k in range(nx):
                    if R.random() < 0.4: continue
                    ux = -cw / 2 + (k + 0.5) * cw / nx
                    c, s = math.cos(rot), math.sin(rot)
                    px = x + ux * c - (cd / 2 + 0.05) * s; pz = z + ux * s + (cd / 2 + 0.05) * c
                    ex, ez = 0.55 * c, 0.55 * s
                    wg.quad((px - ex, yy, pz - ez), (px + ex, yy, pz + ez), (px + ex, yy + 1.4, pz + ez), (px - ex, yy + 1.4, pz - ez))
            y += ch; cw *= R.uniform(0.6, 0.85); cd *= R.uniform(0.6, 0.85); ch *= R.uniform(0.35, 0.7)
            if R.random() < 0.5 and t == tiers - 1:  # antenna
                towers.box(x, y + 8, z, 0.4, 16, 0.4)
    if towers.count() + glass.count() + sum(w.count() for w in wins) > 140000:
        flushall("c")
flushall("c"); print("tower faces", total)
# traffic light-trails: thin emissive streaks at many altitudes
trails = [Geo() for _ in range(3)]; tc = [[1, 0.1, 0.1], [1, 0.85, 0.5], [0.5, 0.9, 1.0]]
for i in range(9000):
    k = R.randrange(3); y = R.choice([12, 28, 45, 70, 110, 160]) + R.uniform(-3, 3)
    if R.random() < 0.5:
        x = R.uniform(-560, 560); z = round(R.uniform(-950, 250) / step) * step + step / 2 + R.uniform(-2, 2)
        trails[k].box(x, y, z, R.uniform(4, 18), 0.35, 0.35)
    else:
        z = R.uniform(-950, 250); x = round(R.uniform(-560, 560) / step) * step + step / 2 + R.uniform(-2, 2)
        trails[k].box(x, y, z, 0.35, 0.35, R.uniform(4, 18))
for k in range(3): total += trails[k].flush("Trails%d" % k, preset="neon", emission_color=tc[k], emission_strength=12)
# drones: swarm of glowing spheres
dr = Geo()
for i in range(6000):
    x_ = R.gauss(0, 130)
    if abs(x_) < 45: x_ += 90 * (1 if x_ >= 0 else -1)
    dr.sphere(x_, R.uniform(10, 220), R.uniform(-700, 100), R.uniform(0.35, 0.9), 6, 4)
total += dr.flush("Drones", preset="neon", emission_color=[1, 1, 0.9], emission_strength=30)
# huge sun disc + moon behind skyline
prim("sphere", "Sun", t=[-120, 160, -1500], params={"radius": 260, "segments": 64, "rings": 32}); mat("Sun", preset="neon", emission_color=[1.0, 0.45, 0.35], emission_strength=7)
prim("sphere", "Moon", t=[420, 480, -1700], params={"radius": 70, "segments": 48, "rings": 24}); mat("Moon", preset="neon", emission_color=[0.7, 0.85, 1.0], emission_strength=4)
world(world_color=[0.3, 0.12, 0.38], background_color=[0.3, 0.12, 0.38])
call("camera_set", name="Main Camera", far=9000 * K)
prim("plane", "FrontL", t=[-70, 50, 120], r=[0, 150, 90], params={"width": 90, "depth": 90}); mat("FrontL", preset="emissive", emission_color=[1.0, 0.3, 0.8], emission_strength=7)
prim("plane", "FrontR", t=[70, 50, 120], r=[0, -150, -90], params={"width": 90, "depth": 90}); mat("FrontR", preset="emissive", emission_color=[0.3, 0.9, 1.0], emission_strength=7)
prim("plane", "PanelL", t=[-45, 60, 10], r=[0, 90, 90], params={"width": 60, "depth": 60}); mat("PanelL", preset="emissive", emission_color=[1.0, 0.3, 0.8], emission_strength=6)
prim("plane", "PanelR", t=[45, 60, 10], r=[0, -90, -90], params={"width": 60, "depth": 60}); mat("PanelR", preset="emissive", emission_color=[0.3, 0.9, 1.0], emission_strength=6)
cam([0, 7, 165], [0, 48, -20], focal=30)
print("TOTAL FACES", total)
print(render("07_megacity_giant_chrome_robot", w=1600, h=1200, samples=128, _timeout=3000) if False else render("07_megacity_giant_chrome_robot", w=1600, h=1200, samples=128)["seconds"])
