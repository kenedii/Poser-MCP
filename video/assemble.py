"""Assemble frames/<shot>/f*.png into showreel.mp4 (8fps source -> 24fps via motion interpolation, crossfades between shots)."""
import os, subprocess, glob, sys, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
SRC_FPS, OUT_FPS, XF = 8, 24, 0.5
order = ["09_orbital", "08_balls", "01_butler", "03_bliss", "04_blobject", "05_disco", "06_pc", "07_megacity", "02_server"]
clips = []
for name in order:
    d = os.path.join(HERE, "frames", name)
    if not glob.glob(os.path.join(d, "f*.png")): continue
    out = os.path.join(HERE, "clips", name + ".mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out):
        subprocess.check_call([FF, "-y", "-loglevel", "error", "-framerate", str(SRC_FPS), "-i", os.path.join(d, "f%05d.png"),
            "-vf", "minterpolate=fps=%d:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=yuv420p" % OUT_FPS,
            "-c:v", "libx264", "-crf", "14", "-preset", "slow", out])
    clips.append(out)
inputs = sum([["-i", c] for c in clips], [])
# chain xfade
durs = []
for c in clips:
    r = subprocess.run([FF, "-i", c], capture_output=True, text=True).stderr
    h, m, s = r.split("Duration:")[1].split(",")[0].strip().split(":"); durs.append(int(h) * 3600 + int(m) * 60 + float(s))
fc, last, acc = [], "[0:v]", durs[0]
for i in range(1, len(clips)):
    fc.append("%s[%d:v]xfade=transition=fade:duration=%s:offset=%.3f[v%d]" % (last, i, XF, acc - XF, i)); last = "[v%d]" % i; acc += durs[i] - XF
final = os.path.join(HERE, "showreel.mp4")
subprocess.check_call([FF, "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(fc), "-map", last,
    "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", final])
music = os.path.join(HERE, "music.wav")
if os.path.exists(music):
    tmp = final + ".tmp.mp4"
    subprocess.check_call([FF, "-y", "-loglevel", "error", "-i", final, "-i", music, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-af", "afade=t=in:d=1,afade=t=out:st=%.2f:d=3" % (acc - 3), "-c:a", "aac", "-b:a", "256k", "-t", "%.2f" % acc, "-movflags", "+faststart", tmp])
    os.replace(tmp, final)
print("wrote", final, "%.1fs" % acc)
