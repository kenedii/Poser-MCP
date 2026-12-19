"""Render the showreel: build each scene (examples/sceneN.py), fly a camera + animate the robots, render frames, then
assemble with ffmpeg (see assemble.py).  Resumable: existing frames are skipped.
usage: python make_video.py [--bench] [--only N,M] [--w 1920 --h 1080 --fps 12]"""
import os, sys, math, time, runpy, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "examples"))
os.environ["SHOT"] = "1"
import lib
from lib import call, K, v

ap = argparse.ArgumentParser()
ap.add_argument("--bench", action="store_true"); ap.add_argument("--only", default="")
ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
ap.add_argument("--fps", type=int, default=8); ap.add_argument("--max-frames", type=int, default=0); ap.add_argument("--samples", type=int, default=0)
args = ap.parse_args()
FR = os.path.join(HERE, "frames")

def lerp(a, b, t): return [x + (y - x) * t for x, y in zip(a, b)]
def ease(t): return t * t * (3 - 2 * t)
def orbit(center, radius, a0, a1, y0, y1, t, r1=None):
    a = a0 + (a1 - a0) * t; r = radius + ((r1 if r1 is not None else radius) - radius) * t
    return [center[0] + r * math.sin(a), y0 + (y1 - y0) * t, center[2] + r * math.cos(a)]
def P(pose, fig="Andy2", **kw): call("pose_set", figure=fig, pose=pose, **kw)
def wave(t, f, a=1.0, ph=0.0): return a * math.sin(2 * math.pi * f * t + ph)
S = math.pi * 2

# ------------- shots: (name, scene file, seconds, samples, camera(t,g)->(pos,look,focal), hook(t,g)) -------------
def cam9(t, g):
    e = ease(t); return orbit([0, 1, 0], 5.6, 0.55 - 1.1 * e, 0.55 - 1.1 * e, 1.0 + 0.5 * e, 1.0 + 0.5 * e, 0)[:3] if False else \
        ([5.6 * math.sin(0.5 - 1.0 * e), 1.0 + 0.7 * e, 5.6 * math.cos(0.5 - 1.0 * e) - 0.8 * e], [0, 1.0, 0], 30 + 8 * e)
def hook9(t, g):
    call("actor_set", name="Body", figure="Andy2", rotate=[-12 + 8 * t, -25 + 40 * t, 8 - 6 * t])
    for i, sp in enumerate([40, -25, 12]):
        call("actor_set", name="Ring%d" % i, rotate=[[80, 10, 0], [25, 55, 10], [80, -15, 25]][i][:1] + [[10, 55, -15][i] + sp * t * 3, [0, 10, 25][i]]) if False else None
    P({"Right Shoulder": {"Up-Down": -50 + wave(t, 2, 15)}, "Left Shoulder": {"Down-Up": 25 + wave(t, 2, 15, 1.5)}})

def cam8(t, g):
    e = ease(t); return ([1.2 - 2.4 * e, 1.1 + 0.5 * e, 6.2 - 1.9 * e], [0, g["hip"][1] + 0.4, 0], 32)
def hook8(t, g):
    P({"Right Shoulder": {"Up-Down": -80 + wave(t, 6, 18)}, "Left Shoulder": {"Down-Up": 80 + wave(t, 6, 18, math.pi)},
       "Right Forearm": {"Bend": 25 + wave(t, 6, 25)}, "Left Forearm": {"Bend": 25 + wave(t, 6, 25, math.pi)},
       "Head": {"Bend": -15 + wave(t, 3, 8), "Twist": 20 + wave(t, 1.5, 25)}, "Chest": {"Twist": wave(t, 3, 14)}})

def cam1(t, g):
    e = ease(t); a = -0.9 + 1.8 * e
    return ([4.4 * math.sin(a), 0.5 + 0.9 * e, 4.4 * math.cos(a)], [0, 1.0, 0], 28 + 8 * e)
def hook1(t, g):
    P({"Head": {"Twist": -20 + wave(t, 1, 30), "Bend": 4}, "Right Forearm": {"Bend": 95 + wave(t, 3, 30)},
       "Right Shoulder": {"Up-Down": 55 + wave(t, 3, 8)}, "Chest": {"Twist": 10 + wave(t, 1, 10)}})

def cam3(t, g):
    e = ease(t); a = 0.7 - 1.5 * e
    return ([5.8 * math.sin(a), 0.4 + 2.0 * e, 5.8 * math.cos(a)], [0, 1.2, 0], 30)
def hook3(t, g):
    P({"Right Forearm": {"Bend": 100 + wave(t, 4, 35)}, "Right Shoulder": {"Up-Down": 40 + wave(t, 2, 15)},
       "Head": {"Twist": 25 + wave(t, 1, 30)}, "Chest": {"Twist": -12 + wave(t, 1, 8)}})

def cam4(t, g):
    e = ease(t); a = 0.9 - 1.8 * e
    return ([5.6 * math.sin(a), 0.9 + 0.6 * math.sin(math.pi * e), 5.6 * math.cos(a)], [0, 1.3, -0.5], 30)
