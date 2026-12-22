"""Procedural robot builders for Poser example scenes (meters, floor at y=0, robot faces +Z).

Every builder takes a unique name prefix `p` and world position (x, z) and returns a dict with useful anchor
points (e.g. `eye` = world position of the robot's eye/head) for cameras and lights.
"""
import math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import prim, box, cyl, sph, tor, mat


def retro_bot(p, x, z, h=0.9, y=0.0, body=(0.82, 0.15, 0.12), accent=(0.95, 0.78, 0.15), metal="brushed_steel",
              eye=(1.0, 0.85, 0.3), arms="down", body_preset="glossy_plastic", antenna=True):
    """Classic tin-toy robot: box torso, box head, antenna, claw hands.  arms: down | up | wave | forward."""
    s = h / 0.9
    body_kw = dict(preset=body_preset, color=list(body))
    acc_kw = dict(preset="glossy_plastic", color=list(accent))
    # feet + legs + pelvis
    for side in (-1, 1):
        box("%s_foot%d" % (p, side), x + side * 0.11 * s, y + 0.045 * s, z + 0.02 * s, 0.15 * s, 0.09 * s, 0.26 * s, preset="rubber")
        cyl("%s_leg%d" % (p, side), x + side * 0.11 * s, y + 0.09 * s, z, 0.038 * s, 0.13 * s, 16, preset=metal)
    box(p + "_pelvis", x, y + 0.235 * s, z, 0.28 * s, 0.07 * s, 0.17 * s, preset="dark_chrome")
    # torso
    box(p + "_torso", x, y + 0.45 * s, z, 0.38 * s, 0.36 * s, 0.25 * s, **body_kw)
    box(p + "_waistband", x, y + 0.285 * s, z, 0.40 * s, 0.03 * s, 0.27 * s, preset=metal)
    box(p + "_chestpanel", x, y + 0.46 * s, z + 0.125 * s, 0.25 * s, 0.17 * s, 0.02 * s, preset="dark_chrome")
    for k, (dx, col) in enumerate([(-0.075, accent), (0.0, eye), (0.075, [1.0, 0.25, 0.2])]):
        box("%s_btn%d" % (p, k), x + dx * s, y + 0.515 * s, z + 0.14 * s, 0.045 * s, 0.035 * s, 0.015 * s,
            preset="neon", emission_color=list(col), emission_strength=10)
    for k in range(3):
        box("%s_speaker%d" % (p, k), x, y + (0.44 - k * 0.028) * s, z + 0.137 * s, 0.14 * s, 0.012 * s, 0.01 * s, preset="black_gloss")
    # neck + head
    cyl(p + "_neck", x, y + 0.63 * s, z, 0.04 * s, 0.05 * s, 16, preset=metal)
    box(p + "_head", x, y + 0.755 * s, z, 0.25 * s, 0.21 * s, 0.23 * s, **body_kw)
    box(p + "_faceplate", x, y + 0.765 * s, z + 0.115 * s, 0.19 * s, 0.09 * s, 0.02 * s, preset="black_gloss")
    for side in (-1, 1):
        sph("%s_eye%d" % (p, side), x + side * 0.048 * s, y + 0.772 * s, z + 0.132 * s, 0.026 * s, 16, 8,
            preset="neon", emission_color=list(eye), emission_strength=12)
        sph("%s_ear%d" % (p, side), x + side * 0.13 * s, y + 0.755 * s, z, 0.04 * s, 16, 8, preset=metal)
    box(p + "_mouth", x, y + 0.714 * s, z + 0.122 * s, 0.09 * s, 0.018 * s, 0.012 * s,
        preset="neon", emission_color=list(eye), emission_strength=6)
    top = y + 0.86 * s
    if antenna:
        cyl(p + "_antenna", x, y + 0.86 * s, z, 0.01 * s, 0.11 * s, 10, preset=metal)
        sph(p + "_antip", x, y + 0.985 * s, z, 0.03 * s, 16, 8, preset="neon", emission_color=[1, 0.25, 0.2], emission_strength=10)
        top = y + 1.02 * s
    # arms
    for side in (-1, 1):
        sx = side * 0.225 * s
        sph("%s_shoulder%d" % (p, side), x + side * 0.215 * s, y + 0.565 * s, z, 0.055 * s, 20, 10, preset=metal)
        up = (arms == "up") or (arms == "wave" and side == 1)
        if up:
            cyl("%s_uarm%d" % (p, side), x + sx, y + 0.565 * s, z, 0.032 * s, 0.16 * s, 16, preset=metal)
            sph("%s_elbow%d" % (p, side), x + sx, y + 0.725 * s, z, 0.042 * s, 16, 8, preset=metal)
            cyl("%s_farm%d" % (p, side), x + sx, y + 0.725 * s, z, 0.035 * s, 0.15 * s, 16, preset=metal)
            sph("%s_wrist%d" % (p, side), x + sx, y + 0.88 * s, z, 0.045 * s, 16, 8, preset=metal)
            for cs in (-1, 1):
                box("%s_claw%d_%d" % (p, side, cs), x + sx + cs * 0.03 * s, y + 0.935 * s, z, 0.022 * s, 0.085 * s, 0.035 * s, **acc_kw)
            top = max(top, y + 0.99 * s)
        elif arms == "forward":
            cyl("%s_uarm%d" % (p, side), x + side * 0.225 * s, y + 0.545 * s, z + 0.02 * s, 0.032 * s, 0.03 * s, 16, preset=metal)
            cyl("%s_farm%d" % (p, side), x + side * 0.225 * s, y + 0.545 * s, z + 0.02 * s, 0.035 * s, 0.24 * s, 16, rx=90, preset=metal)
            sph("%s_wrist%d" % (p, side), x + side * 0.225 * s, y + 0.545 * s, z + 0.27 * s, 0.045 * s, 16, 8, preset=metal)
            for cs in (-1, 1):
                box("%s_claw%d_%d" % (p, side, cs), x + side * 0.225 * s, y + 0.545 * s + cs * 0.03 * s, z + 0.31 * s, 0.035 * s, 0.022 * s, 0.08 * s, **acc_kw)
        else:
            cyl("%s_uarm%d" % (p, side), x + sx, y + 0.40 * s, z, 0.032 * s, 0.16 * s, 16, preset=metal)
            sph("%s_elbow%d" % (p, side), x + sx, y + 0.40 * s, z, 0.042 * s, 16, 8, preset=metal)
            cyl("%s_farm%d" % (p, side), x + sx, y + 0.25 * s, z + 0.035 * s, 0.035 * s, 0.15 * s, 16, preset=metal)
            sph("%s_wrist%d" % (p, side), x + sx, y + 0.25 * s, z + 0.035 * s, 0.045 * s, 16, 8, preset=metal)
            for cs in (-1, 1):
                box("%s_claw%d_%d" % (p, side, cs), x + sx + cs * 0.03 * s, y + 0.19 * s, z + 0.055 * s, 0.022 * s, 0.085 * s, 0.035 * s, **acc_kw)
    return {"name": p, "eye": [x, y + 0.77 * s, z + 0.14 * s], "top": top, "height": h * 1.12}


