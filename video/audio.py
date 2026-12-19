"""Synthesize a synthwave-ish soundtrack (pads + arp + bass + drums) -> music.wav. usage: python audio.py SECONDS"""
import sys, numpy as np, wave
SR = 44100; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 120.0; BPM = 100
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(1)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def saw(f, ph=0): return 2 * ((f * t + ph) % 1.0) - 1
def lp(x, k): 
    c = np.cumsum(np.insert(x, 0, 0)); return (c[k:] - c[:-k]) / k if k > 1 else x
beat = 60.0 / BPM; bar = 4 * beat
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]       # Am F C G
roots = [33, 29, 36, 31]
mix = np.zeros((2, N))
# pads
pad = np.zeros(N)
for i in range(int(DUR / bar) + 1):
    s, e = int(i * bar * SR), min(N, int((i + 1) * bar * SR))
    if s >= N: break
    seg = np.zeros(e - s); tt = t[s:e]
    for m in chords[i % 4]:
        for d in (-0.15, 0.0, 0.15):
            f = hz(m + d / 10 * 12)
            seg += 2 * (((f * tt) + d) % 1.0) - 1
    env = np.minimum(1, (tt - tt[0]) / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.5 + 0.0)
    pad[s:e] = seg * env / 9
pad = lp(np.concatenate([pad, np.zeros(63)]), 64)[:N]
# bass (16th pulses on root)
bass = np.zeros(N); step = beat / 2
for k in range(int(DUR / step)):
    s = int(k * step * SR); e = min(N, s + int(step * SR * 0.9))
    if s >= N: break
    f = hz(roots[int(k * step / bar) % 4] )
    tt = t[s:e] - t[s]; bass[s:e] += (2 * ((f * tt) % 1.0) - 1) * np.exp(-tt * 9) * 0.5
bass = lp(np.concatenate([bass, np.zeros(31)]), 32)[:N]
# arp
arp = np.zeros(N); step = beat / 4
for k in range(int(DUR / step)):
    s = int(k * step * SR); e = min(N, s + int(step * SR * 1.6))
    if s >= N: break
    ch = chords[int(k * step / bar) % 4]; m = ch[k % 3] + 12 * ((k // 3) % 2)
    tt = t[s:e] - t[s]; arp[s:e] += np.sin(2 * np.pi * hz(m + 12) * tt + 0.8 * np.sin(2 * np.pi * hz(m + 12) * 2 * tt) * np.exp(-tt * 12)) * np.exp(-tt * 8) * 0.18
# drums
dr = np.zeros(N)
for k in range(int(DUR / beat)):
    s = int(k * beat * SR); tt = np.arange(int(0.25 * SR)) / SR
    e = min(N, s + len(tt))
    dr[s:e] += (np.sin(2 * np.pi * (50 + 110 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12))[:e - s] * 0.9
    if k % 2 == 1:
        n = rng.standard_normal(len(tt)) * np.exp(-tt * 18) * 0.35; dr[s:e] += n[:e - s]
    for h in (0, 0.5):
        s2 = int((k + h) * beat * SR); tt2 = np.arange(int(0.05 * SR)) / SR; e2 = min(N, s2 + len(tt2))
        if s2 < N: dr[s2:e2] += (rng.standard_normal(len(tt2)) * np.exp(-tt2 * 90) * 0.1)[:e2 - s2]
sig = pad * 0.9 + bass * 0.8 + arp + dr * 0.7
# slow build in, fade out, simple stereo delay
fade = np.minimum(1, t / 3.0) * np.minimum(1, (DUR - t) / 4.0)
sig *= fade; sig /= np.abs(sig).max() / 0.85
d = int(0.28 * SR); L = sig.copy(); R = sig.copy(); R[d:] += sig[:-d] * 0.35; L[2 * d:] += sig[:-2 * d] * 0.2
st = np.stack([L, R]); st /= np.abs(st).max() / 0.9
with wave.open("music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st.T * 32767).astype("<i2").tobytes())
print("music.wav", DUR, "s")
