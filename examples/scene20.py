"""Scene 20: DESERT HIGHWAY GAS STATION AT 2AM - a lonely neon-lit 1990s filling station, a CRT-headed clerk bot and a pickup truck."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(20)
new_scene(figure=False)

env_sky("gas_night", top=(0.008, 0.012, 0.05), horizon=(0.09, 0.11, 0.26), bottom=(0.03, 0.025, 0.03),
        sun={"azimuth": 300, "elevation": 30, "color": [0.86, 0.92, 1.0], "size": 3.2, "glow": 0.22}, stars=520, strength=0.95)

# ---- desert + asphalt forecourt ----
box("Desert", 0, -0.16, -20, 260, 0.1, 220, preset="matte", color=[0.26, 0.21, 0.16], roughness=0.9, bump=0.2)
box("Asphalt", 0.6, -0.05, -3, 30, 0.1, 26, preset="matte", color=[0.055, 0.055, 0.065], roughness=0.75, reflectivity=0.12)
box("Highway", -2, -0.06, -28, 160, 0.1, 9, preset="matte", color=[0.05, 0.05, 0.06], roughness=0.8)
for k in range(11):
    box("LaneDash%d" % k, -70 + k * 14, -0.005, -28, 4.5, 0.01, 0.22, preset="glossy_plastic", color=[0.8, 0.72, 0.3])
# low desert scrub silhouettes
scrub = Geo()
for k in range(40):
    x = R.uniform(-45, 45); z = R.uniform(-42, 6)
    if abs(x - 0.6) < 14 and -18 < z < 8: continue
    scrub.sphere(x, 0.15, z, R.uniform(0.25, 0.7), 7, 4)
scrub.flush("Scrub", preset="matte", color=[0.12, 0.13, 0.10], roughness=0.95)

# ---- canopy + columns + lights ----
box("CanopyRoof", 0.4, 4.62, -4.4, 12.5, 0.42, 8.6, preset="glossy_plastic", color=[0.88, 0.88, 0.86], roughness=0.3)
box("CanopyFascia", 0.4, 4.36, -0.05, 12.7, 0.26, 0.14, preset="glossy_plastic", color=[0.86, 0.16, 0.12])
box("CanopyFasciaL", -5.85, 4.36, -4.4, 0.14, 0.26, 8.7, preset="glossy_plastic", color=[0.86, 0.16, 0.12])
box("CanopyFasciaR", 6.65, 4.36, -4.4, 0.14, 0.26, 8.7, preset="glossy_plastic", color=[0.86, 0.16, 0.12])
box("CanopyGlow", 0.4, 4.36, -0.0, 12.3, 0.10, 0.08, preset="neon", emission_color=[0.75, 0.95, 1.0], emission_strength=10)
cistern = Geo()
for ix in (-3.6, 0.4, 4.4):
    for iz in (-7.8, -4.4, -1.0):
        cistern.box(ix, 4.30, iz, 1.7, 0.08, 1.1)
cistern.flush("CanopyLights", preset="neon", emission_color=[0.82, 0.96, 1.0], emission_strength=10)
for i, (x, z) in enumerate([(-4.6, -7.5), (5.4, -7.5), (-4.6, -1.3), (5.4, -1.3)]):
    cyl("CanopyCol%d" % i, x, 0.0, z, 0.20, 4.42, 24, preset="chrome")
    box("CanopyColBase%d" % i, x, 0.14, z, 0.58, 0.28, 0.58, preset="dark_chrome")
    box("CanopyColStripe%d" % i, x, 3.3, z, 0.44, 0.16, 0.44, preset="glossy_plastic", color=[0.86, 0.16, 0.12])

# ---- fuel pumps on islands ----
def pump(name, x, z, accent=[0.86, 0.16, 0.12]):
    box(name + "_island", x, 0.09, z, 0.85, 0.18, 2.4, preset="ceramic", color=[0.82, 0.8, 0.74])
    for s in (-0.9, 0.9):
        box("%s_boll%d" % (name, 1 if s > 0 else 0), x, 0.36, z + s, 0.12, 0.72, 0.12, preset="glossy_plastic", color=[0.95, 0.82, 0.15])
    box(name + "_body", x, 1.08, z, 0.70, 1.72, 0.56, preset="glossy_plastic", color=[0.90, 0.90, 0.87], roughness=0.25)
    box(name + "_cap", x, 2.02, z, 0.74, 0.18, 0.60, preset="glossy_plastic", color=accent)
    box(name + "_band", x, 1.30, z, 0.72, 0.16, 0.58, preset="glossy_plastic", color=accent)
    box(name + "_display", x, 1.64, z + 0.288, 0.46, 0.36, 0.03, preset="black_gloss")
    box(name + "_lcd", x, 1.64, z + 0.305, 0.36, 0.20, 0.012, preset="neon", emission_color=[0.3, 1.0, 0.5], emission_strength=6)
    box(name + "_keypad", x, 1.36, z + 0.30, 0.30, 0.07, 0.02, preset="brushed_steel")
    for s in (-1, 1):
        tor("%s_holster%d" % (name, 1 if s > 0 else 0), x + s * 0.36, 1.05, z, 0.10, 0.028, 20, 8, rot=[0, 0, 90], preset="black_gloss")
        box("%s_nozzle%d" % (name, 1 if s > 0 else 0), x + s * 0.40, 0.95, z + 0.04, 0.07, 0.26, 0.09, preset="dark_chrome")
        cyl("%s_hose%d" % (name, 1 if s > 0 else 0), x + s * 0.39, 1.1, z - 0.05, 0.022, 0.45, 8, preset="rubber")
pump("PumpL", -2.2, -4.4)
pump("PumpR", 2.9, -4.4)

# ---- shop building at the back ----
box("ShopBody", 0.9, 1.75, -11.4, 11.0, 3.5, 5.2, preset="matte", color=[0.80, 0.78, 0.70])
box("ShopRoof", 0.9, 3.56, -11.4, 11.5, 0.22, 5.7, preset="glossy_plastic", color=[0.75, 0.15, 0.12])
box("ShopBand", 0.9, 3.0, -8.76, 11.0, 0.5, 0.08, preset="neon", emission_color=[0.25, 0.85, 1.0], emission_strength=0.0,
    material=None) if False else None
# storefront windows (warm interior light) + door
for i, x in enumerate([-2.9, -0.9, 1.3, 3.9]):
    box("ShopWinFrame%d" % i, x, 1.55, -8.74, 1.72, 1.9, 0.10, preset="dark_chrome")
    box("ShopWin%d" % i, x, 1.55, -8.67, 1.55, 1.72, 0.03, preset="neon", emission_color=[1.0, 0.82, 0.5], emission_strength=2.8)
    for k in range(3):   # shelves silhouettes inside the windows
        box("ShopShelf%d_%d" % (i, k), x, 1.05 + k * 0.42, -8.645, 1.45, 0.04, 0.02, preset="dark_chrome")
    for k in range(5):
        box("ShopItem%d_%d" % (i, k), x - 0.55 + k * 0.27, 1.17 + 0.42 * (k % 3), -8.63, 0.14, 0.2, 0.02, preset="glossy_plastic",
            color=[[1.0, 0.35, 0.3], [0.35, 0.7, 1.0], [1.0, 0.85, 0.3], [0.5, 0.9, 0.5]][(i + k) % 4])
box("ShopDoorFrame", 2.6, 1.36, -8.72, 1.05, 2.3, 0.12, preset="dark_chrome")
box("ShopDoorGlass", 2.6, 1.4, -8.64, 0.82, 1.95, 0.03, preset="neon", emission_color=[1.0, 0.85, 0.55], emission_strength=3.2)
box("ShopDoorBar", 2.6, 1.15, -8.61, 0.62, 0.07, 0.04, preset="chrome")
box("OpenSign", 2.6, 2.72, -8.62, 0.95, 0.28, 0.04, preset="neon", emission_color=[1.0, 0.25, 0.3], emission_strength=12)
box("OpenSignBox", 2.6, 2.72, -8.66, 1.08, 0.38, 0.04, preset="black_gloss")
# ice merchandiser + vending machine outside the shop
box("IceBox", 5.3, 0.62, -8.2, 0.85, 1.24, 0.72, preset="glossy_plastic", color=[0.15, 0.45, 0.85], roughness=0.3)
box("IceLabel", 5.3, 1.0, -7.82, 0.6, 0.3, 0.02, preset="neon", emission_color=[0.85, 0.95, 1.0], emission_strength=7)
box("Vend", -4.4, 1.0, -8.3, 0.85, 2.0, 0.62, preset="glossy_plastic", color=[0.55, 0.12, 0.14])
box("VendWin", -4.4, 1.28, -7.975, 0.64, 1.05, 0.03, preset="neon", emission_color=[1.0, 0.85, 0.6], emission_strength=3.5)
for r in range(3):
    for c in range(4):
        box("VendItem%d_%d" % (r, c), -4.63 + c * 0.155, 0.96 + r * 0.30, -7.955, 0.12, 0.2, 0.02, preset="glossy_plastic",
            color=[[0.95, 0.3, 0.3], [0.3, 0.7, 0.95], [1.0, 0.85, 0.3], [0.6, 0.9, 0.4]][(r + c) % 4])
box("VendLed", -4.4, 1.05, -7.955, 0.5, 0.05, 0.02, preset="neon", emission_color=[0.3, 1.0, 0.4], emission_strength=8)

# ---- tall roadside pole sign ----
SX, SZ = -7.6, 1.2
cyl("PoleShaft", SX, 0.0, SZ, 0.16, 6.2, 20, preset="brushed_steel")
box("PoleSign", SX, 6.9, SZ, 2.3, 2.7, 0.3, preset="glossy_plastic", color=[0.92, 0.9, 0.84])
box("PoleTop", SX, 8.35, SZ, 2.44, 0.24, 0.34, preset="neon", emission_color=[1.0, 0.2, 0.2], emission_strength=9)
for k, (y, col, w) in enumerate([(7.6, [1.0, 0.85, 0.2], 1.5), (6.9, [1.0, 0.3, 0.25], 1.7), (6.2, [0.3, 0.9, 1.0], 1.3)]):
    box("PoleText%d" % k, SX, y, SZ + 0.16, w, 0.42, 0.05, preset="neon", emission_color=col, emission_strength=9)
box("PolePlate", SX, 5.35, SZ + 0.14, 1.3, 0.5, 0.06, preset="black_gloss")
box("PolePlateText", SX, 5.35, SZ + 0.18, 1.0, 0.28, 0.04, preset="neon", emission_color=[1.0, 0.7, 0.2], emission_strength=8)

# ---- pickup truck parked on the right ----
TX, TZ = 6.9, -5.2
box("TruckBed", TX, 0.82, TZ - 0.55, 1.85, 0.55, 1.9, preset="car_paint", color=[0.42, 0.08, 0.08], roughness=0.15)
box("TruckCab", TX, 1.02, TZ + 0.75, 1.78, 0.80, 1.35, preset="car_paint", color=[0.42, 0.08, 0.08], roughness=0.15)
box("TruckRoof", TX, 1.44, TZ + 0.72, 1.62, 0.10, 1.15, preset="glossy_plastic", color=[0.9, 0.88, 0.82])
box("TruckWindshield", TX, 1.15, TZ + 1.42, 1.5, 0.5, 0.05, rx=-18, preset="glossy_plastic", color=[0.05, 0.07, 0.1], roughness=0.03, reflectivity=0.8)
for s in (-0.9, -0.5):
    box("TruckSideWin%d" % (1 if s > -0.7 else 0), TX + s - 0.0, 1.18, TZ + 0.75, 0.05, 0.44, 1.05, preset="glossy_plastic", color=[0.05, 0.07, 0.1], roughness=0.03, reflectivity=0.8)
box("TruckBumper", TX, 0.58, TZ + 1.52, 1.9, 0.16, 0.14, preset="chrome")
box("TruckGrille", TX, 0.86, TZ + 1.50, 1.1, 0.30, 0.06, preset="dark_chrome")
for s in (-0.72, 0.72):
    box("TruckHeadlight%d" % (1 if s > 0 else 0), TX + s, 0.88, TZ + 1.50, 0.26, 0.18, 0.06, preset="neon", emission_color=[1.0, 0.95, 0.75], emission_strength=12)
    box("TruckTail%d" % (1 if s > 0 else 0), TX + s, 0.86, TZ - 1.52, 0.24, 0.18, 0.06, preset="neon", emission_color=[1.0, 0.15, 0.1], emission_strength=10)
for s in (-0.94, 0.94):
    for wz in (TZ + 0.95, TZ - 1.0):
        cyl("TruckWheel_%d_%d" % (1 if s > 0 else 0, 1 if wz > TZ else 0), TX + s - 0.14, 0.38, wz, 0.38, 0.28, 28, rz=90, preset="rubber")
        cyl("TruckHub_%d_%d" % (1 if s > 0 else 0, 1 if wz > TZ else 0), TX + s * 1.15 - 0.02, 0.38, wz, 0.15, 0.30, 20, rz=90, preset="chrome")
# a single gas pump / air-water tower
cyl("AirWater", 3.9, 0.0, -7.6, 0.09, 1.9, 16, preset="brushed_steel")
box("AirWaterHead", 3.9, 2.0, -7.6, 0.5, 0.42, 0.34, preset="glossy_plastic", color=[0.2, 0.5, 0.85])

# ---- the clerk bot, holding a mug, standing by the shop door ----
bot = office_bot("Clerk", 0.55, -6.45, h=1.0, body=(0.80, 0.77, 0.64), accent=(0.10, 0.55, 0.92), screen=(0.45, 1.0, 0.85), face="smile", arms="hold")
cyl("ClerkMug", 0.55 + 0.285, 0.80 + 0.035, -6.45 + 0.37, 0.055, 0.11, 20, preset="ceramic", color=[0.95, 0.93, 0.88])

# ---- reflection / fill panels ----
side_panels("Soft", y=1.8, z=1.8, dist=4.2, size=3.2, colors=((1.0, 0.5, 0.35), (0.45, 0.8, 1.0)), strength=4.0)
light("point", "ShopSpill", translate=[0.6, 1.6, -7.4], intensity=0.9, color=[1.0, 0.8, 0.52], shadow=False)
call("camera_set", name="Main Camera", far=9000 * K)
cam([1.9, 1.18, 3.9], [-0.35, 1.45, -6.2], focal=22)
print(render("20_gas_station_night")["seconds"])