def astro_bot(p, x, z, h=0.9, y=0.0, body=(0.86, 0.88, 0.92), accent=(0.12, 0.35, 0.85), metal="aluminum",
              eye=(0.2, 0.9, 1.0), body_preset="glossy_plastic"):
    """Dome-headed cylindrical utility droid (astromech style): skirt, barrel body, dome + single eye, two side legs."""
    s = h / 0.9
    body_kw = dict(preset=body_preset, color=list(body))
    acc_kw = dict(preset="glossy_plastic", color=list(accent))
    cyl(p + "_skirt", x, y, z, 0.30 * s, 0.10 * s, 48, preset="brushed_steel")
    cyl(p + "_body", x, y + 0.10 * s, z, 0.26 * s, 0.62 * s, 48, **body_kw)
    prim("dome", p + "_dome", t=[x, y + 0.72 * s, z], params={"radius": 0.26 * s, "height": 0.21 * s, "segments": 48, "rings": 12})
    mat(p + "_dome", preset=metal)
    tor(p + "_collar", x, y + 0.722 * s, z, 0.263 * s, 0.016 * s, 48, 10, preset="dark_chrome")
    # front panels + status lights
    box(p + "_panelA", x, y + 0.57 * s, z + 0.24 * s, 0.17 * s, 0.15 * s, 0.05 * s, **acc_kw)
    box(p + "_panelB", x, y + 0.37 * s, z + 0.245 * s, 0.12 * s, 0.06 * s, 0.04 * s, preset="dark_chrome")
    for k, (dx, col) in enumerate([(-0.06, [1, 0.2, 0.2]), (0.0, [1, 0.8, 0.2]), (0.06, [0.2, 1, 0.4])]):
        box("%s_light%d" % (p, k), x + dx * s, y + 0.285 * s, z + 0.252 * s, 0.032 * s, 0.026 * s, 0.02 * s,
            preset="neon", emission_color=col, emission_strength=9)
    box(p + "_slot", x, y + 0.19 * s, z + 0.255 * s, 0.14 * s, 0.022 * s, 0.02 * s, preset="black_gloss")
    # eye
    sph(p + "_eye_ring", x, y + 0.82 * s, z + 0.205 * s, 0.062 * s, 24, 12, preset="black_gloss")
    sph(p + "_eye", x, y + 0.82 * s, z + 0.24 * s, 0.032 * s, 20, 10, preset="neon", emission_color=list(eye), emission_strength=12)
    # legs
    for side in (-1, 1):
        box("%s_leg%d" % (p, side), x + side * 0.305 * s, y + 0.31 * s, z - 0.01 * s, 0.085 * s, 0.50 * s, 0.22 * s, **acc_kw)
        sph("%s_shoulder%d" % (p, side), x + side * 0.312 * s, y + 0.57 * s, z, 0.07 * s, 20, 10, preset=metal)
        box("%s_foot%d" % (p, side), x + side * 0.305 * s, y + 0.06 * s, z + 0.02 * s, 0.115 * s, 0.12 * s, 0.34 * s, preset="brushed_steel")
        box("%s_trim%d" % (p, side), x + side * 0.305 * s, y + 0.40 * s, z + 0.02 * s, 0.10 * s, 0.05 * s, 0.24 * s, preset="dark_chrome")
    if True:
        cyl(p + "_scope", x + 0.10 * s, y + 0.90 * s, z - 0.03 * s, 0.018 * s, 0.10 * s, 10, preset=metal)
        sph(p + "_scope_tip", x + 0.10 * s, y + 1.0 * s, z - 0.03 * s, 0.025 * s, 12, 6, preset="neon", emission_color=[1, 0.3, 0.2], emission_strength=8)
    return {"name": p, "eye": [x, y + 0.82 * s, z + 0.27 * s], "top": y + 1.0 * s, "height": h * 1.06}


