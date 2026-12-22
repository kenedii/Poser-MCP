"""Scene 24: ARCADE AT NIGHT (1996) - a retro tin robot celebrates in front of a glowing cabinet, neon rows receding into the dark."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(24)
new_scene(figure=False)

# ---- room: black walls, neon-patterned arcade carpet, dark ceiling with tubes ----
box("Floor", 0, -0.05, 0, 9.0, 0.10, 10.0, preset="carpet", color=[0.035, 0.025, 0.09], roughness=0.85)
gp = Geo()
for ix in range(-9, 10):
    for iz in range(-11, 5):
        x = ix * 0.5; z = iz * 0.5
        if (ix * 7 + iz * 3) % 5 == 0:
            gp.quad((x, 0.004, z + 0.5), (x + 0.5, 0.004, z + 0.5), (x + 0.5, 0.004, z), (x, 0.004, z), mi=(ix + iz) % 4)
gp.flush_multi("CarpetPattern", [("CarpetA", {"preset": "carpet", "color": [0.55, 0.08, 0.5], "roughness": 0.85}),
                                 ("CarpetB", {"preset": "carpet", "color": [0.05, 0.35, 0.55], "roughness": 0.85}),
                                 ("CarpetC", {"preset": "carpet", "color": [0.85, 0.55, 0.05], "roughness": 0.85}),
                                 ("CarpetD", {"preset": "carpet", "color": [0.08, 0.08, 0.22], "roughness": 0.85})])
box("WallBack", 0, 2.0, -4.85, 9.0, 4.0, 0.14, preset="matte", color=[0.07, 0.05, 0.14])
box("WallL", -4.45, 2.0, 0, 0.14, 4.0, 10.0, preset="matte", color=[0.06, 0.05, 0.12])
box("WallR", 4.45, 2.0, 0, 0.14, 4.0, 10.0, preset="matte", color=[0.06, 0.05, 0.12])
box("Ceiling", 0, 4.05, 0, 9.0, 0.14, 10.0, preset="matte", color=[0.03, 0.03, 0.06])
# ceiling neon tubes (black-light rows)
tubes = [Geo() for _ in range(3)]
for k, z in enumerate((-3.6, -2.0, -0.4, 1.2)):
    tubes[k % 2].box(-0.3, 3.92, z, 7.2, 0.06, 0.09)
for x in (-3.3, -1.5, 0.3, 2.1, 3.8):
    tubes[2].box(x, 3.90, -1.6, 0.09, 0.06, 6.8)
tubes[0].flush("TubePink", preset="neon", emission_color=[1.0, 0.18, 0.62], emission_strength=9)
tubes[1].flush("TubeCyan", preset="neon", emission_color=[0.12, 0.85, 1.0], emission_strength=9)
tubes[2].flush("TubeViolet", preset="neon", emission_color=[0.55, 0.3, 1.0], emission_strength=6)

# ---- arcade cabinet builder ----
def cabinet(name, x, z, ry=0.0, body=(0.10, 0.09, 0.16), art=(1.0, 0.55, 0.1), screen=(0.2, 0.8, 1.0), marquee=(1.0, 0.25, 0.6),
            screen_strength=5.5, scale=1.0, sprites=True):
    s = scale
    dx = lambda o: o
    # side panels (art color gives each cabinet its signature stripe)
    for sd in (-1, 1):
        box("%s_side%d" % (name, sd), x + sd * 0.38 * s * math.cos(math.radians(ry)), 0.92 * s, z - sd * 0.38 * s * math.sin(math.radians(ry)),
            0.05 * s, 1.84 * s, 0.80 * s, ry=ry, preset="glossy_plastic", color=list(art), roughness=0.25)
    box(name + "_body", x, 0.92 * s, z, 0.72 * s, 1.80 * s, 0.72 * s, ry=ry, preset="glossy_plastic", color=list(body), roughness=0.3)
    # screen bezel + glowing screen (front faces local +Z)
    c, sn = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    def F(lx, ly, lz, sx, sy, sz, **kw):
        wx = x + lx * c + lz * sn; wz = z - lx * sn + lz * c
        return box(kw.pop("nm"), wx, ly * s, wz, sx * s, sy * s, sz * s, ry=ry, **kw)
    F(0, 1.38, 0.345, 0.66, 0.56, 0.05, nm=name + "_bezel", preset="black_gloss")
    F(0, 1.40, 0.365, 0.50, 0.38, 0.02, nm=name + "_screen", preset="neon", emission_color=list(screen), emission_strength=screen_strength)
    F(0, 1.40, 0.372, 0.50, 0.035, 0.012, nm=name + "_scan1", preset="black_gloss")
    F(0, 1.51, 0.372, 0.50, 0.035, 0.012, nm=name + "_scan2", preset="black_gloss")
    if sprites:
        sc2 = [[1.0, 0.9, 0.25], [1.0, 0.35, 0.5], [0.4, 1.0, 0.55], [0.75, 0.45, 1.0]][R.randrange(4)]
        F(-0.11, 1.36, 0.382, 0.09, 0.09, 0.008, nm=name + "_spr1", preset="neon", emission_color=sc2, emission_strength=11)
        F(0.07, 1.45, 0.382, 0.07, 0.07, 0.008, nm=name + "_spr2", preset="neon", emission_color=sc2, emission_strength=11)
        F(0.14, 1.33, 0.382, 0.06, 0.06, 0.008, nm=name + "_spr3", preset="neon", emission_color=[1.0, 0.95, 0.85], emission_strength=11)
    # marquee
    F(0, 1.80, 0.36, 0.62, 0.20, 0.04, nm=name + "_marquee", preset="neon", emission_color=list(marquee), emission_strength=10)
    for k in range(3):
        F(-0.17 + k * 0.17, 1.80, 0.382, 0.11, 0.09, 0.012, nm="%s_mglyph%d" % (name, k), preset="black_gloss")
    # sloped control deck + stick + buttons
    F(0, 1.00, 0.40, 0.70, 0.07, 0.34, nm=name + "_deck", preset="black_gloss", rx=14)
    F(-0.16, 1.06, 0.42, 0.025, 0.12, 0.025, nm=name + "_stick", preset="dark_chrome", rx=14)
    wxs = x + (-0.16) * c + 0.44 * sn; wzs = z - (-0.16) * sn + 0.44 * c
    sph(name + "_stickball", wxs, 1.14 * s, wzs, 0.038 * s, 16, 8, preset="glossy_plastic", color=[1.0, 0.15, 0.2], roughness=0.15)
    for k, col in enumerate([[1.0, 0.85, 0.2], [0.2, 0.9, 1.0], [1.0, 0.3, 0.55]]):
        wxb = x + (0.02 + k * 0.085) * c + 0.43 * sn; wzb = z - (0.02 + k * 0.085) * sn + 0.43 * c
        sph("%s_btn%d" % (name, k), wxb, 1.062 * s, wzb, 0.028 * s, 12, 6, preset="neon", emission_color=col, emission_strength=7)
    # coin door
    F(0, 0.48, 0.365, 0.26, 0.34, 0.03, nm=name + "_coin", preset="dark_chrome")
    F(-0.07, 0.56, 0.385, 0.05, 0.015, 0.012, nm=name + "_slot1", preset="neon", emission_color=[1.0, 0.3, 0.2], emission_strength=8)
    F(0.07, 0.56, 0.385, 0.05, 0.015, 0.012, nm=name + "_slot2", preset="neon", emission_color=[1.0, 0.3, 0.2], emission_strength=8)
    F(0, 0.83, 0.365, 0.56, 0.05, 0.03, nm=name + "_trim", preset="neon", emission_color=list(art), emission_strength=6)

CAB = [
    # back wall row
    ("CabA", -2.55, -4.36, 0, (0.10, 0.09, 0.16), (1.0, 0.55, 0.10), (1.0, 0.45, 0.15), (1.0, 0.8, 0.2)),
    ("CabB", -1.68, -4.36, 0, (0.12, 0.10, 0.12), (0.15, 0.75, 0.95), (0.2, 0.9, 0.7), (0.2, 0.85, 1.0)),
    ("CabC", 1.72, -4.36, 0, (0.10, 0.09, 0.16), (0.95, 0.25, 0.55), (1.0, 0.35, 0.75), (1.0, 0.3, 0.6)),
    ("CabD", 2.60, -4.36, 0, (0.12, 0.1, 0.1), (0.55, 0.85, 0.2), (0.45, 0.95, 0.4), (0.9, 0.85, 0.2)),
    # left wall row (facing +X into the aisle)
    ("CabE", -4.02, -3.55, 90, (0.10, 0.09, 0.16), (0.9, 0.25, 0.3), (0.95, 0.3, 0.2), (1.0, 0.45, 0.15)),
    ("CabF", -4.02, -2.68, 90, (0.12, 0.10, 0.14), (0.2, 0.65, 0.95), (0.2, 0.75, 1.0), (0.3, 0.95, 1.0)),
    ("CabG", -4.02, -1.81, 90, (0.10, 0.09, 0.16), (0.95, 0.78, 0.15), (0.9, 0.7, 0.2), (1.0, 0.85, 0.25)),
    ("CabH", -4.02, -0.94, 90, (0.12, 0.10, 0.12), (0.6, 0.35, 0.9), (0.65, 0.35, 1.0), (0.7, 0.45, 1.0)),
    # right wall row
    ("CabI", 4.02, -3.55, -90, (0.10, 0.09, 0.16), (0.9, 0.3, 0.6), (1.0, 0.4, 0.6), (1.0, 0.35, 0.65)),
    ("CabJ", 4.02, -2.68, -90, (0.12, 0.10, 0.12), (0.25, 0.8, 0.55), (0.3, 0.9, 0.6), (0.45, 1.0, 0.6)),
]
for (nm, x, z, ry, body, art, screen, marq) in CAB:
    cabinet(nm, x, z, ry, body, art, screen, marq)

# ---- hero cabinet: the big fighting-game machine the retro bot just beat ----
HXZ = -0.35
cabinet("HeroCab", HXZ, -4.30, 0, (0.11, 0.10, 0.18), (0.98, 0.72, 0.12), (0.15, 0.55, 1.0), (1.0, 0.2, 0.65), screen_strength=6.0, scale=1.14)
# big "HIGH SCORE" marquee above the hero cabinet
box("HighScoreBoard", HXZ, 2.86, -4.72, 3.1, 0.62, 0.10, preset="black_gloss")
for k, (dx, col, w) in enumerate([(-1.12, [1.0, 0.85, 0.25], 0.34), (-0.62, [1.0, 0.25, 0.35], 0.28), (-0.18, [1.0, 0.85, 0.25], 0.36), (0.38, [0.2, 0.9, 1.0], 0.30), (0.92, [1.0, 0.25, 0.65], 0.40)]):
    box("HSGlyph%d" % k, HXZ + dx, 2.86, -4.66, w, 0.36, 0.05, preset="neon", emission_color=col, emission_strength=12)
# blinking roof beacon on the hero cabinet
sph("Beacon", HXZ, 2.28, -4.30, 0.10, 20, 10, preset="neon", emission_color=[1.0, 0.3, 0.2], emission_strength=14)

# ---- the retro bot hero, arms up cheering ----
bot = retro_bot("Champ", 0.62, -2.75, h=0.98, y=0.0, body=(0.86, 0.14, 0.14), accent=(1.0, 0.82, 0.15), metal="chrome", eye=(0.2, 1.0, 1.0))

# ---- claw machine + change machine on the right, front ----
CXm, CZm = 3.15, -0.35
box("ClawBase", CXm, 0.42, CZm, 0.86, 0.84, 0.78, preset="glossy_plastic", color=[0.90, 0.25, 0.65], roughness=0.25)
box("ClawBack", CXm, 1.30, CZm - 0.36, 0.86, 0.92, 0.06, preset="glossy_plastic", color=[0.90, 0.25, 0.65], roughness=0.25)
for sx in (-1, 1):
    box("ClawPost%d" % sx, CXm + sx * 0.41, 1.30, CZm + 0.34, 0.045, 0.92, 0.045, preset="glossy_plastic", color=[0.9, 0.75, 0.15])
box("ClawTop", CXm, 1.80, CZm, 0.90, 0.10, 0.80, preset="glossy_plastic", color=[0.9, 0.75, 0.15])
box("ClawNeon", CXm, 1.80, CZm + 0.41, 0.80, 0.07, 0.03, preset="neon", emission_color=[1.0, 0.85, 0.25], emission_strength=10)
box("ClawGlow", CXm, 1.73, CZm, 0.7, 0.04, 0.6, preset="neon", emission_color=[1.0, 0.85, 0.55], emission_strength=3.5)
for k in range(9):   # plush prizes
    px = CXm - 0.27 + (k % 3) * 0.27 + R.uniform(-0.04, 0.04); pz = CZm - 0.18 + (k // 3) * 0.2 + R.uniform(-0.03, 0.03)
    sph("Plush%d" % k, px, 0.93 + (0.05 if k % 2 else 0.0), pz, 0.10, 16, 10, preset="matte",
        color=[[1.0, 0.6, 0.7], [0.55, 0.8, 1.0], [1.0, 0.9, 0.45], [0.6, 0.9, 0.5], [0.85, 0.6, 1.0]][k % 5])
cyl("ClawRod", CXm, 1.45, CZm, 0.018, 0.28, 10, preset="chrome")
for a in (0, 120, 240):
    box("ClawProng%d" % a, CXm + 0.05 * math.cos(math.radians(a)), 1.40, CZm + 0.05 * math.sin(math.radians(a)), 0.025, 0.14, 0.025, rz=20 * math.cos(math.radians(a)), preset="chrome")
box("ClawJoystick", CXm + 0.12, 0.90, CZm + 0.40, 0.03, 0.10, 0.03, preset="dark_chrome")
sph("ClawBall", CXm + 0.12, 0.97, CZm + 0.40, 0.04, 12, 6, preset="glossy_plastic", color=[1.0, 0.15, 0.2])
box("ClawSlot", CXm - 0.2, 0.80, CZm + 0.40, 0.25, 0.05, 0.03, preset="black_gloss")
# change machine near right wall front
box("ChangeMachine", 4.05, 1.05, -0.9, 0.36, 2.1, 0.72, preset="glossy_plastic", color=[0.15, 0.25, 0.6], roughness=0.3)
box("ChangeScreen", 3.86, 1.55, -0.9, 0.03, 0.20, 0.44, preset="neon", emission_color=[0.25, 1.0, 0.55], emission_strength=6)
box("ChangeSlot", 3.865, 1.1, -0.9, 0.03, 0.10, 0.34, preset="black_gloss")
box("ChangeTop", 4.02, 2.22, -0.9, 0.44, 0.24, 0.76, preset="neon", emission_color=[1.0, 0.82, 0.2], emission_strength=9)

# ---- prize shelf on the back-left corner / coin-op stool ----
box("StoolSeat", -1.6, 0.62, -2.9, 0.42, 0.08, 0.42, preset="glossy_plastic", color=[1.0, 0.2, 0.3])
cyl("StoolPost", -1.6, 0.0, -2.9, 0.045, 0.6, 16, preset="chrome")
cyl("StoolBase", -1.6, 0.0, -2.9, 0.24, 0.03, 24, preset="dark_chrome")
# tokens scattered on the carpet
for k in range(7):
    cyl("Token%d" % k, R.uniform(-1.4, 1.4), 0.012, R.uniform(-2.4, 0.6), 0.032, 0.012, 16, preset="gold")

# ---- light & reflections ----
panel("SoftHeroL", -2.0, 1.7, 0.6, 2.2, 1.6, rot=(0, 55, 90), color=(1.0, 0.3, 0.7), strength=4.5)
panel("SoftHeroR", 2.4, 1.7, 0.8, 2.2, 1.6, rot=(0, -55, -90), color=(0.3, 0.8, 1.0), strength=4.5)
panel("SoftTop", 0.4, 3.6, 0.4, 2.6, 2.0, rot=(180, 0, 0), color=(0.95, 0.85, 1.0), strength=4.0)
light("point", "ScreenSpill", translate=[HXZ, 1.45, -3.4], intensity=1.2, color=[0.30, 0.55, 1.0], shadow=False)
light("point", "ClawSpill", translate=[CXm, 1.6, CZm + 0.5], intensity=0.8, color=[1.0, 0.8, 0.5], shadow=False)
world(world_color=[0.08, 0.06, 0.15], background_color=[0.02, 0.015, 0.04])
cam([1.05, 1.32, 2.45], [-0.30, 1.18, -4.0], focal=22)
print(render("24_arcade_night")["seconds"])
