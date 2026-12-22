"""Scene 10: LIMINAL MALL - an abandoned 1990s shopping mall atrium at night, a lone chrome orb guard bot hovering by the fountain."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
new_scene(figure=False)

# night sky with moon + stars through the open atrium roof
env_sky("mall_night", top=(0.015, 0.02, 0.08), horizon=(0.12, 0.15, 0.36), bottom=(0.03, 0.03, 0.07),
        sun={"azimuth": 255, "elevation": 34, "color": [0.88, 0.94, 1.0], "size": 4.2, "glow": 0.22}, stars=320, strength=1.45)

# ---- floor: glossy cream/rose checker tiles over a dark grout base ----
prim("plane", "GroutBase", t=[0, -0.012, -4], params={"width": 44, "depth": 44}, smooth=False); mat("GroutBase", preset="black_gloss")
tile_floor("MallFloor", -14, -18, 14, 8, 1.2, [
    ("TileA", dict(preset="glossy_plastic", color=[0.92, 0.89, 0.82])),
    ("TileB", dict(preset="glossy_plastic", color=[0.62, 0.45, 0.42]))], gap=0.03)

# ---- central fountain ----
cyl("FountainBase", 0, 0, -4.5, 2.3, 0.42, 48, preset="ceramic", color=[0.88, 0.84, 0.78])
cyl("FountainLip", 0, 0.42, -4.5, 2.38, 0.10, 48, preset="brushed_steel")
cyl("FountainWater", 0, 0.50, -4.5, 2.10, 0.03, 48, preset="water")
cyl("FountainStem", 0, 0.42, -4.5, 0.32, 0.95, 32, preset="ceramic", color=[0.88, 0.84, 0.78])
cyl("FountainBowl", 0, 1.32, -4.5, 1.05, 0.14, 48, preset="brushed_steel")
cyl("FountainBowlWater", 0, 1.44, -4.5, 0.92, 0.03, 48, preset="water")
cyl("FountainSpire", 0, 1.44, -4.5, 0.14, 0.75, 24, preset="ceramic", color=[0.88, 0.84, 0.78])
cyl("FountainJet", 0, 0.52, -4.5, 0.05, 0.92, 16, preset="neon", emission_color=[0.45, 0.85, 1.0], emission_strength=6)
for k in range(8):   # small arc jets around the bowl
    a = k * math.pi / 4
    cyl("FountainArc%d" % k, math.cos(a) * 1.0, 0.95, -4.5 + math.sin(a) * 1.0, 0.022, 1.0, 12,
        preset="neon", emission_color=[0.45, 0.85, 1.0], emission_strength=5)

# ---- upper balcony ring (left, right, back) + glass rails ----
for nm, x, z, sx, sz in (("BalcL", -8.2, -4.5, 4.2, 24), ("BalcR", 8.2, -4.5, 4.2, 24), ("BalcB", 0, -14.0, 20.5, 4.2)):
    box(nm, x, 4.15, z, sx, 0.30, sz, preset="ceramic", color=[0.86, 0.82, 0.76])
    box(nm + "Trim", x, 3.98, z, sx + 0.06, 0.07, sz + 0.06, preset="neon", emission_color=[1.0, 0.42, 0.75], emission_strength=5)
# glass railings along balcony edges
box("RailL", -6.05, 4.85, -4.5, 0.06, 1.05, 24, preset="clear_plastic")
box("RailR", 6.05, 4.85, -4.5, 0.06, 1.05, 24, preset="clear_plastic")
box("RailB", 0, 4.85, -11.85, 12.1, 1.05, 0.06, preset="clear_plastic")
box("RailLTop", -6.05, 5.40, -4.5, 0.10, 0.08, 24, preset="chrome")
box("RailRTop", 6.05, 5.40, -4.5, 0.10, 0.08, 24, preset="chrome")
box("RailBTop", 0, 5.40, -11.85, 12.1, 0.08, 0.10, preset="chrome")

# ---- ground storefronts with shutters, upper storefronts with neon signs ----
sign_cols = [[1.0, 0.25, 0.7], [0.2, 0.85, 1.0], [1.0, 0.82, 0.25], [0.65, 0.35, 1.0], [0.3, 1.0, 0.6]]
for side, x in ((-1, -11.2), (1, 11.2)):   # x = wall plane; shops face the atrium
    fx = x + side * -1.0   # storefront face offset toward atrium (side=-1 -> +1)
    box("Wall%s" % side, x, 4.5, -5, 0.4, 9.0, 28, preset="matte", color=[0.20, 0.19, 0.22])
    for s in range(-2, 3):
        z = s * 5.0 - 4.5
        # lower shutter
        shut = "Shutter%d_%d" % (side, s)
        box(shut, x - side * 0.25, 1.6, z, 0.12, 3.1, 4.2, preset="brushed_steel", color=[0.55, 0.57, 0.6])
        for r in range(7):   # shutter slats
            box("%s_s%d" % (shut, r), x - side * 0.32, 0.35 + r * 0.42, z, 0.03, 0.05, 4.2, preset="dark_chrome")
        # sign band above shop
        box("Sign%d_%d" % (side, s), x - side * 0.34, 3.75, z, 0.10, 0.62, 3.8, preset="black_gloss")
        col = sign_cols[(s + 2 + (0 if side < 0 else 2)) % len(sign_cols)]
        for b in range(4):   # abstract "letters": 4 glowing blocks
            box("SignL%d_%d_%d" % (side, s, b), x - side * 0.42, 3.75, z - 1.35 + b * 0.9, 0.06, 0.36,
                0.42 + 0.22 * ((b * 7 + s) % 3), preset="neon", emission_color=col, emission_strength=8)
        # warm light spilling from under shutter
        box("Spill%d_%d" % (side, s), x - side * 0.30, 0.06, z, 0.06, 0.10, 4.0, preset="neon",
            emission_color=[1.0, 0.85, 0.55], emission_strength=5)
    # upper level storefronts + signs
    box("WallUp%s" % side, x, 7.0, -5, 0.4, 4.5, 28, preset="matte", color=[0.16, 0.15, 0.19])
    for s in range(-2, 3):
        z = s * 5.0 - 4.5
        box("UpShop%d_%d" % (side, s), x - side * 0.26, 6.4, z, 0.10, 2.7, 4.0, preset="glossy_plastic", color=[0.07, 0.08, 0.12])
        col = sign_cols[(s + 4 + (1 if side < 0 else 3)) % len(sign_cols)]
        box("UpSign%d_%d" % (side, s), x - side * 0.36, 8.35, z, 0.08, 0.55, 3.6, preset="neon", emission_color=col, emission_strength=7)
        # lit shop window panels behind glass
        box("UpWin%d_%d" % (side, s), x - side * 0.33, 6.4, z, 0.05, 1.5, 2.6, preset="emissive",
            emission_color=[0.55, 0.6, 0.85], emission_strength=1.6)
# back wall + big neon arch sign
box("BackWall", 0, 4.5, -16.2, 22.6, 9.2, 0.4, preset="matte", color=[0.18, 0.17, 0.21])
for k in range(7):   # glowing vertical bars as an abstract marquee over the back balcony
    c = sign_cols[k % len(sign_cols)]
    box("Marquee%d" % k, -4.8 + k * 1.6, 6.8, -15.95, 0.55, 1.35 + 0.35 * (k % 2), 0.08, preset="neon",
        emission_color=c, emission_strength=10)
box("MarqueeBack", 0, 6.8, -15.99, 13.5, 2.3, 0.05, preset="black_gloss")

# ---- roof beams + glass skylight strips ----
for k in range(7):
    box("Beam%d" % k, -12.0 + k * 4.0, 9.0, -4.5, 0.22, 0.30, 26, preset="brushed_steel")
for k in range(5):
    box("BeamX%d" % k, 0, 9.15, -15 + k * 5.5, 26, 0.22, 0.18, preset="brushed_steel")

# ---- planters with palms, benches ----
def palm(tag, x, z, h=3.2):
    cyl(tag + "_trunk", x, 0.5, z, 0.11, h, 12, preset="matte", color=[0.36, 0.25, 0.14], bump=0.4)
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        prim("sphere", "%s_leaf%d" % (tag, k), t=[x + math.cos(a) * 0.65, 0.5 + h + 0.05, z + math.sin(a) * 0.65],
             r=[0, -math.degrees(a), 28], s=[1.0, 0.30, 0.62], params={"radius": 0.55, "segments": 16, "rings": 8})
        mat("%s_leaf%d" % (tag, k), preset="glossy_plastic", color=[0.10, 0.42, 0.22])
    prim("sphere", tag + "_crown", t=[x, 0.5 + h + 0.12, z], s=[1.0, 0.6, 1.0], params={"radius": 0.5, "segments": 16, "rings": 8})
    mat(tag + "_crown", preset="glossy_plastic", color=[0.10, 0.42, 0.22])
for i, (x, z) in enumerate([(-4.6, 0.8), (4.6, 0.8), (-4.8, -8.4), (4.8, -8.4)]):
    box("Planter%d" % i, x, 0.26, z, 1.5, 0.52, 1.5, preset="ceramic", color=[0.85, 0.82, 0.76])
    box("Soil%d" % i, x, 0.53, z, 1.25, 0.04, 1.25, preset="matte", color=[0.12, 0.09, 0.07])
    palm("Palm%d" % i, x, z, h=3.0 + 0.25 * (i % 2))
for i, (x, z) in enumerate([(-2.6, 1.6), (2.8, 1.6)]):
    box("BenchSeat%d" % i, x, 0.46, z, 1.7, 0.08, 0.55, preset="glossy_plastic", color=[0.85, 0.42, 0.55])
    for s in (-0.7, 0.7):
        box("BenchLeg%d_%d" % (i, 1 if s > 0 else 0), x + s, 0.22, z, 0.08, 0.44, 0.5, preset="chrome")
    box("BenchBack%d" % i, x, 0.85, z + 0.24, 1.7, 0.45, 0.06, preset="glossy_plastic", color=[0.85, 0.42, 0.55])

# ---- escalator on the right, going up to the balcony ----
ang = math.degrees(math.atan2(4.0, 5.2))
box("Escalator", 5.6, 2.2, -8.4, 1.3, 0.30, 6.8, rx=ang, preset="dark_chrome")
box("EscalatorGlow", 5.6, 2.42, -8.4, 1.1, 0.06, 6.8, rx=ang, preset="neon", emission_color=[0.6, 0.9, 1.0], emission_strength=3)
for s in (-0.7, 0.7):
    box("EscRail%d" % (1 if s > 0 else 0), 5.6 + s, 2.95, -8.4, 0.10, 0.9, 6.8, rx=ang, preset="clear_plastic")
    box("EscHand%d" % (1 if s > 0 else 0), 5.6 + s, 3.42, -8.4, 0.14, 0.10, 6.9, rx=ang, preset="chrome")

# small ceiling downlights under the balconies
dl = Geo()
for k in range(8):
    dl.sphere(-6.3, 3.9, -10 + k * 2.0, 0.07, 8, 5)
    dl.sphere(6.3, 3.9, -10 + k * 2.0, 0.07, 8, 5)
dl.flush("Downlights", preset="neon", emission_color=[1.0, 0.86, 0.62], emission_strength=12)

# ---- the guard robot: floating chrome orb with pink halo, hovering in front of the fountain ----
bot = orb_bot("GuardOrb", 0.55, 1.58, 0.55, r=0.42, body_preset="chrome", eye=(0.2, 1.0, 1.0), accent=(1.0, 0.25, 0.72))
# a soft hover glow pool on the floor under it
prim("sphere", "HoverGlow", t=[0.55, 0.03, 0.55], s=[1.0, 0.06, 1.0], params={"radius": 0.65, "segments": 24, "rings": 8})
mat("HoverGlow", preset="neon", emission_color=[0.3, 0.9, 1.0], emission_strength=2.5)

# ---- lighting panels for reflections ----
panel("SoftTop", 0, 8.4, 3.0, 10, 8, rot=(180, 0, 0), color=(0.55, 0.65, 1.0), strength=3.2)
side_panels("Soft", y=3.0, z=4.2, dist=5.5, size=5.0, colors=((1.0, 0.5, 0.8), (0.45, 0.8, 1.0)), strength=4.5)

cam([1.05, 1.5, 6.3], [0.15, 1.75, -4.5], focal=23)
print(render("10_liminal_mall_atrium_robot")["seconds"])