def robo_dog(p, x, z, h=0.38, y=0.0, body=(0.92, 0.93, 0.95), accent=(0.1, 0.55, 1.0), metal="chrome",
             eye=(0.2, 1.0, 1.0)):
    """Small AIBO-style robot dog, four legs, ear fins, antenna tail, glowing eyes."""
    s = h / 0.38
    body_kw = dict(preset="glossy_plastic", color=list(body))
    acc_kw = dict(preset="glossy_plastic", color=list(accent))
    box(p + "_body", x, y + 0.235 * s, z - 0.02 * s, 0.15 * s, 0.115 * s, 0.32 * s, **body_kw)
    box(p + "_belly", x, y + 0.182 * s, z - 0.02 * s, 0.12 * s, 0.03 * s, 0.24 * s, **acc_kw)
    box(p + "_back", x, y + 0.30 * s, z - 0.03 * s, 0.09 * s, 0.025 * s, 0.18 * s, preset=metal)
    box(p + "_neck", x, y + 0.315 * s, z + 0.135 * s, 0.075 * s, 0.09 * s, 0.08 * s, preset=metal)
    box(p + "_head", x, y + 0.385 * s, z + 0.20 * s, 0.155 * s, 0.115 * s, 0.145 * s, **body_kw)
    box(p + "_muzzle", x, y + 0.35 * s, z + 0.285 * s, 0.085 * s, 0.05 * s, 0.06 * s, preset=metal)
    sph(p + "_nose", x, y + 0.36 * s, z + 0.32 * s, 0.018 * s, 12, 6, preset="black_gloss")
    for side in (-1, 1):
        sph("%s_eye%d" % (p, side), x + side * 0.045 * s, y + 0.40 * s, z + 0.272 * s, 0.019 * s, 16, 8,
            preset="neon", emission_color=list(eye), emission_strength=12)
        box("%s_ear%d" % (p, side), x + side * 0.068 * s, y + 0.468 * s, z + 0.16 * s, 0.026 * s, 0.09 * s, 0.055 * s, **acc_kw)
    cyl(p + "_tail", x, y + 0.28 * s, z - 0.19 * s, 0.011 * s, 0.10 * s, 10, preset=metal)
    sph(p + "_tail_tip", x, y + 0.385 * s, z - 0.19 * s, 0.022 * s, 12, 6, preset="neon", emission_color=list(accent), emission_strength=10)
    for side in (-1, 1):
        for fz in (0.105, -0.145):
            tag = "%d_%d" % (side, 0 if fz > 0 else 1)
            sph("%s_hip%s" % (p, tag), x + side * 0.085 * s, y + 0.225 * s, z + fz * s, 0.036 * s, 16, 8, preset=metal)
            box("%s_upper%s" % (p, tag), x + side * 0.095 * s, y + 0.145 * s, z + fz * s, 0.036 * s, 0.13 * s, 0.045 * s, **body_kw)
            box("%s_paw%s" % (p, tag), x + side * 0.095 * s, y + 0.03 * s, z + fz * s + 0.01 * s, 0.055 * s, 0.06 * s, 0.085 * s, preset="rubber")
    return {"name": p, "eye": [x, y + 0.40 * s, z + 0.28 * s], "top": y + 0.50 * s, "height": h * 1.3}


