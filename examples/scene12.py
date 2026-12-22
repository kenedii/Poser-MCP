"""Scene 12: BACKROOMS - endless damp yellow office corridors under buzzing fluorescent panels; a CRT-headed clerk bot wanders with a mug."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
new_scene(figure=False)

# ---- damp mono-yellow carpet + fluorescent world ----
box("Carpet", 0, -0.05, -6, 44, 0.10, 44, preset="carpet", color=[0.60, 0.52, 0.29], roughness=0.92)
world(world_color=[0.80, 0.72, 0.45], background_color=[0.06, 0.06, 0.05])

WALL = dict(preset="matte", color=[0.80, 0.70, 0.33])
TRIM = dict(preset="matte", color=[0.58, 0.48, 0.20])
H = 2.72
WT = 0.16
def wall_x(x, z0, z1, h=H, y=None):
    """Wall running along Z at fixed x."""
    L = abs(z1 - z0); zc = (z0 + z1) / 2
    box("W_x%.1f_z%.1f" % (x, zc), x, (y if y is not None else h / 2), zc, WT, h, L, **WALL)
    box("T_x%.1f_z%.1f" % (x, zc), x, 0.95, zc, WT + 0.03, 0.09, L, **TRIM)
def wall_z(z, x0, x1, h=H, y=None):
    L = abs(x1 - x0); xc = (x0 + x1) / 2
    box("W_z%.1f_x%.1f" % (z, xc), xc, (y if y is not None else h / 2), z, L, h, WT, **WALL)
    box("T_z%.1f_x%.1f" % (z, xc), xc, 0.95, z, L, 0.09, WT + 0.03, **TRIM)

# central corridor: walls at x = +-1.7 from z = 6 to z = -16 with doorway gaps
for x in (-1.7, 1.7):
    segs = [(5.2, 2.6), (0.6, -2.2), (-5.4, -8.2), (-11.4, -16.0)]
    for a, b in segs:
        wall_x(x, a, b)
    for z in (2.6, 0.6, -2.2, -5.4, -8.2, -11.4):   # door lintels over gaps
        wall_x(x, z + 0.05, z - 0.05, h=0.55, y=H - 0.275)
        box("DoorFrame_%s_%.1f" % (x, z), x, 1.25, z, WT + 0.06, 2.5, 0.08, preset="dark_chrome") if False else None
# cross corridors / room dividers
for z in (-2.2, -8.2):
    for x0, x1 in ((-8.5, -4.2), (-2.6, -1.7), (1.7, 2.6), (4.2, 8.5)):
        wall_z(z, x0, x1)
    for x in (-4.2, -2.6, 2.6, 4.2):
        wall_z(z + 0.0, x - 0.75, x + 0.75, h=0.55, y=H - 0.275)
# outer room walls
wall_x(-6.2, 6, -16)
wall_x(6.2, 6, -16)
wall_z(5.8, -6.2, 6.2)
wall_z(-16.0, -6.2, 6.2)
# pilasters along the corridor
for z in (4.0, 1.6, -1.0, -3.8, -6.8, -9.8, -12.8):
    for x in (-1.55, 1.55):
        box("Pilaster_%s_%.1f" % (x, z), x, H / 2, z, 0.20, H, 0.30, preset="matte", color=[0.74, 0.64, 0.29])

# ---- drop ceiling with fluorescent panels ----
box("CeilingBig", 0, H + 0.10, -6, 26, 0.16, 26, preset="matte", color=[0.74, 0.71, 0.58])
grid = Geo(); lights = Geo()
for ix in range(-4, 5):
    for iz in range(-7, 4):
        x = ix * 1.4; z = iz * 1.4 - 1.5
        if abs(x) > 6.4 or z > 6.0:
            continue
        if ix % 2 == 0 and iz % 2 == 0:
            lights.box(x, H - 0.02, z, 1.1, 0.05, 0.55)
        else:
            grid.box(x, H - 0.03, z, 1.36, 0.04, 0.05)
lights.flush("FluoPanels", preset="neon", emission_color=[1.0, 0.95, 0.72], emission_strength=11)
grid.flush("CeilGrid", preset="brushed_steel")

# ---- set dressing: side room desk with beige CRT, filing cabinet, boxes, ceiling stains, exit sign ----
box("SideDesk", -4.3, 0.74, -0.6, 1.7, 0.06, 0.8, preset="wood", color=[0.5, 0.36, 0.2])
for s in (-0.75, 0.75):
    box("SideDeskLeg%d" % (1 if s > 0 else 0), -4.3 + s, 0.36, -0.6, 0.06, 0.72, 0.7, preset="brushed_steel")
box("SideCRT", -4.45, 0.98, -0.6, 0.46, 0.40, 0.44, preset="beige_plastic")
box("SideCRTBack", -4.45, 0.96, -0.24, 0.30, 0.28, 0.28, preset="beige_plastic")
box("SideScreen", -4.45, 0.99, -0.845, 0.36, 0.28, 0.02, preset="neon", emission_color=[0.25, 0.95, 0.5], emission_strength=5)
box("SideKeys", -4.45, 0.79, -0.98, 0.42, 0.025, 0.15, preset="beige_plastic")
box("Cabinet", -5.6, 0.65, -3.4, 0.55, 1.3, 0.62, preset="brushed_steel", color=[0.55, 0.55, 0.5])
for k in range(3):
    box("CabDrawer%d" % k, -5.6, 0.25 + k * 0.4, -3.07, 0.45, 0.34, 0.03, preset="matte", color=[0.48, 0.48, 0.44])
    box("CabHandle%d" % k, -5.6, 0.34 + k * 0.4, -3.04, 0.16, 0.025, 0.03, preset="chrome")
for i, (x, z, s, ry) in enumerate([(3.2, -0.4, 0.5, 12), (3.8, -0.7, 0.42, -20), (3.3, -0.9, 0.36, 34), (4.6, -4.2, 0.55, 8), (-4.0, -6.4, 0.5, 20)]):
    box("Box%d" % i, x, 0.02 + s / 2, z, s, s, s * 0.9, ry=ry, preset="matte", color=[0.62, 0.5, 0.3])
    box("BoxTape%d" % i, x, 0.02 + s + 0.004, z, s * 1.02, 0.012, s * 0.2, ry=ry, preset="matte", color=[0.78, 0.68, 0.44])
# toppled office chair in the corridor side
box("ChairSeat", 3.0, 0.52, -5.4, 0.5, 0.09, 0.5, ry=25, preset="matte", color=[0.20, 0.22, 0.26])
box("ChairBack", 3.0, 0.85, -5.62, 0.48, 0.55, 0.07, ry=25, preset="matte", color=[0.20, 0.22, 0.26])
cyl("ChairPost", 3.0, 0.08, -5.4, 0.04, 0.42, 16, preset="chrome")
for k in range(5):
    a = k * 2 * math.pi / 5
    box("ChairLeg%d" % k, 3.0 + math.cos(a) * 0.24, 0.05, -5.4 + math.sin(a) * 0.24, 0.46, 0.04, 0.05, ry=math.degrees(a), preset="dark_chrome")
# exit sign at the far end + dangling ceiling tile
box("ExitSign", 0, 2.35, -15.8, 0.62, 0.24, 0.06, preset="neon", emission_color=[0.25, 1.0, 0.45], emission_strength=14)
box("ExitBox", 0, 2.35, -15.86, 0.72, 0.32, 0.08, preset="black_gloss")
box("DangleTile", 0.9, H - 0.10, -4.6, 1.1, 0.03, 0.55, rx=22, rz=-12, preset="matte", color=[0.74, 0.71, 0.58])
box("WallDoor", 1.62, 1.05, -3.8, 0.08, 2.1, 0.85, preset="wood", color=[0.36, 0.27, 0.17])
sph("DoorKnob", 1.56, 1.0, -3.55, 0.035, 14, 8, preset="gold")

# ---- the robot: CRT-headed clerk bot walking the corridor with a mug ----
bot = office_bot("Clerk", 0.10, -0.6, h=1.0, body=(0.80, 0.76, 0.62), accent=(0.10, 0.55, 0.92), screen=(0.45, 1.0, 0.85),
                 face="smile", arms="hold")
cyl("Mug", 0.10 + 0.285, 0.80 + 0.035, -0.6 + 0.37, 0.055, 0.11, 20, preset="ceramic", color=[0.95, 0.93, 0.88])
tor("MugHandle", 0.10 + 0.285 + 0.07, 0.80 + 0.09, -0.6 + 0.37, 0.04, 0.012, 20, 8, rot=[90, 0, 0], preset="ceramic", color=[0.95, 0.93, 0.88])
# trailing cable from the bot
for k in range(5):
    sph("Trail%d" % k, 0.10 - 0.01 * k, 0.02, -0.95 - k * 0.25, 0.025, 10, 6, preset="rubber")

# camera softbox behind the viewer for gentle fill
panel("FillBack", 0.5, 1.8, 5.2, 3.5, 2.6, rot=(90, 0, 0), color=(1.0, 0.94, 0.75), strength=2.4)
cam([0.62, 1.42, 4.9], [0.02, 1.10, -2.4], focal=25)
print(render("12_backrooms_office_bot")["seconds"])
