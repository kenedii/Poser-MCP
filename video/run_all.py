"""Render all shots in batches, restarting Poser between batches (long Poser sessions get slow / hang)."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
batch = sys.argv[1] if len(sys.argv) > 1 else "12"
only = sys.argv[2] if len(sys.argv) > 2 else ""
while True:
    cmd = [sys.executable, "-u", os.path.join(HERE, "make_video.py"), "--max-frames", batch] + (["--only", only] if only else [])
    rc = subprocess.call(cmd, cwd=HERE)
    print("batch rc", rc, flush=True)
    if rc != 3: break
    subprocess.check_call([sys.executable, os.path.join(HERE, "restart_poser.py")], cwd=HERE)
print("ALL DONE", flush=True)