def orb_bot(p, x, y, z, r=0.26, body_preset="chrome", color=None, eye=(0.25, 1.0, 1.0), accent=(1.0, 0.3, 0.75),
            pods=True, visor=True, halo=True):
    """Floating sphere robot: chrome ball, dark visor band, glowing eye, tilted halo ring, two thruster pods."""
    bkw = {"preset": body_preset}
    if color is not None: bkw["color"] = list(color)
    sph(p + "_body", x, y, z, r, 48, 24, **bkw)
    tor(p + "_belt", x, y, z, r * 1.03, r * 0.075, 48, 14, preset="dark_chrome")
    if halo:
        tor(p + "_halo", x, y, z, r * 1.32, r * 0.03, 64, 10, rot=[24, 0, 18], preset="neon", emission_color=list(accent), emission_strength=14)
    if visor:
        box(p + "_visor", x, y + r * 0.04, z + r * 0.84, r * 1.04, r * 0.30, r * 0.24, preset="black_gloss")
    sph(p + "_eye", x, y + r * 0.02, z + r * 0.88, r * 0.19, 24, 12, preset="neon", emission_color=list(eye), emission_strength=16)
    cyl(p + "_antenna", x, y + r * 0.97, z, r * 0.03, r * 0.34, 10, preset="brushed_steel")
    sph(p + "_antip", x, y + r * 1.33, z, r * 0.06, 14, 8, preset="neon", emission_color=list(accent), emission_strength=12)
    if pods:
        for side in (-1, 1):
            sph("%s_pod%d" % (p, side), x + side * r * 1.38, y - r * 0.10, z, r * 0.26, 24, 12, **bkw)
            sph("%s_thrust%d" % (p, side), x + side * r * 1.38, y - r * 0.34, z, r * 0.13, 16, 8, preset="neon", emission_color=list(accent), emission_strength=16)
            box("%s_arm%d" % (p, side), x + side * r * 1.08, y - r * 0.06, z, r * 0.52, r * 0.09, r * 0.09, preset="dark_chrome")
    return {"name": p, "eye": [x, y + r * 0.02, z + r * 1.06], "top": y + r * 1.4, "height": 2 * r}


