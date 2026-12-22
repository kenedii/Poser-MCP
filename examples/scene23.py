"""Scene 23: VIDEO RENTAL STORE (1997) - walls of colorful VHS spines, neon signs and a CRT-headed clerk bot behind the counter."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from robots import *
R = rmod.Random(23)
new_scene(figure=False)

W2, D2, H2 = 3.95, 4.55, 3.05
# ---- room shell ----
box("Floor", 0, -0.05, 0.4, 2 * W2, 0.10, D2 + 5.4, preset="carpet", color=[0.07, 0.07, 0.17], roughness=0.9)
# checkered carpet tiles (alternating slightly lighter squares)
gt = Geo()
for ix in range(-8, 8):
    for iz in range(-10, 4):
        if (ix + iz) % 2 == 0:
            gt.quad((ix * 0.5, 0.004, 5.6 + iz * 0.5), ((ix + 1) * 0.5, 0.004, 5.6 + iz * 0.5), ((ix + 1) * 0.5, 0.004, 5.6 + (iz + 1) * 0.5), (ix * 0.5, 0.004, 5.6 + (iz + 1) * 0.5))
gt.flush("CarpetTiles", preset="carpet", color=[0.13, 0.10, 0.30], roughness=0.9)
box("WallBack", 0, H2 / 2, -4.62, 2 * W2, H2, 0.14, preset="matte", color=[0.24, 0.20, 0.38])
box("WallL", -W2 - 0.07, H2 / 2, 0.4, 0.14, H2, D2 + 5.4, preset="matte", color=[0.28, 0.20, 0.36])
box("WallR", W2 + 0.07, H2 / 2, 0.4, 0.14, H2, D2 + 5.4, preset="matte", color=[0.28, 0.20, 0.36])
box("Ceiling", 0, H2 + 0.07, 0.4, 2 * W2 + 0.2, 0.14, D2 + 5.4, preset="matte", color=[0.10, 0.10, 0.12])
# ceiling fluorescent panels
gp = Geo()
for iz, z in enumerate((-3.4, -1.9, -0.4, 1.1, 2.6)):
    for ix, x in enumerate((-2.2, 0.0, 2.2)):
        gp.box(x, H2 - 0.03, z, 1.15, 0.05, 0.55)
gp.flush("CeilingLights", preset="neon", emission_color=[0.92, 0.95, 1.0], emission_strength=5.5)

# ---- VHS shelves ----
VHS_COLS = [(0.95, 0.13, 0.18), (1.0, 0.80, 0.14), (0.13, 0.38, 0.88), (0.08, 0.72, 0.72), (0.55, 0.24, 0.84), (1.0, 0.45, 0.10), (0.95, 0.30, 0.62), (0.90, 0.90, 0.86)]
def shelf(name, x, z, rot=0.0, seed=1, w=1.80, h=2.0, d=0.34, nrow=4, skip=()):
    RR = rmod.Random(seed)
    frame = Geo(); tapes = [Geo() for _ in range(8)]
    c, s = math.cos(rot), math.sin(rot)
    def WX(lx, lz): return (x + lx * c - lz * s, z + lx * s + lz * c)
    bx, bz = WX(0, -d / 2 + 0.015); frame.box(bx, h / 2, bz, w, h, 0.03, rot=rot)
    for sx in (-w / 2 + 0.025, w / 2 - 0.025):
        px, pz = WX(sx, 0); frame.box(px, h / 2, pz, 0.05, h, d, rot=rot)
    row_h = (h - 0.12) / nrow
    for k in range(nrow + 1):
        sy = k * row_h
        px, pz = WX(0, 0); frame.box(px, sy + 0.01, pz, w, 0.035, d, rot=rot)
        if k < nrow and k not in skip:
            n = int((w - 0.16) / 0.040)
            lx = -w / 2 + 0.10
            for i in range(n):
                if RR.random() < 0.04: lx += 0.04; continue
                th = RR.choice([0.18, 0.19, 0.20])
                tx, tz = WX(lx, 0.03)
                tapes[RR.randrange(8)].box(tx, sy + 0.0275 + th / 2, tz, 0.035, th, 0.17, rot=rot)
                lx += 0.041 + (0.035 if RR.random() < 0.05 else 0)
    frame.flush(name + "Frame", material="WoodFrame", preset="wood", color=[0.20, 0.13, 0.09], roughness=0.35)
    for i, g in enumerate(tapes):
        if g.f: g.flush("%sTape%d" % (name, i), material="VHS%d" % i, preset="glossy_plastic", color=list(VHS_COLS[i]), roughness=0.28)

# back wall shelves
shelf("BackA", -2.95, -4.28, 0.0, 11)
shelf("BackB", -1.10, -4.28, 0.0, 12)
shelf("BackC", 0.75, -4.28, 0.0, 13)
shelf("BackD", 2.60, -4.28, 0.0, 14, skip=(1,))
# aisle shelves along the left wall (facing into the store, +X)
shelf("LeftA", -3.55, -2.55, math.radians(90), 21)
shelf("LeftB", -3.55, -0.70, math.radians(90), 22)
shelf("LeftC", -3.55, 1.15, math.radians(90), 23)
# right wall shelves beyond the counter
shelf("RightA", 3.55, -2.55, math.radians(-90), 31)
shelf("RightB", 3.55, -0.70, math.radians(-90), 32)
# a free-standing gondola in the middle-left with a yellow "NEW RELEASES" header
shelf("GondolaA", -2.05, -3.25, 0.0, 41, w=1.55, h=1.75, nrow=4)
shelf("GondolaB", -2.05, -3.10, math.pi, 42, w=1.55, h=1.75, nrow=4)

# ---- neon signs on the back wall, above the shelves ----
box("NeonBackboard", -1.45, 2.62, -4.52, 3.5, 0.82, 0.06, preset="black_gloss")
for k, (x, w) in enumerate([(-2.86, 0.36), (-2.42, 0.30), (-1.95, 0.38), (-1.44, 0.34), (-0.95, 0.40), (-0.48, 0.30), (-0.08, 0.36)]):
    box("NeonLetter%d" % k, x, 2.62, -4.47, w, 0.50, 0.05, preset="neon", emission_color=[1.0, 0.18, 0.62] if k % 3 else [0.15, 0.85, 1.0], emission_strength=12)
tor("NeonStar", 1.75, 2.62, -4.47, 0.34, 0.05, 36, 10, rot=[90, 0, 0], preset="neon", emission_color=[1.0, 0.82, 0.2], emission_strength=12)
box("NeonStarBar1", 1.75, 2.62, -4.47, 0.74, 0.06, 0.04, preset="neon", emission_color=[1.0, 0.82, 0.2], emission_strength=12)
box("NeonStarBar2", 1.75, 2.62, -4.47, 0.06, 0.74, 0.04, preset="neon", emission_color=[1.0, 0.82, 0.2], emission_strength=12)
# style header above gondola
box("GondolaHeader", -2.05, 2.16, -3.20, 1.65, 0.36, 0.10, preset="glossy_plastic", color=[0.98, 0.82, 0.15])
for k in range(6):
    box("GondolaGlyph%d" % k, -2.72 + k * 0.27, 2.16, -3.14, 0.17, 0.20, 0.03, preset="black_gloss")

# ---- wooden service counter (right) ----
CX, CZ = 2.30, 1.15
box("CounterBody", CX, 0.52, CZ, 2.55, 1.04, 0.72, preset="wood", color=[0.32, 0.20, 0.12], roughness=0.35)
box("CounterTop", CX, 1.07, CZ, 2.72, 0.07, 0.86, preset="glossy_plastic", color=[0.88, 0.86, 0.80], roughness=0.2)
box("CounterFrontNeon", CX, 0.94, CZ + 0.37, 2.4, 0.055, 0.03, preset="neon", emission_color=[0.15, 0.85, 1.0], emission_strength=9)
box("CounterFrontTrim", CX, 0.45, CZ + 0.372, 2.4, 0.04, 0.02, preset="neon", emission_color=[1.0, 0.20, 0.62], emission_strength=7)
box("CounterPanelA", CX - 0.65, 0.70, CZ + 0.37, 0.75, 0.34, 0.025, preset="glossy_plastic", color=[0.10, 0.10, 0.16])
box("CounterPanelB", CX + 0.65, 0.70, CZ + 0.37, 0.75, 0.34, 0.025, preset="glossy_plastic", color=[0.10, 0.10, 0.16])
box("CounterSide", CX - 1.27, 0.52, CZ, 0.05, 1.04, 0.72, preset="wood", color=[0.24, 0.15, 0.09])
# register CRT + keypad, customer monitor, candy rack, return bin, tapes
box("RegisterBase", CX - 0.85, 1.19, CZ - 0.02, 0.5, 0.16, 0.42, preset="beige_plastic")
box("RegisterScreen", CX - 0.85, 1.43, CZ - 0.08, 0.42, 0.32, 0.34, preset="beige_plastic")
box("RegisterGlow", CX - 0.85, 1.44, CZ + 0.095, 0.34, 0.24, 0.02, preset="neon", emission_color=[0.15, 0.55, 1.0], emission_strength=4.5)
box("RegisterKeypad", CX - 0.85, 1.13, CZ + 0.17, 0.4, 0.06, 0.3, preset="dark_chrome")
# small customer-facing CRT monitor (glowing blue, faces camera)
box("CustMon", CX + 1.05, 1.40, CZ - 0.05, 0.56, 0.46, 0.42, preset="beige_plastic")
box("CustMonBezel", CX + 1.05, 1.41, CZ + 0.165, 0.46, 0.36, 0.02, preset="black_gloss")
box("CustMonScreen", CX + 1.05, 1.41, CZ + 0.178, 0.38, 0.28, 0.012, preset="neon", emission_color=[0.15, 0.42, 0.95], emission_strength=4.5)
box("CustMonBar", CX + 1.05, 1.50, CZ + 0.19, 0.30, 0.04, 0.01, preset="neon", emission_color=[0.4, 0.95, 1.0], emission_strength=8)
box("CustMonBar2", CX + 1.05, 1.41, CZ + 0.19, 0.30, 0.04, 0.01, preset="neon", emission_color=[0.4, 0.95, 1.0], emission_strength=8)
box("CustMonBar3", CX + 1.00, 1.32, CZ + 0.19, 0.20, 0.04, 0.01, preset="neon", emission_color=[1.0, 0.85, 0.3], emission_strength=8)
box("CustMonStand", CX + 1.05, 1.15, CZ - 0.05, 0.34, 0.08, 0.30, preset="beige_plastic")
# return bin with neon label
box("ReturnBin", CX + 0.05, 1.24, CZ + 0.05, 0.42, 0.28, 0.36, preset="glossy_plastic", color=[0.12, 0.30, 0.65], roughness=0.3)
box("ReturnSlot", CX + 0.05, 1.36, CZ + 0.233, 0.30, 0.035, 0.02, preset="black_gloss")
box("ReturnLabel", CX + 0.05, 1.13, CZ + 0.235, 0.30, 0.065, 0.02, preset="neon", emission_color=[0.95, 0.95, 0.9], emission_strength=6)
# stack of returned tapes + one lying flat
for i, (dx, dy, dz, ry, ci) in enumerate([(-0.22, 0.0, 0.0, 4, 0), (0.03, 0.0, 0.02, -7, 2), (0.24, 0.0, -0.01, 12, 4), (-0.08, 0.036, 0.01, -3, 6), (0.1, 0.07, 0.0, 8, 1)]):
    box("RetTape%d" % i, CX - 0.28 + dx, 1.125 + dy, CZ + 0.22 + dz, 0.21, 0.032, 0.125, ry=ry, preset="glossy_plastic", color=list(VHS_COLS[ci]), roughness=0.3)
    box("RetTapeLabel%d" % i, CX - 0.28 + dx, 1.125 + dy + 0.017, CZ + 0.22 + dz, 0.15, 0.004, 0.07, ry=ry, preset="ceramic", color=[0.95, 0.93, 0.86])
box("FlatTape", CX - 0.72, 1.12, CZ + 0.24, 0.20, 0.03, 0.12, ry=18, preset="glossy_plastic", color=list(VHS_COLS[3]), roughness=0.3)
# candy rack on the counter front-left
box("CandyRack", CX - 1.0, 1.22, CZ + 0.22, 0.34, 0.22, 0.22, preset="glossy_plastic", color=[0.9, 0.9, 0.92])
for r in range(2):
    for c in range(4):
        box("Candy%d_%d" % (r, c), CX - 1.125 + c * 0.083, 1.16 + r * 0.105, CZ + 0.33, 0.062, 0.075, 0.03, preset="glossy_plastic",
            color=[[1, 0.3, 0.35], [1, 0.82, 0.2], [0.25, 0.7, 1], [0.4, 0.9, 0.45], [0.85, 0.45, 1], [1, 0.55, 0.15], [0.95, 0.4, 0.7], [0.3, 0.9, 0.9]][r * 4 + c])

# ---- popcorn machine on the counter (glass box, warm glow, red frame) ----
PX, PZ = CX + 1.10, CZ + 0.02
box("PopBase", PX, 1.15, PZ, 0.44, 0.10, 0.40, preset="glossy_plastic", color=[0.82, 0.12, 0.12])
box("PopRoof", PX, 1.72, PZ, 0.46, 0.08, 0.42, preset="glossy_plastic", color=[0.82, 0.12, 0.12])
box("PopRoofGlass", PX, 1.65, PZ, 0.40, 0.08, 0.36, preset="neon", emission_color=[1.0, 0.8, 0.4], emission_strength=5)
for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    box("PopPost%d%d" % (sx, sz), PX + sx * 0.19, 1.42, PZ + sz * 0.17, 0.03, 0.46, 0.03, preset="glossy_plastic", color=[0.82, 0.12, 0.12])
box("PopKernel", PX, 1.30, PZ, 0.34, 0.22, 0.30, preset="matte", color=[1.0, 0.88, 0.55])
box("PopGlow", PX, 1.50, PZ, 0.30, 0.16, 0.26, preset="neon", emission_color=[1.0, 0.85, 0.5], emission_strength=2.2)
box("PopSign", PX, 1.86, PZ, 0.40, 0.14, 0.06, preset="neon", emission_color=[1.0, 0.85, 0.25], emission_strength=9)

# ---- wall TV on right wall showing a bright blue movie (glow on the aisle) ----
box("WallTVFrame", 3.86, 2.25, -1.65, 0.10, 1.0, 1.55, preset="black_gloss")
box("WallTVScreen", 3.79, 2.25, -1.65, 0.03, 0.82, 1.34, preset="neon", emission_color=[0.12, 0.30, 0.85], emission_strength=3.6)
box("WallTVBand", 3.77, 2.42, -1.65, 0.02, 0.22, 1.1, preset="neon", emission_color=[0.85, 0.4, 0.9], emission_strength=5)
box("WallTVText", 3.77, 2.02, -1.65, 0.02, 0.12, 0.7, preset="neon", emission_color=[1.0, 0.85, 0.35], emission_strength=7)

# ---- the clerk bot (CRT head) behind the counter ----
bot = office_bot("Clerk", 2.15, 0.52, h=1.05, y=0.0, body=(0.82, 0.78, 0.62), accent=(1.0, 0.25, 0.65), screen=(0.30, 1.0, 0.85), face="smile", arms="down")
box("ClerkBadge", 2.15 - 0.12, 1.98 + 0.36, 0.52 + 0.155, 0.10, 0.07, 0.02, preset="glossy_plastic", color=[1.0, 0.82, 0.15])
# name tag on counter
box("NameTag", CX - 0.42, 1.09, CZ + 0.36, 0.24, 0.07, 0.03, rx=-20, preset="glossy_plastic", color=[0.95, 0.2, 0.2])
box("NameTagIn", CX - 0.42, 1.092, CZ + 0.378, 0.17, 0.03, 0.01, rx=-20, preset="ceramic", color=[0.95, 0.93, 0.86])

# ---- lights & softboxes ----
panel("SoftFront", 0.3, 1.55, 5.0, 2.4, 1.8, rot=(90, 0, 0), color=(1.0, 0.85, 0.85), strength=2.8)
light("point", "NeonSpill", translate=[-0.8, 2.5, -3.0], intensity=0.9, color=[1.0, 0.35, 0.7], shadow=False)
world(world_color=[0.16, 0.13, 0.24], background_color=[0.02, 0.02, 0.04])
cam([0.55, 1.42, 4.35], [0.25, 1.22, -2.5], focal=24)
print(render("23_video_rental_store")["seconds"])
