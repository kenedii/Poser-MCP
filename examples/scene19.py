"""Scene 19: 2000s LIVING ROOM - a robo-pup sits on the rug in front of a glowing CRT TV, game console and controller at paw."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
new_scene(figure=False)

# ---- room ----
box("WallBack", 0, 1.5, -3.7, 9.0, 3.0, 0.14, preset="matte", color=[0.78, 0.69, 0.55])
box("Baseboard", 0, 0.08, -3.61, 9.0, 0.16, 0.06, preset="wood", color=[0.35, 0.23, 0.13])
box("WallLeft", -4.3, 1.5, 0.2, 0.14, 3.0, 8.0, preset="matte", color=[0.72, 0.64, 0.5])
box("Floor", 0, -0.04, 0, 9.0, 0.08, 8.0, preset="wood", color=[0.46, 0.30, 0.16], roughness=0.35, reflectivity=0.15)
box("Ceiling", 0, 3.05, 0, 9.0, 0.12, 8.0, preset="matte", color=[0.86, 0.83, 0.76])
# rug with border
box("RugBorder", 0.1, 0.006, 0.4, 4.0, 0.012, 2.9, preset="carpet", color=[0.78, 0.70, 0.52], roughness=0.92)
box("Rug", 0.1, 0.014, 0.4, 3.6, 0.012, 2.5, preset="carpet", color=[0.16, 0.32, 0.38], roughness=0.92)

# ---- CRT TV on a wooden stand (the main light source) ----
box("TVStand", -0.95, 0.24, -2.55, 1.7, 0.48, 0.6, preset="wood", color=[0.33, 0.21, 0.11])
box("TVStandTop", -0.95, 0.50, -2.55, 1.8, 0.05, 0.66, preset="wood", color=[0.42, 0.28, 0.14])
for i, (x, z) in enumerate([(-1.7, -2.32), (-0.2, -2.32), (-1.7, -2.8), (-0.2, -2.8)]):
    box("StandLeg%d" % i, x, 0.11, z, 0.08, 0.22, 0.08, preset="dark_chrome")
box("TVBody", -0.95, 0.93, -2.52, 1.12, 0.82, 0.62, preset="plastic", color=[0.12, 0.12, 0.14], roughness=0.35)
box("TVBezel", -1.05, 0.96, -2.20, 0.86, 0.62, 0.02, preset="black_gloss")
box("TVShelf", -0.42, 0.93, -2.20, 0.22, 0.62, 0.02, preset="dark_chrome")
for k in range(5):   # speaker grille lines
    box("TVSpeaker%d" % k, -0.42, 0.68 + k * 0.05, -2.185, 0.16, 0.018, 0.012, preset="black_gloss")
box("TVKnobA", -0.42, 1.10, -2.18, 0.06, 0.06, 0.025, preset="brushed_steel")
box("TVKnobB", -0.42, 1.26, -2.18, 0.04, 0.04, 0.025, preset="brushed_steel")
box("TVLed", -0.42, 0.56, -2.18, 0.035, 0.02, 0.02, preset="neon", emission_color=[1.0, 0.2, 0.2], emission_strength=10)
# TV screen: bright blue game scene with blocky shapes + scanlines
box("TVScreen", -1.05, 0.96, -2.185, 0.80, 0.56, 0.012, preset="neon", emission_color=[0.10, 0.28, 0.85], emission_strength=5.0)
box("TVSky", -1.05, 1.12, -2.175, 0.80, 0.22, 0.008, preset="neon", emission_color=[0.75, 0.42, 1.0], emission_strength=5.0)
box("TVGround", -1.05, 0.80, -2.175, 0.80, 0.13, 0.008, preset="neon", emission_color=[0.2, 0.9, 0.55], emission_strength=4.5)
for k, (x, y, col) in enumerate([(-1.28, 1.02, [1.0, 0.85, 0.2]), (-1.05, 0.98, [0.2, 0.95, 1.0]), (-0.86, 1.04, [1.0, 0.3, 0.5]), (-1.2, 0.9, [1.0, 0.55, 0.15])]):
    box("TVSprite%d" % k, x, y, -2.168, 0.09, 0.09, 0.006, preset="neon", emission_color=col, emission_strength=9)
for k in range(3):
    box("TVScan%d" % k, -1.05, 0.78 + k * 0.18, -2.16, 0.80, 0.012, 0.004, preset="black_gloss")
# antenna rabbit ears
for s in (-1, 1):
    cyl("Antenna%d" % (1 if s > 0 else 0), -0.95 + s * 0.1, 1.34, -2.52, 0.008, 0.42, 8, rz=-s * 26, preset="chrome")
cyl("AntennaBase", -0.95, 1.32, -2.52, 0.07, 0.05, 16, preset="dark_chrome")

# ---- game console + controller + games on the rug / under TV ----
box("Console", 0.35, 0.045, 1.55, 0.36, 0.075, 0.26, ry=-16, preset="glossy_plastic", color=[0.10, 0.10, 0.12])
box("ConsoleTop", 0.35, 0.086, 1.55, 0.26, 0.01, 0.18, ry=-16, preset="glossy_plastic", color=[0.20, 0.20, 0.24])
sph("ConsoleLed", 0.35 + 0.15, 0.07, 1.55 + 0.04, 0.016, 12, 6, preset="neon", emission_color=[0.2, 0.55, 1.0], emission_strength=14)
box("Controller", 0.05, 0.045, 1.12, 0.24, 0.045, 0.12, ry=24, preset="glossy_plastic", color=[0.12, 0.12, 0.15])
for s in (-1, 1):
    box("Grip%d" % (1 if s > 0 else 0), 0.05 + s * 0.10 * math.cos(math.radians(24)) - 0.02, 0.05, 1.12 + 0.06 * s + 0.03, 0.06, 0.05, 0.13, ry=24 + s * 22, preset="glossy_plastic", color=[0.12, 0.12, 0.15])
for k, (dx, dz) in enumerate([(-0.04, 0.0), (0.03, -0.02), (0.03, 0.02)]):
    sph("CtrlBtn%d" % k, 0.07 + dx, 0.072, 1.10 + dz, 0.014, 10, 6, preset="neon", emission_color=[[1, 0.3, 0.3], [0.3, 1, 0.4], [0.3, 0.5, 1]][k], emission_strength=8)
for i, col in enumerate([[0.85, 0.15, 0.2], [0.15, 0.4, 0.8], [0.9, 0.8, 0.2]]):
    box("GameCase%d" % i, 0.78, 0.03 + i * 0.026, 1.35, 0.14, 0.025, 0.19, ry=8 - i * 14, preset="plastic", color=col)
# tennis ball for the pup
sph("Ball", 0.52, 0.055, 0.52, 0.055, 20, 10, preset="matte", color=[0.85, 0.95, 0.15])
box("BallSeam", 0.52, 0.055, 0.52, 0.112, 0.008, 0.02, preset="ceramic", color=[0.95, 0.95, 0.9])

# ---- couch in the back right, floor lamp, plant, wall art, window ----
CB = dict(preset="carpet", color=[0.30, 0.42, 0.34], roughness=0.9)
box("CouchBase", 2.35, 0.28, -2.85, 2.4, 0.44, 1.0, **CB)
box("CouchBack", 2.35, 0.82, -3.28, 2.4, 0.66, 0.26, **CB)
box("CouchArmL", 1.12, 0.56, -2.85, 0.26, 0.58, 1.0, **CB)
box("CouchArmR", 3.58, 0.56, -2.85, 0.26, 0.58, 1.0, **CB)
for i, x in enumerate((1.7, 2.35, 3.0)):
    box("CouchCushion%d" % i, x, 0.56, -2.80, 0.62, 0.14, 0.82, preset="carpet", color=[0.36, 0.48, 0.39], roughness=0.9)
    box("CouchPillow%d" % i, x + 0.03 * (i - 1), 0.94, -3.06, 0.42, 0.38, 0.14, rx=-16, preset="matte", color=[[0.85, 0.55, 0.25], [0.75, 0.32, 0.35], [0.85, 0.78, 0.5]][i])
# floor lamp (left rear)
cyl("LampBase", -2.85, 0.0, -2.5, 0.22, 0.05, 24, preset="dark_chrome")
cyl("LampPole", -2.85, 0.05, -2.5, 0.025, 1.55, 12, preset="brushed_steel")
cyl("LampShade", -2.85, 1.56, -2.5, 0.30, 0.36, 28, r_top=0.20, preset="neon", emission_color=[1.0, 0.78, 0.45], emission_strength=5.5)
# potted plant (right foreground corner)
cyl("Pot", 3.85, 0.0, 0.4, 0.26, 0.44, 24, r_top=0.32, preset="ceramic", color=[0.72, 0.38, 0.28])
for k in range(6):
    a = k * 1.05
    prim("sphere", "Leaf%d" % k, t=[3.85 + math.cos(a) * 0.22, 0.95 + 0.16 * (k % 3), 0.4 + math.sin(a) * 0.22],
         r=[0, -math.degrees(a), 24 + 8 * (k % 2)], s=[0.55, 1.0, 0.32], params={"radius": 0.4, "segments": 14, "rings": 8})
    mat("Leaf%d" % k, preset="matte", color=[0.14 + 0.02 * (k % 2), 0.42, 0.2])
# framed pictures on the back wall
for i, (x, y, w, h, col, col2) in enumerate([(-2.5, 2.05, 0.7, 0.9, [0.10, 0.12, 0.18], [0.95, 0.55, 0.2]), (0.4, 2.1, 0.9, 0.7, [0.55, 0.20, 0.25], [0.95, 0.85, 0.6]), (1.55, 2.2, 0.5, 0.65, [0.15, 0.35, 0.45], [0.9, 0.9, 0.85])]):
    box("Frame%d" % i, x, y, -3.61, w + 0.1, h + 0.1, 0.04, preset="wood", color=[0.22, 0.14, 0.08])
    box("Art%d" % i, x, y, -3.585, w, h, 0.02, preset="matte", color=col)
    box("ArtShape%d" % i, x, y, -3.57, w * 0.5, h * 0.4, 0.012, preset="matte", color=col2)
# evening window on the left wall
box("WinFrame", -4.22, 1.75, -1.1, 0.06, 1.45, 1.55, preset="glossy_plastic", color=[0.86, 0.84, 0.78])
box("WinPane", -4.18, 1.75, -1.1, 0.03, 1.25, 1.35, preset="neon", emission_color=[0.22, 0.20, 0.48], emission_strength=2.0)
sph("WinMoon", -4.16, 2.15, -0.85, 0.13, 16, 8, preset="neon", emission_color=[0.95, 0.95, 1.0], emission_strength=8)
box("WinBarV", -4.15, 1.75, -1.1, 0.04, 1.28, 0.045, preset="glossy_plastic", color=[0.86, 0.84, 0.78])

# ---- the robot dog ----
dog = robo_dog("Pup", -0.02, 0.42, h=0.40, body=(0.93, 0.94, 0.96), accent=(0.10, 0.55, 1.0), metal="chrome", eye=(0.2, 1.0, 1.0))

# ---- light: TV glow + lamp + fill panels ----
light("point", "TVGlow", translate=[-1.05, 1.0, -1.2], intensity=1.2, color=[0.35, 0.55, 1.0], shadow=False)
light("point", "LampGlow", translate=[-2.85, 1.72, -2.2], intensity=1.1, color=[1.0, 0.72, 0.4], shadow=False)
panel("FillFront", 0.4, 1.2, 3.7, 2.2, 1.2, rot=(90, 0, 0), color=(1.0, 0.86, 0.72), strength=2.6)
panel("TvRim", 1.5, 1.1, 2.55, 1.2, 0.8, rot=(90, 0, 0), color=(0.45, 0.65, 1.0), strength=3.4)
world(world_color=[0.20, 0.17, 0.15], background_color=[0.06, 0.05, 0.06])
cam([0.42, 0.62, 3.05], [-0.02, 0.42, 0.40], focal=27)
print(render("19_robot_dog_living_room")["seconds"])
