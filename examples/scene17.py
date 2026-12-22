"""Scene 17: HOTEL CORRIDOR - an endless golden hotel hallway at night; a chrome bellhop android pushes a brass luggage cart."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat(FIG, material="Body", preset="gold")
call("figure_set", name=FIG, ik={"LeftLeg": False, "RightLeg": False})
print(pose_preset("stand").get("errors"))
pose({"Right Shoulder": {"Up-Down": 35, "Back-Front": 55}, "Right Forearm": {"Bend": 30},
      "Left Shoulder": {"Down-Up": -35, "Front-Back": -55}, "Left Forearm": {"Bend": -30},
      "Chest": {"Bend": 6}, "Head": {"Bend": 2, "Twist": -6},
      "Left Thigh": {"Bend": -8}, "Right Thigh": {"Bend": 6}, "Left Shin": {"Bend": 10}})
call("figure_set", name=FIG, drop_to_floor=True)
call("actor_set", name="Body", figure=FIG, translate=[0.0 * K, 0, 0.75 * K])

# ---- corridor shell: x -1.75..1.75, z -22..6, height 2.75 ----
WALLU = dict(preset="matte", color=[0.72, 0.58, 0.30])
WAIN = dict(preset="wood", color=[0.24, 0.14, 0.08])
box("FloorBase", 0, -0.03, -8, 3.9, 0.06, 30, preset="carpet", color=[0.42, 0.06, 0.08], roughness=0.95)
# busy hotel-carpet pattern: gold diamonds + dark medallions
carpet = Geo()
for iz in range(-11, 4):
    for ix in range(-2, 3):
        cx = ix * 0.72 + (0.36 if iz % 2 else 0.0); cz = iz * 0.72
        b = len(carpet.v)
        carpet.v += [[cx, 0.007, cz + 0.26], [cx + 0.26, 0.007, cz], [cx, 0.007, cz - 0.26], [cx - 0.26, 0.007, cz]]
        carpet.f.append([b, b + 1, b + 2, b + 3]); carpet.fm.append(0)
carpet.flush_multi("CarpetPattern", [("PatA", dict(preset="glossy_plastic", color=[0.70, 0.50, 0.18])), ("PatB", dict(preset="carpet", color=[0.24, 0.03, 0.06]))])
for nm, x in (("WallL", -1.82), ("WallR", 1.82)):
    box(nm + "Up", x, 2.02, -8, 0.12, 1.55, 30, **WALLU)
    box(nm + "Wain", x, 0.62, -8, 0.16, 1.24, 30, **WAIN)
    box(nm + "Rail", x - (0.04 if x < 0 else -0.04), 1.26, -8, 0.10, 0.08, 30, preset="gold")
    box(nm + "Skirt", x - (0.04 if x < 0 else -0.04), 0.06, -8, 0.10, 0.12, 30, preset="wood", color=[0.16, 0.09, 0.05])
    # wall sconces + door frames along the corridor
    for k in range(10):
        z = 2.6 - k * 2.3
        sx = x - (0.12 if x < 0 else -0.12)   # toward corridor centre
        # sconce between doors
        sph("%s_SconceGlow%d" % (nm, k), sx, 1.98, z + 1.15, 0.075, 16, 8, preset="neon", emission_color=[1.0, 0.72, 0.38], emission_strength=14)
        box("%s_SconcePlate%d" % (nm, k), sx, 1.98, z + 1.15, 0.03, 0.26, 0.14, preset="gold")
        # door
        dz = z
        box("%s_DoorFrame%d" % (nm, k), sx, 1.08, dz, 0.08, 2.16, 1.08, preset="wood", color=[0.20, 0.12, 0.06])
        box("%s_Door%d" % (nm, k), sx - (0.035 if x < 0 else -0.035), 1.04, dz, 0.05, 2.0, 0.86, preset="wood", color=[0.34, 0.20, 0.10])
        box("%s_DoorInset%d" % (nm, k), sx - (0.065 if x < 0 else -0.065), 1.28, dz, 0.02, 0.85, 0.58, preset="glossy_plastic", color=[0.26, 0.15, 0.08])
        box("%s_DoorPlate%d" % (nm, k), sx - (0.07 if x < 0 else -0.07), 1.72, dz, 0.015, 0.13, 0.22, preset="gold")
        sph("%s_DoorKnob%d" % (nm, k), sx - (0.09 if x < 0 else -0.09), 1.0, dz + 0.32, 0.04, 14, 8, preset="gold")
# one door on the left stands ajar with warm light leaking out
box("DoorAjar", -1.55, 1.04, 2.6 - 7 * 2.3 + 0.0, 0.05, 2.0, 0.86, ry=-26, preset="wood", color=[0.34, 0.20, 0.10])
box("DoorAjarGlow", -1.72, 1.0, 2.6 - 7 * 2.3, 0.03, 1.8, 0.6, preset="neon", emission_color=[1.0, 0.65, 0.3], emission_strength=3.5)

# ceiling with repeating beams + recessed warm downlights
box("Ceiling", 0, 2.83, -8, 3.7, 0.14, 30, preset="matte", color=[0.62, 0.52, 0.36])
dl = Geo()
for k in range(13):
    z = 3.2 - k * 2.0
    box("CeilBeam%d" % k, 0, 2.72, z, 3.6, 0.10, 0.16, preset="wood", color=[0.22, 0.13, 0.07])
    dl.box(0, 2.745, z - 1.0, 0.24, 0.02, 0.24)
dl.flush("Downlights", preset="neon", emission_color=[1.0, 0.74, 0.42], emission_strength=13)

# far end: elevator doors + glowing floor indicator + window light from a turn
box("EndWall", 0, 1.4, -22.2, 3.9, 2.9, 0.14, preset="matte", color=[0.60, 0.47, 0.26])
box("ElevFrame", 0, 1.15, -22.1, 1.8, 2.3, 0.10, preset="gold")
box("ElevL", -0.42, 1.12, -22.02, 0.78, 2.15, 0.08, preset="brushed_steel", color=[0.7, 0.62, 0.42])
box("ElevR", 0.42, 1.12, -22.02, 0.78, 2.15, 0.08, preset="brushed_steel", color=[0.7, 0.62, 0.42])
box("ElevSeam", 0, 1.12, -21.97, 0.03, 2.15, 0.02, preset="black_gloss")
box("ElevGap", 0, 1.12, -21.98, 0.5, 2.0, 0.02, preset="neon", emission_color=[1.0, 0.7, 0.35], emission_strength=1.6)
box("ElevIndicator", 0, 2.48, -22.08, 0.5, 0.16, 0.05, preset="neon", emission_color=[1.0, 0.55, 0.2], emission_strength=9)
# potted plant + side table with telephone at the far end
box("ConsoleTable", -1.25, 0.78, -20.9, 0.9, 0.06, 0.36, preset="wood", color=[0.25, 0.14, 0.07])
for s in (-0.36, 0.36):
    box("ConsoleLeg%d" % (1 if s > 0 else 0), -1.25 + s, 0.39, -20.9, 0.05, 0.76, 0.3, preset="gold")
box("Phone", -1.35, 0.87, -20.9, 0.2, 0.1, 0.16, preset="black_gloss")
box("PhoneHandset", -1.35, 0.95, -20.9, 0.22, 0.035, 0.05, preset="black_gloss")
sph("Vase", -0.95, 0.92, -20.9, 0.11, 18, 10, preset="ceramic", color=[0.25, 0.55, 0.6])
for k in range(4):
    a = k * 1.6 + 0.4
    prim("sphere", "VaseFlower%d" % k, t=[-0.95 + math.cos(a) * 0.1, 1.13 + 0.05 * (k % 2), -20.9 + math.sin(a) * 0.1], s=[0.6, 0.6, 0.6], params={"radius": 0.09, "segments": 12, "rings": 6})
    mat("VaseFlower%d" % k, preset="glossy_plastic", color=[1.0, 0.35, 0.55])

# ---- brass luggage cart in front of the android ----
CX, CZ = 0.05, 1.75
box("CartBase", CX, 0.24, CZ, 1.05, 0.07, 0.62, preset="gold")
for sx_ in (-0.48, 0.48):
    for sz_ in (-0.26, 0.26):
        cyl("CartPost_%d_%d" % (1 if sx_ > 0 else 0, 1 if sz_ > 0 else 0), CX + sx_, 0.27, CZ + sz_, 0.022, 0.95, 12, preset="gold")
box("CartTopRail", CX, 1.23, CZ, 1.08, 0.045, 0.66, preset="gold")
box("CartFrontRail", CX, 1.23, CZ + 0.30, 1.08, 0.045, 0.05, preset="gold")
box("CartHandle", CX, 1.08, CZ - 0.33, 1.0, 0.06, 0.06, preset="gold")
# wheels (axis along X)
for sx_ in (-0.56, 0.56):
    for sz_ in (-0.24, 0.24):
        cyl("CartWheel_%d_%d" % (1 if sx_ > 0 else 0, 1 if sz_ > 0 else 0), CX + sx_ - 0.03, 0.17, CZ + sz_, 0.17, 0.06, 28, rz=90, preset="rubber")
        cyl("CartHub_%d_%d" % (1 if sx_ > 0 else 0, 1 if sz_ > 0 else 0), CX + sx_ - 0.035, 0.17, CZ + sz_, 0.06, 0.07, 16, rz=90, preset="gold")
# luggage: two suitcases, garment bag, hat box
box("Suitcase1", CX - 0.20, 0.56, CZ, 0.62, 0.46, 0.36, preset="glossy_plastic", color=[0.55, 0.18, 0.14])
box("Suitcase1Strap", CX - 0.20, 0.56, CZ, 0.66, 0.05, 0.38, preset="wood", color=[0.25, 0.14, 0.08])
box("Suitcase2", CX - 0.16, 0.98, CZ, 0.52, 0.34, 0.30, preset="glossy_plastic", color=[0.12, 0.30, 0.45])
box("Suitcase2Strap", CX - 0.16, 0.98, CZ, 0.56, 0.04, 0.32, preset="gold")
box("Suitcase2Sticker", CX - 0.16, 1.02, CZ + 0.155, 0.14, 0.10, 0.01, ry=8, preset="ceramic", color=[0.95, 0.9, 0.78])
box("GarmentBag", CX + 0.30, 0.86, CZ, 0.10, 0.90, 0.42, preset="matte", color=[0.10, 0.10, 0.12])
cyl("HatBox", CX + 0.30, 0.28, CZ, 0.19, 0.22, 28, preset="glossy_plastic", color=[0.85, 0.65, 0.3])
tor("HatBoxRibbon", CX + 0.30, 0.39, CZ, 0.19, 0.018, 28, 8, preset="glossy_plastic", color=[0.55, 0.1, 0.15])

# ---- warm light panels for chrome/gold reflections ----
panel("SoftL", -1.30, 1.75, 5.2, 0.8, 1.5, rot=(90, 35, 0), color=(1.0, 0.75, 0.45), strength=4.0)
panel("SoftR", 1.30, 1.75, 5.2, 0.8, 1.5, rot=(90, -35, 0), color=(1.0, 0.6, 0.35), strength=3.5)
panel("SoftFront", 0.2, 1.55, 5.6, 1.4, 1.2, rot=(90, 0, 0), color=(1.0, 0.85, 0.7), strength=3.5)
light("point", "HallLight1", translate=[0.0, 2.5, 2.6], intensity=2.2, color=[1.0, 0.74, 0.44], shadow=True)
light("point", "HallLight2", translate=[0.0, 2.5, -2.4], intensity=2.0, color=[1.0, 0.74, 0.44], shadow=False)
light("point", "HallLight3", translate=[0.0, 2.5, -8.0], intensity=2.2, color=[1.0, 0.72, 0.42], shadow=False)
light("point", "HallLight4", translate=[0.0, 2.5, -13.5], intensity=2.4, color=[1.0, 0.72, 0.42], shadow=False)
light("point", "HallLight5", translate=[0.0, 2.4, -18.5], intensity=2.4, color=[1.0, 0.7, 0.4], shadow=False)
light("point", "AjarSpill", translate=[-1.45, 1.1, -13.4], intensity=1.6, color=[1.0, 0.65, 0.3], shadow=False)
world(world_color=[0.34, 0.24, 0.14], background_color=[0.02, 0.015, 0.01])
cam([0.42, 1.22, 4.6], [0.02, 1.14, -6.0], focal=25)
print(render("17_hotel_hallway_bellhop")["seconds"])
