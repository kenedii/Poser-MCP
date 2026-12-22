"""Scene 15: CHROME CITY - a 60-storey white walking mech strides across a mirror-plaza in a Y2K chrome megacity at dusk."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(15)
new_scene(figure=False)

env_sky("chrome_dusk", top=(0.02, 0.04, 0.16), horizon=(1.0, 0.52, 0.34), bottom=(0.10, 0.08, 0.12),
        sun={"azimuth": 296, "elevation": 6.5, "color": [1.0, 0.78, 0.45], "size": 3.0, "glow": 0.25},
        glow=(0.8, 0.3, 0.48), stars=90, strength=0.42)

# ---- mirror plaza + neon landing ring ----
box("Plaza", 0, -0.06, -30, 420, 0.12, 420, preset="black_gloss", color=[0.025, 0.03, 0.045], roughness=0.02, reflectivity=0.75)
ring = Geo()
for k in range(96):
    a0 = 2 * math.pi * k / 96; a1 = 2 * math.pi * (k + 1.02) / 96
    r0, r1 = 4.6, 4.9
    ring.quad((math.cos(a0) * r0, 0.012, -1.6 + math.sin(a0) * r0), (math.cos(a0) * r1, 0.012, -1.6 + math.sin(a0) * r1),
              (math.cos(a1) * r1, 0.012, -1.6 + math.sin(a1) * r1), (math.cos(a1) * r0, 0.012, -1.6 + math.sin(a1) * r0))
ring.flush("LandingRing", preset="neon", emission_color=[0.25, 0.9, 1.0], emission_strength=6)
lane = Geo()
for s in (-1, 1):
    lane.box(s * 3.4, 0.008, -26, 0.10, 0.01, 52)
    lane.box(s * 11.0, 0.008, -30, 0.08, 0.01, 60)
lane.flush("PlazaLines", preset="neon", emission_color=[1.0, 0.35, 0.75], emission_strength=4)

# ---- the giant mech ----
mech = mech_bot("Titan", -0.35, -1.6, h=6.2, body=(0.88, 0.89, 0.92), accent=(1.0, 0.42, 0.08), metal="brushed_steel",
                eye=(1.0, 0.52, 0.10), body_preset="car_paint")
# hazard stripes on the plaza edge near the mech
for k in range(10):
    box("Hazard%d" % k, -4.6 + k * 0.95, 0.008, 2.6, 0.48, 0.012, 0.28, ry=38, preset="neon", emission_color=[1.0, 0.75, 0.1], emission_strength=1.5)

# ---- skyline: chrome, pearl and dark-glass towers with lit windows ----
T = Geo(); G = Geo(); P = Geo()
W = [Geo() for _ in range(4)]
pal = [[1.0, 0.74, 0.38], [0.35, 0.9, 1.0], [0.94, 0.96, 1.0], [1.0, 0.40, 0.74]]
total = 0
def flush(tag):
    global total
    for nm, g, kw in (("Tower", T, dict(preset="chrome")), ("Glass", G, dict(preset="glossy_plastic", color=[0.05, 0.08, 0.14], roughness=0.04, reflectivity=0.7)),
                      ("Pearl", P, dict(preset="pearl", color=[0.92, 0.92, 0.95]))):
        n = g.flush("%s_%s" % (nm, tag), **kw)
        if n: total += n
    for k in range(4):
        n = W[k].flush("Win_%s%d" % (tag, k), preset="neon", emission_color=pal[k], emission_strength=4.5)
        if n: total += n

def tower(x, z, w, d, h, style):
    y = 0.0; cw, cd, ch = w, d, h
    tiers = R.choice([1, 2, 2, 3])
    for t in range(tiers):
        g = T if style == 0 else (G if style == 1 else P)
        g.box(x, y + ch / 2, z, cw, ch, cd, 0.0)
        # crown ring on top tier
        if t == tiers - 1:
            P.box(x, y + ch + 0.5, z, cw * 0.7, 1.0, cd * 0.7)
        # lit window strips: only on towers close to the plaza (far towers are hundreds of emissive quads -> hours in Cycles)
        if z > -70 and abs(x) < 42:
            wc = R.randrange(4); wg = W[wc]
            for fl in range(2 + R.randrange(3)):
                yy = y + R.uniform(2.0, max(3.0, ch - 2.6))
                hw = cw * 0.36
                wg.quad((x - hw, yy, z + cd / 2 + 0.06), (x + hw, yy, z + cd / 2 + 0.06),
                        (x + hw, yy + 1.9, z + cd / 2 + 0.06), (x - hw, yy + 1.9, z + cd / 2 + 0.06))
        y += ch; cw *= R.uniform(0.62, 0.85); cd *= R.uniform(0.62, 0.85); ch *= R.uniform(0.3, 0.6)
    if R.random() < 0.6:
        T.box(x, y + 7, z, 0.6, 14, 0.6)
        W[3].sphere(x, y + 14.4, z, 0.55, 8, 5)

for gx in range(-13, 14):
    for gz in range(-22, -3):
        x = gx * 9.5 + R.uniform(-1.5, 1.5); z = gz * 9.5 + R.uniform(-1.5, 1.5)
        # keep the plaza (r < 22 around mech) and the central avenue open
        if math.hypot(x + 0.4, (z + 1.6) * 0.9) < 26: continue
        if abs(x) < 7 and z > -120: continue
        if R.random() < 0.30: continue
        dist_f = max(0.0, (-z - 20) / 200.0)
        h = (16 + 80 * R.random() ** 1.6) * (1.0 + dist_f * 1.6)
        if abs(x) < 26: h *= 0.55
        if z > -60: h = min(h, 46)
        tower(x, z, R.uniform(5.5, 8.5), R.uniform(5.5, 8.5), h, R.randrange(3))
    if T.count() + G.count() + P.count() + sum(g.count() for g in W) > 90000:
        flush("c%d" % gx)
flush("c")
print("city faces", total)

# ---- skyway monorail crossing behind the mech ----
box("SkyBeam", 0, 17.5, -34, 130, 0.7, 2.6, preset="chrome")
box("SkyBeamGlow", 0, 16.9, -32.6, 130, 0.14, 0.14, preset="neon", emission_color=[0.3, 0.9, 1.0], emission_strength=7)
for i, px in enumerate((-34, -10, 14, 38)):
    box("SkyPylon%d" % i, px, 8.75, -34, 1.2, 17.5, 1.6, preset="chrome")
for i, (x, w) in enumerate([(-17.0, 11.0), (-4.5, 11.0), (8.0, 11.0)]):
    box("Train%d" % i, x, 19.3, -34, w, 2.7, 2.6, preset="pearl", color=[0.95, 0.95, 0.97])
    box("TrainWin%d" % i, x, 19.55, -32.66, w - 1.4, 0.75, 0.08, preset="neon", emission_color=[0.55, 0.9, 1.0], emission_strength=6)
    box("TrainStripe%d" % i, x, 18.6, -32.66, w - 0.6, 0.16, 0.06, preset="neon", emission_color=[1.0, 0.35, 0.1], emission_strength=5)

# ---- flying cars: bodies + light streaks in the traffic lanes ----
cars = Geo(); streaks = [Geo(), Geo(), Geo()]
scols = [[1.0, 0.25, 0.3], [1.0, 0.85, 0.55], [0.4, 0.85, 1.0]]
for i in range(46):
    y = R.choice([9, 13, 22, 27, 33, 40]) + R.uniform(-1.5, 1.5)
    if R.random() < 0.5:
        x = R.choice([-1, 1]) * R.uniform(4.5, 26); z = R.uniform(-95, 8); dz = 1
    else:
        z = R.uniform(-100, -12); x = R.uniform(-70, 70); dz = 0
    s_ = R.uniform(0.8, 1.5)
    if dz:
        cars.box(x, y, z, 1.8 * s_, 0.6 * s_, 0.9 * s_)
        k = R.randrange(3)
        streaks[k].box(x, y, z + R.uniform(2.5, 6.0), 0.22, 0.22, R.uniform(4, 10))
    else:
        cars.box(x, y, z, 0.9 * s_, 0.6 * s_, 1.8 * s_)
        k = R.randrange(3)
        streaks[k].box(x + R.uniform(2.5, 6.0), y, z, R.uniform(4, 10), 0.22, 0.22)
cars.flush("Cars", preset="dark_chrome")
for k in range(3):
    total += streaks[k].flush("Streaks%d" % k, preset="neon", emission_color=scols[k], emission_strength=14)

# ---- holographic billboards on two towers ----
box("HoloFrame1", -13.8, 15.5, 1.5, 0.4, 7.6, 7.6, preset="dark_chrome")
box("Holo1", -13.55, 15.5, 1.5, 0.08, 6.6, 6.6, preset="neon", emission_color=[1.0, 0.25, 0.72], emission_strength=6)
for k in range(3):
    box("Holo1bar%d" % k, -13.48, 12.6 + k * 1.6, 1.5, 0.05, 0.55, 4.6, preset="neon", emission_color=[0.25, 0.95, 1.0], emission_strength=8)
box("HoloFrame2", 13.8, 19.5, -9.0, 0.4, 8.0, 9.0, preset="dark_chrome")
box("Holo2", 13.55, 19.5, -9.0, 0.08, 7.0, 8.0, preset="neon", emission_color=[0.2, 0.85, 1.0], emission_strength=5)
prim("sphere", "Holo2Orb", t=[13.48, 19.5, -9.0], s=[0.06, 1.0, 1.0], params={"radius": 2.3, "segments": 28, "rings": 14})
mat("Holo2Orb", preset="neon", emission_color=[1.0, 0.85, 0.3], emission_strength=7)

# ---- chrome reflection panels for the mech ----
panel("SoftL", -9.5, 5.2, 6.0, 4.0, 4.0, rot=(0, 55, 90), color=(1.0, 0.55, 0.75), strength=2.6)
panel("SoftR", 9.5, 5.2, 6.0, 4.0, 4.0, rot=(0, -55, -90), color=(0.45, 0.85, 1.0), strength=2.6)
panel("SoftTop", 0, 11.0, 7.0, 4.0, 3.2, rot=(180, 0, 0), color=(0.85, 0.9, 1.0), strength=1.4)
light("point", "MechKey", translate=[2.5, 7.5, 7.0], intensity=1.6, color=[1.0, 0.86, 0.72], shadow=True)
light("point", "CityFill", translate=[-8.0, 10.0, -6.0], intensity=1.0, color=[0.7, 0.8, 1.0], shadow=False)
world(cast_light=True)
call("camera_set", name="Main Camera", far=9000 * K)
cam([0.75, 1.05, 8.6], [0.1, 3.55, -1.8], focal=21)
print("TOTAL FACES", total)
print(render("15_chrome_city_mech_walk")["seconds"])