def office_bot(p, x, z, h=1.0, y=0.0, body=(0.78, 0.75, 0.64), accent=(0.1, 0.55, 0.9), screen=(0.25, 0.95, 0.9),
               metal="brushed_steel", face="smile", arms="down", body_preset="beige_plastic"):
    """Wheeled clerk robot with a CRT-monitor head showing a glowing pixel face.  arms: down | hold (forward)."""
    s = h / 1.0
    body_kw = dict(preset=body_preset, color=list(body))
    acc_kw = dict(preset="glossy_plastic", color=list(accent))
    for side in (-1, 1):
        for zz in (-0.15, 0.15):
            sph("%s_wheel%d_%d" % (p, side, 0 if zz > 0 else 1), x + side * 0.19 * s, y + 0.075 * s, z + zz * s, 0.075 * s, 20, 10, preset="rubber")
    cyl(p + "_chassis", x, y + 0.09 * s, z, 0.24 * s, 0.08 * s, 32, preset="dark_chrome")
    cyl(p + "_pedestal", x, y + 0.17 * s, z, 0.10 * s, 0.36 * s, 24, preset=metal)
    box(p + "_torso", x, y + 0.75 * s, z, 0.46 * s, 0.42 * s, 0.29 * s, **body_kw)
    box(p + "_keypanel", x, y + 0.80 * s, z + 0.15 * s, 0.34 * s, 0.15 * s, 0.03 * s, preset="dark_chrome")
    for k in range(5):
        box("%s_key%d" % (p, k), x + (k - 2) * 0.06 * s, y + 0.80 * s, z + 0.168 * s, 0.04 * s, 0.04 * s, 0.018 * s,
            preset="neon", emission_color=list(accent), emission_strength=6)
    box(p + "_slots", x, y + 0.635 * s, z + 0.15 * s, 0.14 * s, 0.025 * s, 0.02 * s, preset="black_gloss")
    box(p + "_neck", x, y + 0.975 * s, z, 0.12 * s, 0.06 * s, 0.12 * s, preset=metal)
    # CRT head
    box(p + "_crt", x, y + 1.14 * s, z, 0.44 * s, 0.34 * s, 0.35 * s, **body_kw)
    box(p + "_bezel", x, y + 1.15 * s, z + 0.18 * s, 0.35 * s, 0.255 * s, 0.02 * s, preset="black_gloss")
    box(p + "_screen", x, y + 1.15 * s, z + 0.19 * s, 0.29 * s, 0.20 * s, 0.012 * s, preset="neon", emission_color=list(screen), emission_strength=7)
    for side in (-1, 1):
        box("%s_pixeye%d" % (p, side), x + side * 0.06 * s, y + 1.182 * s, z + 0.198 * s, 0.042 * s, 0.058 * s, 0.01 * s, preset="black_gloss")
    if face == "o":
        box(p + "_pixmouth", x, y + 1.095 * s, z + 0.198 * s, 0.045 * s, 0.045 * s, 0.01 * s, preset="black_gloss")
    elif face == "flat":
        box(p + "_pixmouth", x, y + 1.10 * s, z + 0.198 * s, 0.11 * s, 0.022 * s, 0.01 * s, preset="black_gloss")
    else:
        box(p + "_pixmouth", x, y + 1.095 * s, z + 0.198 * s, 0.12 * s, 0.024 * s, 0.01 * s, preset="black_gloss")
        for side in (-1, 1):
            box("%s_pixsmile%d" % (p, side), x + side * 0.065 * s, y + 1.112 * s, z + 0.198 * s, 0.024 * s, 0.024 * s, 0.01 * s, preset="black_gloss")
    for side in (-1, 1):
        box("%s_knob%d" % (p, side), x + side * 0.185 * s, y + 1.0 * s, z + 0.18 * s, 0.03 * s, 0.03 * s, 0.02 * s, preset="dark_chrome")
    cyl(p + "_antenna", x, y + 1.31 * s, z, 0.012 * s, 0.10 * s, 10, preset=metal)
    sph(p + "_antip", x, y + 1.42 * s, z, 0.028 * s, 14, 8, preset="neon", emission_color=list(accent), emission_strength=10)
    # arms
    for side in (-1, 1):
        sph("%s_shoulder%d" % (p, side), x + side * 0.27 * s, y + 0.88 * s, z, 0.06 * s, 20, 10, preset=metal)
        if arms == "hold":
            cyl("%s_uarm%d" % (p, side), x + side * 0.285 * s, y + 0.70 * s, z, 0.035 * s, 0.18 * s, 16, preset=metal)
            sph("%s_elbow%d" % (p, side), x + side * 0.285 * s, y + 0.80 * s, z + 0.02 * s, 0.046 * s, 16, 8, preset=metal)
            cyl("%s_farm%d" % (p, side), x + side * 0.285 * s, y + 0.80 * s, z + 0.04 * s, 0.035 * s, 0.24 * s, 16, rx=90, preset=metal)
            box("%s_hand%d" % (p, side), x + side * 0.285 * s, y + 0.80 * s, z + 0.31 * s, 0.08 * s, 0.085 * s, 0.07 * s, preset="dark_chrome")
        else:
            cyl("%s_uarm%d" % (p, side), x + side * 0.285 * s, y + 0.68 * s, z, 0.035 * s, 0.20 * s, 16, preset=metal)
            sph("%s_elbow%d" % (p, side), x + side * 0.285 * s, y + 0.68 * s, z, 0.045 * s, 16, 8, preset=metal)
            cyl("%s_farm%d" % (p, side), x + side * 0.285 * s, y + 0.50 * s, z + 0.05 * s, 0.035 * s, 0.18 * s, 16, preset=metal)
            box("%s_hand%d" % (p, side), x + side * 0.285 * s, y + 0.46 * s, z + 0.05 * s, 0.078 * s, 0.08 * s, 0.078 * s, preset="dark_chrome")
            for cs in (-1, 1):
                box("%s_grip%d_%d" % (p, side, cs), x + side * 0.285 * s + cs * 0.025 * s, y + 0.385 * s, z + 0.05 * s, 0.022 * s, 0.08 * s, 0.04 * s, **acc_kw)
    return {"name": p, "eye": [x, y + 1.15 * s, z + 0.20 * s], "top": y + 1.44 * s, "height": h * 1.44}


