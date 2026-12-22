"""360-degree orbit turntable of scene30 (Poser 14 loading screen recreation).

Builds examples/scene30.py (scene only: SHOT=1 makes its render() a no-op), then moves the camera in a full circle
around the ring pod and renders frames -> video/poser14_orbit.mp4.
Resumable: existing frames are skipped.
usage: python make_orbit.py [--frames 120] [--w 720 --h 405] [--samples 8] [--assemble-only]
"""
import os, sys, math, time, runpy, argparse, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "examples"))
os.environ["SHOT"] = "1"
from lib import call, v

ap = argparse.ArgumentParser()
ap.add_argument("--frames", type=int, default=120)
ap.add_argument("--w", type=int, default=720); ap.add_argument("--h", type=int, default=405)
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--assemble-only", action="store_true")
ap.add_argument("--max-frames", type=int, default=0)
args = ap.parse_args()

OUT = os.path.join(HERE, "frames", "30_orbit"); os.makedirs(OUT, exist_ok=True)
FINAL = os.path.join(HERE, "poser14_orbit.mp4")
CX, CY, CZ = -0.07, 1.30, -0.75          # orbit centred on the ring plane: crossings at dx = +-RAD clear the ring rim
LOOK = [-0.07, 1.22, -1.20]              # look at the ring / chair
RAD = 1.25

if not args.assemble_only:
    print("== building scene30", flush=True)
    t0 = time.time()
    _argv = sys.argv
    sys.argv = [os.path.join(HERE, "..", "examples", "scene30.py"), "--build-only"]
    try:
        runpy.run_path(os.path.join(HERE, "..", "examples", "scene30.py"), run_name="__main__")
    finally:
        sys.argv = _argv
    print("   built in %.0fs" % (time.time() - t0), flush=True)
    n = args.frames; done = 0
    for i in range(n):
        path = os.path.join(OUT, "f%05d.png" % i)
        if os.path.exists(path) and os.path.getsize(path) > 15000:
            continue
        if args.max_frames and done >= args.max_frames:
            print("batch limit reached", flush=True); break
        a = 2 * math.pi * i / n
        pos = [CX + RAD * math.sin(a), CY, CZ + RAD * math.cos(a)]
        call("camera_set", name="Main Camera", translate=v(pos), look_at=v(LOOK), focal=17, make_current=True)
        ts = time.time()
        for attempt in range(3):
            call("render", path=path, engine="superfly", width=args.w, height=args.h,
                 superfly={"PixelSamples": args.samples, "MaxBounces": 5, "GlossyBounces": 2, "DiffuseBounces": 3,
                           "SampleAllLightsDirect": 1, "SampleAllLightsIndirect": 1, "ProgressiveRefinement": 1})
            if os.path.exists(path) and os.path.getsize(path) > 15000:
                break
            print("   retry frame", i, flush=True)
        done += 1
        if i % 10 == 0 or i == n - 1:
            print("   frame %d/%d  %.1fs" % (i, n, time.time() - ts), flush=True)

frames = sorted(glob.glob(os.path.join(OUT, "f*.png")))
if len(frames) >= args.frames:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    fps_in = args.frames / 8.0                 # the loop lasts 8 seconds
    subprocess.check_call([FF, "-y", "-loglevel", "error", "-framerate", str(fps_in), "-i", os.path.join(OUT, "f%05d.png"),
        "-vf", "minterpolate=fps=24:mi_mode=blend,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
        "-movflags", "+faststart", FINAL])
    print("wrote", FINAL, os.path.getsize(FINAL), "bytes")
else:
    print("frames so far:", len(frames), "/", args.frames)
