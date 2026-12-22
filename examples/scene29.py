"""Scene 29: Y2K NEW YEAR ROOFTOP PARTY - midnight 1999 -> 2000: chrome android, tin robot and droid friends celebrate beneath fireworks."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(29)
new_scene(figure=True)
mat(FIG, material="Body", preset="chrome")

env_sky("y2k_midnight", top=(0.006, 0.010, 0.045), horizon=(0.20, 0.12, 0.32), bottom=(0.03, 0.025, 0.05),
        glow=(0.50, 0.26, 0.46), stars=420, strength=0.9)

# ---- rooftop deck + parapet ----
box("RoofBase", 0, -0.11, 0.4, 12.4, 0.12, 11.6, preset="matte", color=[0.07, 0.07, 0.09], roughness=0.7)
box("Deck", 0, -0.025, 0.2, 8.8, 0.05, 6.6, preset="wood", color=[0.30, 0.19, 0.12], roughness=0.28, reflectivity=0.16)
for k in range(9):   # deck plank grooves
    box("DeckLine%d" % k, -4.2 + k * 1.05, 0.002, 0.2, 0.02, 0.006, 6.5, preset="black_gloss")
box("ParapetBack", 0, 0.52, -5.0, 12.4, 1.04, 0.30, preset="matte", color=[0.15, 0.14, 0.18])
box("ParapetCap", 0, 1.07, -5.0, 12.5, 0.06, 0.40, preset="chrome")
cyl("BackRail", 0, 1.34, -5.0, 0.028, 12.2, 12, rz=90, preset="chrome")
for k in range(9):
    box("BackPost%d" % k, -6.0 + k * 1.5, 1.21, -5.0, 0.05, 0.26, 0.05, preset="chrome")
for s in (-1, 1):
    box("ParapetSide%d" % s, s * 6.05, 0.50, 0.4, 0.28, 1.0, 11.4, preset="matte", color=[0.14, 0.13, 0.17])
    box("ParapetSideCap%d" % s, s * 6.05, 1.03, 0.4, 0.36, 0.06, 11.5, preset="chrome")

# ---- skyline (silhouette + lit window strips) ----
city = Geo(); wins = Geo(); wc = 0
TOWERS = [(-34, -30, 8, 8, 16), (-25, -34, 7, 7, 24), (-15, -30, 9, 8, 13), (-6, -36, 8, 8, 21), (4, -32, 7, 7, 15), (13, -35, 9, 8, 26),
          (23, -31, 8, 8, 17), (32, -37, 9, 9, 23), (41, -33, 8, 8, 14),
          (-38, -52, 11, 10, 34), (-27, -55, 10, 10, 44), (-6, -58, 11, 11, 38), (8, -52, 10, 10, 48), (24, -56, 11, 10, 40),
          (39, -58, 12, 11, 46), (52, -55, 10, 10, 32),
          (-48, -78, 14, 12, 58), (-30, -82, 13, 12, 66), (-14, -86, 15, 13, 72), (6, -84, 14, 13, 64), (22, -88, 14, 13, 76),
          (40, -84, 15, 13, 60), (58, -80, 14, 12, 54), (-60, -84, 13, 12, 50)]
for i, (x, z, w, d, h) in enumerate(TOWERS):
    mi = i % 3
    city.box(x, h / 2.0 - 0.5, z, w, h, d, mi=mi)
    if i % 3 == 0:
        city.box(x, h + 1.2, z - 1, w * 0.5, 2.4, d * 0.5, mi=mi)
        city.box(x, h + 2.9, z - 1, 0.3, 2.6, 0.3, mi=3)
    elif i % 3 == 1:
        city.box(x + w * 0.2, h + 1.5, z, 0.22, 4.0, 0.22, mi=3)
    if z > -60:
        for r in range(2 + i % 3):
            wy = R.uniform(3.0, h - 3.0)
            wins.box(x, wy, z + d / 2.0 + 0.04, w * R.uniform(0.55, 0.85), 0.26, 0.06, mi=(i + r) % 4)
# landmark tower
city.box(-11, 29.5, -64, 10, 60, 10, mi=0)
city.box(-11, 62.0, -64, 7, 6, 7, mi=2)
city.box(-11, 67.0, -64, 4, 5, 4, mi=0)
city.box(-11, 74.0, -64, 0.5, 10, 0.5, mi=3)
city.flush_multi("Skyline", [("SkyA", {"preset": "glossy_plastic", "color": [0.055, 0.065, 0.12], "roughness": 0.3, "reflectivity": 0.1}),
                             ("SkyB", {"preset": "glossy_plastic", "color": [0.10, 0.08, 0.14], "roughness": 0.35}),
                             ("SkyC", {"preset": "glossy_plastic", "color": [0.04, 0.09, 0.15], "roughness": 0.25, "reflectivity": 0.15}),
                             ("SkySpire", {"preset": "brushed_steel"})])
for r in range(9):
    for k in range(1):
        wins.box(-11, 6.0 + r * 5.8, -58.96, 6.5 if r not in (2, 6) else 4.5, 0.34, 0.06, mi=r % 4)
wins.flush_multi("SkyWindows", [("WinWarm", {"preset": "neon", "emission_color": [1.0, 0.72, 0.36], "emission_strength": 3.2}),
                                ("WinCool", {"preset": "neon", "emission_color": [0.55, 0.80, 1.0], "emission_strength": 3.0}),
                                ("WinPink", {"preset": "neon", "emission_color": [1.0, 0.45, 0.65], "emission_strength": 3.2}),
                                ("WinGold", {"preset": "neon", "emission_color": [1.0, 0.85, 0.5], "emission_strength": 3.6})])
sph("Beacon", -11, 79.3, -64, 0.55, 16, 8, preset="neon", emission_color=[1.0, 0.15, 0.12], emission_strength=20)

# ---- fireworks (radial streaks in the XY plane) ----
def burst(name, cx, cy, cz, r_in, r_out, n, color, strength=15.0, thick=0.22, seed=1):
    RR = rmod.Random(seed)
    g = Geo()
    g.sphere(cx, cy, cz, 0.62, 10, 6)
    for i in range(n):
        a = 2 * math.pi * i / n + RR.uniform(-0.10, 0.10)
        L = r_out - r_in
        mid = r_in + L * 0.5
        g.box(cx + math.cos(a) * mid, cy + math.sin(a) * mid, cz, L, thick, thick, rz=a)
        d = r_out + RR.uniform(0.3, 1.1)
        g.box(cx + math.cos(a) * d, cy + math.sin(a) * d, cz, thick, thick, thick, rz=a)
        # inner petal streak
        g.box(cx + math.cos(a + 0.39) * mid * 0.62, cy + math.sin(a + 0.39) * mid * 0.62, cz, L * 0.42, thick * 0.7, thick * 0.7, rz=a + 0.39)
    g.flush(name, material=name + "Mat", preset="neon", emission_color=list(color), emission_strength=strength)

burst("FwPink", -15.0, 18.0, -42.0, 1.0, 4.6, 14, (1.0, 0.28, 0.62), 16.0, 0.24, 1)
burst("FwCyan", 10.5, 21.5, -46.0, 1.0, 5.0, 15, (0.20, 0.88, 1.0), 16.0, 0.24, 2)
burst("FwGold", 25.0, 15.0, -40.0, 1.0, 4.4, 14, (1.0, 0.76, 0.25), 16.0, 0.26, 3)
burst("FwGreen", -29.0, 12.0, -38.0, 0.8, 3.6, 12, (0.35, 1.0, 0.45), 15.0, 0.22, 4)
burst("FwViolet", 1.0, 25.0, -52.0, 0.9, 4.2, 13, (0.80, 0.55, 1.0), 17.0, 0.24, 5)
burst("FwOrange", 20.0, 26.5, -54.0, 0.9, 4.6, 14, (1.0, 0.50, 0.20), 16.0, 0.25, 6)
burst("FwSmallA", -7.0, 9.5, -30.0, 0.5, 2.4, 10, (0.5, 0.95, 1.0), 13.0, 0.16, 7)
burst("FwSmallB", 33.0, 10.5, -36.0, 0.5, 2.6, 10, (1.0, 0.45, 0.8), 13.0, 0.16, 8)

# ---- neon "2000" on a black frame at the back of the deck ----
box("YearBoard", 0.05, 2.32, -4.55, 3.75, 1.42, 0.12, preset="black_gloss")
for s in (-1, 1):
    box("YearLeg%d" % (1 if s > 0 else 0), 0.05 + s * 1.55, 0.82, -4.58, 0.10, 1.64, 0.10, preset="dark_chrome")
    box("YearFoot%d" % (1 if s > 0 else 0), 0.05 + s * 1.55, 0.03, -4.58, 0.55, 0.06, 0.5, preset="dark_chrome")
SEG = {"a": (0, 0.44, 1.0, 0.13), "g": (0, 0.0, 1.0, 0.13), "d": (0, -0.44, 1.0, 0.13),
       "f": (-0.44, 0.22, 0.13, 0.44), "b": (0.44, 0.22, 0.13, 0.44), "e": (-0.44, -0.22, 0.13, 0.44), "c": (0.44, -0.22, 0.13, 0.44)}
DIGITS = [("2", "abged", [1.0, 0.22, 0.62]), ("0", "abcdef", [0.15, 0.85, 1.0]), ("0", "abcdef", [1.0, 0.22, 0.62]), ("0", "abcdef", [1.0, 0.78, 0.22])]
for i, (dg, segs, col) in enumerate(DIGITS):
    cx = -1.26 + i * 0.84
    for sname in segs:
        dx, dy, sw, sh = SEG[sname]
        box("Year_%d_%s" % (i, sname), cx + dx * 0.50, 2.33 + dy * 1.02, -4.46, sw * 0.50, sh * 1.02, 0.06, preset="neon", emission_color=col, emission_strength=15)
# glow under the sign
box("YearGlow", 0.05, 1.58, -4.50, 3.4, 0.035, 0.06, preset="neon", emission_color=[1.0, 0.35, 0.72], emission_strength=6)

# ---- string lights between two poles ----
for s in (-1, 1):
    cyl("Pole%d" % (1 if s > 0 else 0), s * 4.95, 0.0, -3.5, 0.045, 2.85, 16, preset="chrome")
    box("PoleFoot%d" % (1 if s > 0 else 0), s * 4.95, 0.05, -3.5, 0.34, 0.10, 0.34, preset="dark_chrome")
bugs = [Geo(), Geo()]
for k in range(17):
    x = -4.8 + k * 0.6
    y = 2.72 - 0.62 * (1.0 - (x / 4.95) ** 2)
    bugs[k % 2].sphere(x, y - 0.07, -3.5, 0.06, 8, 5)
    bugs[k % 2].box(x, y + 0.16, -3.5, 0.035, 0.10, 0.035)   # tiny socket
bugs[0].flush("BulbsAmber", material="BulbAmber", preset="neon", emission_color=[1.0, 0.72, 0.36], emission_strength=13)
bugs[1].flush("BulbsWhite", material="BulbWhite", preset="neon", emission_color=[1.0, 0.90, 0.68], emission_strength=13)

# ---- the party crew ----
# chrome android (Andy) cheering
pose_preset("cheer")
call("figure_set", name=FIG, drop_to_floor=True)
call("actor_set", name="Body", figure=FIG, translate=[-0.85 * K, 0.0, 0.55 * K])
call("actor_set", name="Body", figure=FIG, rotate=[0, -8, 0])
# tin robot with a party hat, both arms up
rb = retro_bot("Pal", 0.38, 0.32, h=0.94, y=0.0, body=(0.86, 0.14, 0.14), accent=(1.0, 0.82, 0.15), metal="chrome", eye=(0.2, 1.0, 1.0), arms="up")
cyl("PartyHat", 0.38, 1.045, 0.32, 0.092, 0.22, 20, r_top=0.008, rz=10, preset="glossy_plastic", color=[0.95, 0.30, 0.62], roughness=0.2)
sph("PartyHatPom", 0.38 + 0.048, 1.268, 0.32, 0.036, 14, 8, preset="glossy_plastic", color=[1.0, 0.85, 0.25])
# astro droid pal
astro_bot("Pal2", 1.82, -0.35, h=1.0, body=(0.93, 0.94, 0.97), accent=(0.10, 0.45, 0.90), metal="chrome", eye=(0.3, 1.0, 1.0))
# floating orb bots
orb_bot("FlyOrb", -2.35, 2.35, -1.35, r=0.27, body_preset="chrome", eye=(1.0, 0.42, 0.2), accent=(1.0, 0.78, 0.2))
orb_bot("FlyOrb2", 3.25, 2.85, -1.75, r=0.24, body_preset="chrome", eye=(0.2, 1.0, 1.0), accent=(1.0, 0.3, 0.7))

# ---- party table with champagne tower (left) ----
TXt, TZt = -2.65, 0.95
box("TableTop", TXt, 0.86, TZt, 1.6, 0.05, 0.78, preset="ceramic", color=[0.95, 0.94, 0.90])
box("TableClothF", TXt, 0.60, TZt + 0.40, 1.64, 0.56, 0.025, preset="ceramic", color=[0.93, 0.92, 0.88])
box("TableClothL", TXt - 0.81, 0.60, TZt, 0.025, 0.56, 0.80, preset="ceramic", color=[0.93, 0.92, 0.88])
box("TableClothR", TXt + 0.81, 0.60, TZt, 0.025, 0.56, 0.80, preset="ceramic", color=[0.93, 0.92, 0.88])
for sx in (-0.72, 0.72):
    for sz in (-0.31, 0.31):
        cyl("TableLeg%.0f_%.0f" % (sx * 10, sz * 10), TXt + sx, 0.0, TZt + sz, 0.025, 0.86, 12, preset="chrome")
# champagne coupe tower
CT_X, CT_Z, CT_Y = TXt - 0.42, TZt + 0.02, 0.895
def coupe(name, x, y, z):
    cyl(name + "_bowl", x, y, z, 0.042, 0.085, 18, r_top=0.072, preset="clear_plastic", color=[0.95, 0.97, 1.0], opacity=0.35)
    cyl(name + "_wine", x, y + 0.004, z, 0.036, 0.055, 16, r_top=0.058, preset="glossy_plastic", color=[0.96, 0.80, 0.35], roughness=0.15)
    cyl(name + "_stem", x, y - 0.055, z, 0.009, 0.055, 10, preset="clear_plastic", color=[0.95, 0.97, 1.0], opacity=0.4)
    cyl(name + "_foot", x, y - 0.062, z, 0.045, 0.010, 18, preset="clear_plastic", color=[0.95, 0.97, 1.0], opacity=0.4)
for k, (dx, dz) in enumerate([(-0.075, -0.065), (0.075, -0.065), (-0.075, 0.065), (0.075, 0.065)]):
    coupe("CoupeB%d" % k, CT_X + dx, CT_Y + 0.062, CT_Z + dz)
coupe("CoupeT0", CT_X, CT_Y + 0.062 + 0.115, CT_Z)
# champagne bottle
cyl("ChampBody", TXt + 0.12, 0.885, TZt - 0.02, 0.056, 0.21, 20, preset="glossy_plastic", color=[0.04, 0.16, 0.08], roughness=0.1, reflectivity=0.25)
cyl("ChampShoulder", TXt + 0.12, 1.095, TZt - 0.02, 0.056, 0.085, 20, r_top=0.022, preset="glossy_plastic", color=[0.04, 0.16, 0.08], roughness=0.1)
cyl("ChampNeck", TXt + 0.12, 1.18, TZt - 0.02, 0.023, 0.08, 14, preset="glossy_plastic", color=[0.04, 0.16, 0.08], roughness=0.1)
cyl("ChampFoil", TXt + 0.12, 1.24, TZt - 0.02, 0.033, 0.075, 16, preset="gold")
box("ChampLabel", TXt + 0.12, 0.975, TZt + 0.037, 0.085, 0.095, 0.012, preset="ceramic", color=[0.94, 0.90, 0.78])
box("ChampLabelBand", TXt + 0.12, 0.975, TZt + 0.044, 0.085, 0.028, 0.008, preset="gold")
# ice bucket with bottle + cups + snack plate
cyl("Bucket", TXt + 0.58, 0.885, TZt - 0.08, 0.125, 0.20, 28, r_top=0.155, preset="chrome")
tor("BucketRim", TXt + 0.58, 1.085, TZt - 0.08, 0.155, 0.018, 32, 8, preset="chrome")
for k in range(5):
    a = k * 1.26
    sph("Ice%d" % k, TXt + 0.58 + 0.07 * math.cos(a), 1.06 + 0.02 * (k % 2), TZt - 0.08 + 0.07 * math.sin(a), 0.052, 12, 6, preset="clear_plastic", color=[0.85, 0.93, 1.0], opacity=0.55)
cyl("BucketBottle", TXt + 0.58 + 0.03, 1.02, TZt - 0.08 - 0.01, 0.048, 0.26, 18, rz=-18, preset="glossy_plastic", color=[0.04, 0.16, 0.08], roughness=0.1)
cyl("BucketBottleFoil", TXt + 0.58 + 0.03 + 0.077, 1.265, TZt - 0.09, 0.026, 0.07, 14, rz=-18, preset="gold")
for k, (dx, dz) in enumerate([(0.32, 0.2), (0.40, 0.16)]):
    cyl("RedCup%d" % k, TXt + dx + 0.0, 0.885 + k * 0.025, TZt + dz, 0.038, 0.115, 18, r_top=0.052, preset="glossy_plastic", color=[0.85, 0.10, 0.14], roughness=0.25)
cyl("SnackPlate", TXt - 0.05, 0.885, TZt + 0.24, 0.14, 0.016, 28, preset="ceramic", color=[0.96, 0.95, 0.92])
for k in range(6):
    a = k * 1.05
    sph("Snack%d" % k, TXt - 0.05 + 0.07 * math.cos(a), 0.915 + 0.012 * (k % 2), TZt + 0.24 + 0.07 * math.sin(a), 0.038, 12, 6, preset="matte", color=[[0.95, 0.78, 0.4], [0.9, 0.55, 0.25], [0.95, 0.88, 0.55]][k % 3])

# ---- balloons tied near the left parapet ----
for k, (bx, by, bz, col) in enumerate([(-5.25, 2.25, -2.6, [0.95, 0.35, 0.60]), (-4.85, 2.55, -3.0, [0.20, 0.75, 0.95]), (-5.5, 2.05, -3.2, [1.0, 0.82, 0.25]), (-5.0, 1.85, -2.3, [0.6, 0.45, 0.95])]):
    prim("sphere", "Balloon%d" % k, t=[bx, by, bz], s=[1.0, 1.22, 1.0], r=[0, 0, -10 + k * 6], params={"radius": 0.26, "segments": 24, "rings": 14})
    mat("Balloon%d" % k, preset="glossy_plastic", color=col, roughness=0.12, reflectivity=0.25)
    cyl("BalloonStr%d" % k, bx, 0.65, bz, 0.006, by - 0.72, 6, preset="ceramic", color=[0.9, 0.9, 0.88])
box("BalloonWeight", -5.15, 0.66, -2.8, 0.20, 0.10, 0.20, preset="dark_chrome")

# ---- confetti on the deck ----
conf = Geo(); cols = [(1.0, 0.3, 0.55), (0.25, 0.85, 1.0), (1.0, 0.82, 0.3), (0.45, 0.9, 0.5), (0.8, 0.55, 1.0), (0.95, 0.95, 0.95)]
for k in range(46):
    x = R.uniform(-3.6, 3.6); z = R.uniform(-1.6, 3.0)
    conf.box(x, 0.006 + 0.004 * (k % 2), z, 0.055, 0.006, 0.075, rot=R.uniform(0, 3.14), mi=k % 6)
conf.flush_multi("Confetti", [("Conf%d" % i, {"preset": "glossy_plastic", "color": list(c), "roughness": 0.3}) for i, c in enumerate(cols)])

# ---- lights / reflections ----
light("point", "StringGlow", translate=[0.0, 2.0, 0.2], intensity=1.2, color=[1.0, 0.78, 0.55], shadow=False)
light("point", "SignGlow", translate=[0.05, 2.2, -3.4], intensity=1.3, color=[1.0, 0.4, 0.75], shadow=False)
panel("SoftPartyL", -4.3, 1.8, 2.6, 2.2, 1.8, rot=(0, 58, 90), color=(1.0, 0.45, 0.70), strength=4.8)
panel("SoftPartyR", 4.2, 1.8, 2.8, 2.2, 1.8, rot=(0, -55, -90), color=(0.45, 0.80, 1.0), strength=4.8)
panel("SoftPartyFront", 0.2, 1.7, 6.1, 3.2, 1.9, rot=(90, 0, 0), color=(1.0, 0.85, 0.70), strength=3.4)
call("camera_set", name="Main Camera", far=14000 * K)
cam([0.55, 1.42, 5.75], [-0.30, 2.20, -5.0], focal=22)
print(render("29_y2k_newyear_rooftop_party")["seconds"])