def mech_bot(p, x, z, h=3.0, y=0.0, body=(0.30, 0.34, 0.40), accent=(1.0, 0.45, 0.10), metal="brushed_steel",
             eye=(1.0, 0.55, 0.15), body_preset="car_paint"):
    """Heavy walking mech: thick legs, armoured torso with glowing reactor, shoulder stacks, big fists."""
    s = h / 3.0
    body_kw = dict(preset=body_preset, color=list(body))
    acc_kw = dict(preset="glossy_plastic", color=list(accent))
    for side in (-1, 1):
        lx = x + side * 0.34 * s
        box("%s_foot%d" % (p, side), lx, y + 0.08 * s, z + 0.06 * s, 0.36 * s, 0.16 * s, 0.62 * s, preset="dark_chrome")
        box("%s_toe%d" % (p, side), lx, y + 0.06 * s, z + 0.38 * s, 0.39 * s, 0.11 * s, 0.14 * s, **acc_kw)
        cyl("%s_ankle%d" % (p, side), lx, y + 0.16 * s, z - 0.02 * s, 0.10 * s, 0.20 * s, 24, preset=metal)
        box("%s_shin%d" % (p, side), lx, y + 0.66 * s, z - 0.02 * s, 0.26 * s, 0.62 * s, 0.30 * s, **body_kw)
        box("%s_shinguard%d" % (p, side), lx, y + 0.72 * s, z + 0.135 * s, 0.20 * s, 0.34 * s, 0.04 * s, **acc_kw)
        cyl("%s_piston%d" % (p, side), x + side * 0.50 * s, y + 0.26 * s, z - 0.12 * s, 0.036 * s, 0.52 * s, 16, preset=metal)
        sph("%s_knee%d" % (p, side), lx, y + 1.0 * s, z + 0.01 * s, 0.15 * s, 24, 12, preset="dark_chrome")
        box("%s_thigh%d" % (p, side), lx, y + 1.30 * s, z - 0.02 * s, 0.30 * s, 0.58 * s, 0.34 * s, **body_kw)
    box(p + "_pelvis", x, y + 1.66 * s, z, 0.82 * s, 0.26 * s, 0.42 * s, preset="dark_chrome")
    box(p + "_crotch", x, y + 1.60 * s, z + 0.22 * s, 0.22 * s, 0.18 * s, 0.04 * s, **acc_kw)
    cyl(p + "_waist", x, y + 1.79 * s, z, 0.17 * s, 0.18 * s, 24, preset=metal)
    box(p + "_torso", x, y + 2.22 * s, z, 1.16 * s, 0.76 * s, 0.60 * s, **body_kw)
    for k in range(3):
        box("%s_vent%d" % (p, k), x, y + (1.97 + k * 0.05) * s, z + 0.305 * s, 0.5 * s, 0.025 * s, 0.02 * s, preset="black_gloss")
    sph(p + "_reactor", x, y + 2.30 * s, z + 0.28 * s, 0.13 * s, 28, 14, preset="neon", emission_color=list(eye), emission_strength=24)
    tor(p + "_reactor_ring", x, y + 2.30 * s, z + 0.30 * s, 0.20 * s, 0.035 * s, 40, 12, rot=[90, 0, 0], preset="dark_chrome")
    for side in (-1, 1):
        box("%s_plate%d" % (p, side), x + side * 0.38 * s, y + 2.46 * s, z + 0.305 * s, 0.30 * s, 0.18 * s, 0.04 * s, **acc_kw)
    # head
    box(p + "_head", x, y + 2.70 * s, z + 0.02 * s, 0.38 * s, 0.24 * s, 0.36 * s, preset=metal)
    box(p + "_visor", x, y + 2.72 * s, z + 0.205 * s, 0.30 * s, 0.075 * s, 0.03 * s, preset="neon", emission_color=list(eye), emission_strength=18)
    for side in (-1, 1):
        box("%s_ear%d" % (p, side), x + side * 0.20 * s, y + 2.70 * s, z + 0.02 * s, 0.03 * s, 0.12 * s, 0.24 * s, preset="dark_chrome")
    cyl(p + "_antenna", x + 0.12 * s, y + 2.82 * s, z - 0.06 * s, 0.012 * s, 0.22 * s, 10, preset=metal)
    sph(p + "_antip", x + 0.12 * s, y + 3.04 * s, z - 0.06 * s, 0.03 * s, 14, 8, preset="neon", emission_color=list(eye), emission_strength=14)
    # arms
    for side in (-1, 1):
        ax = x + side * 0.86 * s
        box("%s_shoulder%d" % (p, side), x + side * 0.80 * s, y + 2.45 * s, z, 0.40 * s, 0.36 * s, 0.50 * s, **body_kw)
        box("%s_pad%d" % (p, side), x + side * 0.82 * s, y + 2.65 * s, z, 0.46 * s, 0.08 * s, 0.56 * s, **acc_kw)
        cyl("%s_stack%d" % (p, side), x + side * 0.80 * s, y + 2.60 * s, z - 0.19 * s, 0.06 * s, 0.30 * s, 20, preset=metal)
        sph("%s_stacktip%d" % (p, side), x + side * 0.80 * s, y + 2.92 * s, z - 0.19 * s, 0.05 * s, 14, 8, preset="neon", emission_color=list(eye), emission_strength=12)
        box("%s_uarm%d" % (p, side), ax, y + 1.98 * s, z, 0.26 * s, 0.56 * s, 0.30 * s, **body_kw)
        sph("%s_elbow%d" % (p, side), ax + side * 0.02 * s, y + 1.68 * s, z + 0.02 * s, 0.15 * s, 24, 12, preset="dark_chrome")
        box("%s_farm%d" % (p, side), ax + side * 0.04 * s, y + 1.36 * s, z + 0.06 * s, 0.31 * s, 0.58 * s, 0.36 * s, **body_kw)
        box("%s_wrist%d" % (p, side), ax + side * 0.04 * s, y + 1.08 * s, z + 0.08 * s, 0.34 * s, 0.10 * s, 0.39 * s, **acc_kw)
        box("%s_fist%d" % (p, side), ax + side * 0.04 * s, y + 0.88 * s, z + 0.10 * s, 0.32 * s, 0.28 * s, 0.36 * s, preset="dark_chrome")
    return {"name": p, "eye": [x, y + 2.72 * s, z + 0.22 * s], "top": y + 3.08 * s, "height": h * 1.03}