def hook4(t, g):
    P({"Right Shoulder": {"Up-Down": -70 + wave(t, 4, 25)}, "Left Shoulder": {"Down-Up": 20 + wave(t, 4, 30, 1)},
       "Right Forearm": {"Bend": 40 + wave(t, 4, 30)}, "Left Forearm": {"Bend": 70 + wave(t, 4, 30, 2)},
       "Chest": {"Twist": 25 + wave(t, 2, 25), "Side-Side": 10 + wave(t, 4, 8)}, "Head": {"Twist": -25 + wave(t, 2, 25)}, "Hip": {"yRotate": -20 + wave(t, 2, 20)}})

def cam5(t, g):
    e = ease(t); return ([-4.5 + 9.0 * e, 0.7 + 0.5 * math.sin(math.pi * e), 5.2 - 1.0 * math.sin(math.pi * e)], [0, 1.2, -0.5], 30)
def hook5(t, g):
    for k, f in enumerate(["Andy2", "Andy2 1", "Andy2 2"]):
        ph = k * 1.7
        P({"Right Shoulder": {"Up-Down": -70 + wave(t, 5, 20, ph)}, "Left Shoulder": {"Down-Up": 70 + wave(t, 5, 20, ph + 1)},
           "Head": {"Bend": -10 + wave(t, 5, 8, ph), "Twist": wave(t, 2.5, 25, ph)}, "Chest": {"Twist": wave(t, 2.5, 20, ph)},
           "Right Forearm": {"Bend": 30 + wave(t, 5, 25, ph)}, "Left Forearm": {"Bend": 30 + wave(t, 5, 25, ph + 1)}}, fig=f)

def cam6(t, g):
    e = ease(t); dz, hy = g["dz"], g["hy"]
    return ([-3.0 + 1.0 * e, 1.25 - 0.2 * e, -2.4 + 0.9 * e], [0.1 - 0.1 * e, hy + 0.3, dz - 0.35], 28 + 5 * e)
def hook6(t, g):
    P({"Right Forearm": {"Bend": 70 + wave(t, 7, 12)}, "Left Forearm": {"Bend": 70 + wave(t, 7, 12, 2)},
       "Right Shoulder": {"Up-Down": 62 + wave(t, 7, 3)}, "Head": {"Bend": 8 + wave(t, 0.7, 5), "Twist": wave(t, 0.5, 8)}})

def cam7(t, g):
    e = ease(t); return ([-25 * (1 - e), 7 + 26 * e, 175 - 105 * e], [0, 50 + 12 * e, -20], 28 + 4 * e)
def hook7(t, g):
    P({"Head": {"Twist": -15 + 50 * ease(t), "Bend": -8}, "Right Shoulder": {"Up-Down": 35 + wave(t, 1, 10)}})

def cam2(t, g):
    e = ease(t); return ([wave(t, 1, 0.5), 0.5 + 0.4 * e, 7.5 - 4.3 * e], [0, 1.1, -2], 26)
def hook2(t, g):
    P({"Right Shoulder": {"Up-Down": -60 + wave(t, 3, 14)}, "Left Shoulder": {"Down-Up": 60 + wave(t, 3, 14, math.pi)},
       "Head": {"Bend": -12 + wave(t, 1.5, 8)}})

SHOTS = [("09_orbital", "scene9.py", 13, 32, cam9, hook9), ("08_balls", "scene8.py", 13, 32, cam8, hook8),
         ("01_butler", "scene1.py", 15, 64, cam1, hook1), ("03_bliss", "scene3.py", 13, 64, cam3, hook3),
         ("04_blobject", "scene4.py", 14, 64, cam4, hook4), ("05_disco", "scene5.py", 14, 64, cam5, hook5),
         ("06_pc", "scene6.py", 13, 64, cam6, hook6), ("07_megacity", "scene7.py", 9, 28, cam7, hook7),
         ("02_server", "scene2.py", 12, 64, cam2, hook2)]

rendered = 0
only = [int(x) for x in args.only.split(",") if x]
for idx, (name, fn, secs, smp, camf, hook) in enumerate(SHOTS, 1):
    if only and idx not in only: continue
    t0 = time.time()
    print("== building", name, flush=True)
    g = runpy.run_path(os.path.join(HERE, "..", "examples", fn))
    n = max(2, int(secs * args.fps)) if not args.bench else 1
    out = os.path.join(FR, name); os.makedirs(out, exist_ok=True)
    print("   built in %.0fs, %d frames" % (time.time() - t0, n), flush=True)
    for i in range(n):
        path = os.path.join(out, "f%05d.png" % i)
        if os.path.exists(path) and not args.bench and os.path.getsize(path) > 30000: continue
        t = i / max(1, n - 1) if not args.bench else 0.5
        pos, look, focal = camf(t, g)
        hook(t, g)
        call("camera_set", name="Main Camera", translate=v(pos), look_at=v(look), focal=focal, make_current=True)
        if args.max_frames and rendered >= args.max_frames:
            print("batch limit reached", flush=True); sys.exit(3)
        rendered += 1
        ts = time.time()
        for attempt in range(3):
          call("render", path=path if not args.bench else os.path.join(out, "bench.png"), engine="superfly", width=args.w, height=args.h,
             superfly={"PixelSamples": args.samples or smp})
          if args.bench or os.path.getsize(path) > 30000: break
          print("   retry frame", i, flush=True)
        if args.bench or i % 20 == 0: print("   frame %d/%d  %.1fs" % (i, n, time.time() - ts), flush=True)
print("done")
