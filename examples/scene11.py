"""Scene 11: POOLROOMS - endless tiled indoor pools, shallow turquoise water, and a chrome diver android wading through."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
new_scene()
mat(FIG, material="Body", preset="chrome")
call("figure_set", name=FIG, ik={"LeftLeg": False, "RightLeg": False})
print(pose_preset("reach").get("errors"))
call("actor_set", name="Body", figure=FIG, translate=[-0.35 * K, 0, -0.9 * K])
call("figure_set", name=FIG, drop_to_floor=True)
# let the pose lean the android slightly into the walk
call("actor_set", name="Body", figure=FIG, rotate=[4, 18, 0])

# ---- floor: small white/aqua tiles + water surface ----
prim("plane", "GroutBase", t=[0, -0.015, -1], params={"width": 40, "depth": 40}, smooth=False); mat("GroutBase", preset="matte", color=[0.16, 0.42, 0.44])
tile_floor("PoolTiles", -8, -10, 8, 6, 0.5, [
    ("TileA", dict(preset="glossy_plastic", color=[0.86, 0.95, 0.93])),
    ("TileB", dict(preset="glossy_plastic", color=[0.62, 0.86, 0.87]))], gap=0.022)
# shallow water sheet over the main basin
box("Water", 0, 0.035, -2.5, 13.0, 0.05, 11.0, preset="glossy_plastic", color=[0.10, 0.52, 0.58], roughness=0.04, reflectivity=0.45)
# subtle caustic-like glowing lines under water
box("WaterGlowA", -1.5, 0.012, -3.0, 9.0, 0.01, 0.05, preset="neon", emission_color=[0.45, 0.95, 0.9], emission_strength=4)
box("WaterGlowB", 1.8, 0.012, -1.0, 0.05, 0.01, 7.5, preset="neon", emission_color=[0.45, 0.95, 0.9], emission_strength=4)

# ---- room shell: back wall with two archways into glowing rooms beyond ----
wall_kw = dict(preset="glossy_plastic", color=[0.90, 0.93, 0.88])
H = 4.4
# back wall segments around two openings at x in (-3.6,-1.4) and (1.4,3.6), openings 2.9 high
for nm, x, w in (("BackL", -6.5, 3.0), ("BackMid", 0.0, 2.8), ("BackR", 6.5, 3.0)):
    box(nm, x, H / 2, -10, w, H, 0.35, **wall_kw)
for nm, x in (("BackTopL", -2.5), ("BackTopR", 2.5)):
    box(nm, x, 2.9 + (H - 2.9) / 2, -10, 2.2, H - 2.9, 0.35, **wall_kw)
# side walls
box("WallL", -8.2, H / 2, -2, 0.35, H, 18, **wall_kw)
box("WallR", 8.2, H / 2, -2, 0.35, H, 18, **wall_kw)
box("WallFront", 0, H / 2, 7.2, 16.8, H, 0.35, **wall_kw)
# accent tile band on the walls
for nm, x, z, sx, sz in (("BandL", -8.0, -2, 0.06, 18), ("BandR", 8.0, -2, 0.06, 18), ("BandBack", 0, -9.8, 16.4, 0.06)):
    box(nm, x, 1.15, z, sx, 0.22, sz, preset="glossy_plastic", color=[0.10, 0.55, 0.62])
    box(nm + "2", x, 1.42, z, sx, 0.07, sz, preset="glossy_plastic", color=[0.85, 0.65, 0.25])
# glowing rooms beyond the archways: bright aqua walls + water continuation
for i, x in enumerate((-2.5, 2.5)):
    box("Beyond%d" % i, x, H / 2, -13.5, 2.2, H, 0.2, preset="emissive", emission_color=[0.72, 0.96, 0.95], emission_strength=3.2)
    box("BeyondFloor%d" % i, x, 0.04, -11.5, 2.2, 0.04, 3.0, preset="glossy_plastic", color=[0.16, 0.58, 0.64], roughness=0.06, reflectivity=0.35)
    box("BeyondFrame%d" % i, x, 1.45, -9.82, 2.2, 0.10, 0.5, preset="glossy_plastic", color=[0.08, 0.45, 0.5])
# tiled pillars
for i, (x, z) in enumerate([(-5.6, -6.0), (5.6, -6.0), (-5.6, 0.8), (5.6, 0.8)]):
    box("Pillar%d" % i, x, H / 2, z, 0.62, H, 0.62, **wall_kw)
    box("PillarBand%d" % i, x, 1.15, z, 0.66, 0.22, 0.66, preset="glossy_plastic", color=[0.10, 0.55, 0.62])
    box("PillarCap%d" % i, x, H - 0.18, z, 0.8, 0.22, 0.8, preset="ceramic", color=[0.94, 0.94, 0.9])
# recessed window / skylight grates on the right wall for light shafts
for i, z in enumerate((-6.5, -3.0, 0.5, 4.0)):
    box("WinFrame%d" % i, 8.0, 3.15, z, 0.10, 1.15, 1.9, preset="ceramic", color=[0.8, 0.85, 0.82])
    box("WinPane%d" % i, 7.94, 3.15, z, 0.06, 0.95, 1.7, preset="emissive", emission_color=[0.75, 1.0, 0.95], emission_strength=5.5)

# ---- ceiling with glowing light panels ----
box("Ceiling", 0, H + 0.12, -2, 17.0, 0.22, 18.0, preset="matte", color=[0.86, 0.9, 0.88])
lp = Geo()
for ix in range(-2, 3):
    for iz in range(-3, 2):
        lp.box(ix * 2.9, H - 0.01, iz * 3.0 - 2.0, 1.5, 0.05, 0.75)
lp.flush("CeilLights", preset="neon", emission_color=[0.85, 1.0, 0.96], emission_strength=7.5)

# ---- props: pool ladder, floating ring, lane rope floats, drain ----
for s in (-0.24, 0.24):
    cyl("LadderPost%d" % (1 if s > 0 else 0), -1.2 + s, 0.0, 1.35, 0.03, 1.25, 14, preset="chrome")
for k in range(3):
    box("LadderRung%d" % k, -1.2, 0.28 + k * 0.32, 1.35, 0.48, 0.035, 0.035, preset="chrome")
tor("FloatRing", 1.55, 0.13, 0.15, 0.48, 0.15, 48, 18, rot=[4, 0, 3], preset="glossy_plastic", color=[1.0, 0.45, 0.62])
tor("FloatRing2", -1.95, 0.11, -3.4, 0.40, 0.13, 48, 18, rot=[-3, 0, 5], preset="glossy_plastic", color=[1.0, 0.86, 0.3])
# lane rope: alternating floats across the far pool
for k in range(14):
    sph("LaneFloat%d" % k, -2.9 + k * 0.42, 0.09, -7.6, 0.085, 14, 8, preset="glossy_plastic",
        color=[[1.0, 0.35, 0.45], [0.95, 0.95, 0.92]][k % 2])
# side bench with folded towels
box("Bench", 4.6, 0.42, 3.6, 2.6, 0.09, 0.7, preset="ceramic", color=[0.92, 0.93, 0.9])
for s in (-1.1, 1.1):
    box("BenchLeg%d" % (1 if s > 0 else 0), 4.6 + s, 0.2, 3.6, 0.08, 0.4, 0.62, preset="chrome")
for k, col in enumerate([[0.95, 0.55, 0.65], [0.35, 0.75, 0.85], [0.95, 0.88, 0.5]]):
    box("Towel%d" % k, 4.0 + k * 0.62, 0.51 + 0.035 * k, 3.6, 0.55, 0.07, 0.42, ry=4 * (k - 1), preset="matte", color=col)

# ---- light panels for crisp reflections on the chrome android ----
side_panels("Soft", y=2.4, z=3.2, dist=4.2, size=4.2, colors=((1.0, 0.95, 1.0), (0.7, 1.0, 0.98)), strength=6.0)
panel("SoftTop", 0, H - 0.3, 2.0, 6, 5, rot=(180, 0, 0), color=(0.85, 1.0, 0.98), strength=3.5)
world(world_color=[0.62, 0.74, 0.74], background_color=[0.62, 0.74, 0.74])

cam([2.9, 1.45, 5.2], [-0.35, 1.05, -1.4], focal=25)
print(render("11_poolrooms_chrome_diver")["seconds"])
