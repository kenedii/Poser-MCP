"""Scene 13: 1990s BEDROOM AT NIGHT - a tin-toy robot on a kid's desk, lit by a beige CRT, lava lamp and moonlight."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(13)
new_scene(figure=False)

# ---- room shell ----
box("WallBack", 0, 1.5, -1.65, 6.4, 3.0, 0.12, preset="matte", color=[0.50, 0.64, 0.70])
box("Baseboard", 0, 0.08, -1.57, 6.4, 0.16, 0.06, preset="glossy_plastic", color=[0.88, 0.86, 0.8])
box("WallLeft", -3.1, 1.5, 0.6, 0.12, 3.0, 4.6, preset="matte", color=[0.44, 0.58, 0.64])
box("Carpet", 0, -0.05, 0.5, 6.4, 0.10, 5.0, preset="carpet", color=[0.16, 0.22, 0.38], roughness=0.95)
box("DeskTop", -0.05, 0.73, -0.30, 2.9, 0.06, 1.35, preset="wood", color=[0.52, 0.34, 0.18])
box("DeskEdge", -0.05, 0.71, 0.37, 2.92, 0.05, 0.05, preset="wood", color=[0.36, 0.22, 0.11])
for i, (x, z) in enumerate([(-1.35, 0.25), (1.25, 0.25), (-1.35, -0.85), (1.25, -0.85)]):
    box("DeskLeg%d" % i, x, 0.35, z, 0.08, 0.70, 0.08, preset="dark_chrome")

# ---- beige CRT computer (screen glow lights the robot from behind-left) ----
box("CRTMain", -0.78, 1.00, -0.42, 0.54, 0.44, 0.46, preset="beige_plastic")
box("CRTNeck", -0.78, 0.98, -0.10, 0.36, 0.32, 0.26, preset="beige_plastic")
box("CRTBezel", -0.78, 1.02, -0.185, 0.46, 0.36, 0.025, preset="matte", color=[0.36, 0.34, 0.28])
box("CRTScreen", -0.78, 1.03, -0.168, 0.38, 0.29, 0.015, preset="neon", emission_color=[0.30, 0.95, 0.62], emission_strength=5.5)
for k in range(1, 5):   # scanlines
    box("CRTLine%d" % k, -0.78, 0.93 + k * 0.05, -0.158, 0.36, 0.006, 0.004, preset="black_gloss")
box("CRTBadge", -0.78, 0.815, -0.185, 0.07, 0.02, 0.012, preset="chrome")
box("CRTPower", -0.60, 0.818, -0.184, 0.018, 0.018, 0.012, preset="neon", emission_color=[0.3, 1.0, 0.35], emission_strength=10)
box("CRTStand", -0.78, 0.775, -0.40, 0.46, 0.05, 0.42, preset="beige_plastic")
box("Keyboard", -0.78, 0.785, 0.13, 0.48, 0.035, 0.17, preset="beige_plastic")
box("Keys", -0.78, 0.806, 0.125, 0.43, 0.012, 0.125, preset="matte", color=[0.66, 0.63, 0.54])
for k in range(6):
    box("KeyRow%d" % k, -0.78, 0.813, 0.07 + k * 0.021, 0.43, 0.004, 0.006, preset="matte", color=[0.4, 0.38, 0.32])
sph("Mouse", -0.34, 0.775, 0.18, 0.04, 16, 10, preset="beige_plastic")
box("MousePad", -0.34, 0.762, 0.18, 0.26, 0.006, 0.22, preset="glossy_plastic", color=[0.1, 0.5, 0.8])
sph("SpeakerL", -1.28, 0.86, -0.25, 0.09, 16, 10, preset="beige_plastic")
sph("SpeakerR", 0.30, 0.86, -0.62, 0.09, 16, 10, preset="beige_plastic")
cyl("SpeakerDotL", -1.28, 0.86, -0.17, 0.035, 0.02, 12, preset="dark_chrome")
cyl("DeskMug", 0.62, 0.76, -0.52, 0.05, 0.10, 16, preset="glossy_plastic", color=[0.95, 0.45, 0.55])

# ---- the toy robot ----
bot = retro_bot("Tin", 0.08, 0.06, h=0.46, y=0.76, body=(0.82, 0.16, 0.13), accent=(0.96, 0.80, 0.22), metal="brushed_steel",
                eye=(1.0, 0.86, 0.3), arms="wave")
# small stack of VHS tapes + cassettes on the left of the desk
vhs_cols = [[0.05, 0.05, 0.06], [0.85, 0.82, 0.72], [0.1, 0.1, 0.12], [0.75, 0.2, 0.2]]
for k in range(4):
    box("VHS%d" % k, -1.05 + 0.015 * k, 0.775 + k * 0.032, 0.22, 0.20, 0.030, 0.115, ry=-8 + 5 * k,
        preset="plastic", color=vhs_cols[k], roughness=0.4)
    box("VHSLabel%d" % k, -1.05 + 0.015 * k, 0.775 + k * 0.032 + 0.016, 0.22, 0.13, 0.004, 0.07, ry=-8 + 5 * k,
        preset="matte", color=[0.92, 0.9, 0.82])
box("Cassette", -0.92, 0.772, 0.04, 0.10, 0.016, 0.065, ry=22, preset="plastic", color=[0.08, 0.08, 0.1])
box("CassetteLabel", -0.92, 0.781, 0.04, 0.07, 0.003, 0.04, ry=22, preset="neon", emission_color=[1.0, 0.5, 0.7], emission_strength=0.6)

# ---- lava lamp on the right ----
cyl("LavaBase", 0.98, 0.76, -0.30, 0.075, 0.10, 24, preset="chrome")
cyl("LavaGlass", 0.98, 0.86, -0.30, 0.058, 0.30, 24, preset="neon", emission_color=[1.0, 0.22, 0.55], emission_strength=2.6)
for k, (dx, dy, r) in enumerate([(0.0, 0.06, 0.035), (0.02, 0.15, 0.042), (-0.015, 0.24, 0.03)]):
    sph("LavaBlob%d" % k, 0.98 + dx, 0.86 + dy, -0.30, r, 14, 8, preset="neon", emission_color=[1.0, 0.55, 0.25], emission_strength=9)
cyl("LavaCap", 0.98, 1.16, -0.30, 0.045, 0.07, 20, preset="chrome")
box("LavaPlate", 0.98, 0.764, -0.30, 0.20, 0.012, 0.20, preset="glossy_plastic", color=[0.1, 0.1, 0.25])

# ---- night window + posters on the back wall ----
box("WinFrame", 1.85, 1.72, -1.57, 1.15, 1.35, 0.06, preset="glossy_plastic", color=[0.88, 0.86, 0.80])
box("WinSky", 1.85, 1.72, -1.545, 0.98, 1.18, 0.03, preset="neon", emission_color=[0.05, 0.09, 0.25], emission_strength=2.2)
sph("WinMoon", 2.10, 2.02, -1.53, 0.16, 20, 10, preset="neon", emission_color=[0.92, 0.95, 1.0], emission_strength=9)
st = Geo()
for k in range(26):
    sx_, sy_ = 1.42 + R.random() * 0.88, 1.28 + R.random() * 0.95
    st.quad((sx_, sy_, -1.524), (sx_ + 0.022, sy_, -1.524), (sx_ + 0.022, sy_ + 0.022, -1.524), (sx_, sy_ + 0.022, -1.524))
st.flush("WindowStars", preset="neon", emission_color=[1, 1, 1], emission_strength=10)
box("WinBarV", 1.85, 1.72, -1.52, 0.04, 1.2, 0.04, preset="glossy_plastic", color=[0.88, 0.86, 0.80])
box("WinBarH", 1.85, 1.72, -1.52, 1.0, 0.04, 0.04, preset="glossy_plastic", color=[0.88, 0.86, 0.80])
box("CurtainL", 1.22, 1.72, -1.50, 0.22, 1.65, 0.10, preset="matte", color=[0.62, 0.20, 0.36])
box("CurtainR", 2.48, 1.72, -1.50, 0.22, 1.65, 0.10, preset="matte", color=[0.62, 0.20, 0.36])
box("CurtainRod", 1.85, 2.56, -1.50, 1.55, 0.04, 0.04, preset="chrome")
# posters
box("Poster1", -1.75, 1.86, -1.575, 0.78, 1.02, 0.02, preset="glossy_plastic", color=[0.22, 0.10, 0.45])
prim("sphere", "Poster1Sun", t=[-1.75, 1.92, -1.558], s=[1.0, 1.0, 0.05], params={"radius": 0.30, "segments": 24, "rings": 12})
mat("Poster1Sun", preset="neon", emission_color=[1.0, 0.65, 0.15], emission_strength=1.4)
for k in range(4):
    box("Poster1Stripe%d" % k, -1.75, 1.72 - k * 0.07, -1.556, 0.62, 0.035, 0.02, preset="neon", emission_color=[1.0, 0.25, 0.6], emission_strength=1.6)
box("Poster2", -0.72, 2.02, -1.575, 0.62, 0.82, 0.02, preset="glossy_plastic", color=[0.04, 0.05, 0.08])
for k in range(5):
    box("Poster2Grid%d" % k, -0.72, 1.72 + k * 0.11, -1.558, 0.52, 0.022, 0.02, preset="neon", emission_color=[0.15, 0.9, 1.0], emission_strength=1.8)
for k in range(3):
    box("Poster2GridV%d" % k, -0.92 + k * 0.2, 1.98, -1.558, 0.022, 0.62, 0.02, preset="neon", emission_color=[0.15, 0.9, 1.0], emission_strength=1.8)
box("Poster3", 0.20, 1.80, -1.575, 0.58, 0.76, 0.02, preset="glossy_plastic", color=[0.05, 0.45, 0.42])
prim("cone", "Poster3Star", t=[0.20, 1.78, -1.55], r=[0, 0, 0], s=None, params={"radius": 0.2, "height": 0.36, "segments": 5})
mat("Poster3Star", preset="neon", emission_color=[1.0, 0.95, 0.4], emission_strength=1.6)
# shelf with a few cartridges / toys above the monitor
box("Shelf", -0.95, 2.32, -1.45, 1.35, 0.05, 0.28, preset="wood", color=[0.45, 0.3, 0.16])
for i, col in enumerate([[0.85, 0.15, 0.15], [0.15, 0.4, 0.85], [0.9, 0.75, 0.15], [0.2, 0.65, 0.3]]):
    box("Cart%d" % i, -1.42 + i * 0.2, 2.40, -1.44, 0.15, 0.12, 0.05, ry=-12 + i * 3, preset="plastic", color=col, roughness=0.35)
prim("sphere", "GlobeToy", t=[-0.52, 2.46, -1.44], params={"radius": 0.11, "segments": 20, "rings": 10}); mat("GlobeToy", preset="glossy_plastic", color=[0.15, 0.5, 0.8])
# glow stars stuck on the ceiling edge / wall
for k, (x, y) in enumerate([(0.9, 2.5), (1.25, 2.75), (2.55, 2.6), (0.5, 2.85), (-2.4, 2.2), (-2.2, 2.75), (2.85, 1.2)]):
    prim("sphere", "GlowStar%d" % k, t=[x, y, -1.56], s=[1.0, 1.0, 0.08], params={"radius": 0.05, "segments": 10, "rings": 6})
    mat("GlowStar%d" % k, preset="neon", emission_color=[0.55, 1.0, 0.6], emission_strength=4)

# ---- light: warm lamp glow from the left, CRT cyan-green, moonlight blue, lava pink ----
panel("SoftWarm", -2.78, 1.5, 2.05, 1.2, 1.2, rot=(25, 50, 0), color=(1.0, 0.72, 0.42), strength=5.0)
panel("SoftFace", 0.55, 1.45, 3.45, 1.1, 0.9, rot=(90, 0, 0), color=(1.0, 0.85, 0.8), strength=2.6)
light("point", "MoonGlow", translate=[1.85, 1.72, -1.35], intensity=0.7, color=[0.45, 0.6, 1.0], shadow=False)
light("point", "CRTglow", translate=[-0.78, 1.02, -0.05], intensity=0.8, color=[0.35, 1.0, 0.65], shadow=False)
light("point", "LavaGlow", translate=[0.98, 0.98, -0.18], intensity=0.9, color=[1.0, 0.25, 0.55], shadow=False)
world(world_color=[0.10, 0.10, 0.17], background_color=[0.03, 0.03, 0.06])

cam([0.86, 1.14, 2.72], [-0.12, 0.97, -0.85], focal=25)
print(render("13_nineties_bedroom_toy_robot")["seconds"])
