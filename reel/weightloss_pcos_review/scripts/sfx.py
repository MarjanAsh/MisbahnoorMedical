"""Sound effects for the weight-loss / PCOS review reel, synthesised in numpy (no samples, royalty-free).
whoosh (air sweep, peak at 0.30 s), pop (soft rounded pop), tick (dry high click), ding (soft two-partial chime),
impact (low thump with a short air burst, for the hook flash). 48 kHz stereo wav.  Usage: sfx.py OUTDIR"""
import sys, wave
import numpy as np
D = sys.argv[1]; SR = 48000; rng = np.random.default_rng(11)
def save(name, l, r=None, peak=0.6):
    r = l if r is None else r; m = max(np.abs(l).max(), np.abs(r).max()); l, r = l / m * peak, r / m * peak
    y = (np.stack([l, r], 1) * 32767).astype(np.int16)
    w = wave.open(f"{D}/{name}.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X * g, len(x))

# whoosh: noise through a band that sweeps up then down, swelling to 0.30 s, panned left -> right
n = int(0.62 * SR); t = np.arange(n) / SR; P = 0.30
nz = rng.standard_normal(n); X = np.fft.rfft(nz); fr = np.fft.rfftfreq(n, 1 / SR); out = np.zeros(n)
K = 16
for k in range(K):
    a, b = k * n // K, min(n, (k + 2) * n // K); tc = (a + b) / 2 / SR
    fc = 500 + 2600 * np.exp(-((tc - P) / 0.16) ** 2)
    g = np.exp(-(np.log(np.maximum(fr, 1) / fc) ** 2) / 0.5); seg = np.fft.irfft(X * g, n)
    w = np.zeros(n); w[a:b] = np.hanning(b - a); out += seg * w
env = np.where(t < P, (t / P) ** 2.2, np.exp(-(t - P) / 0.09)); out *= env
pan = np.clip((t - 0.05) / 0.45, 0, 1)
save("whoosh", out * np.cos(pan * np.pi / 2) * 1.2 + out * 0.4, out * np.sin(pan * np.pi / 2) * 1.2 + out * 0.4, 0.6)

# pop: rounded rising blip with a little body
n = int(0.11 * SR); t = np.arange(n) / SR
f = 420 + 780 * (1 - np.exp(-t / 0.010)); ph = 2 * np.pi * np.cumsum(f) / SR
pop = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.minimum(t / 0.0015, 1) * np.exp(-t / 0.028)
pop += 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.018) * np.minimum(t / 0.002, 1)
save("pop", pop, peak=0.6)

# tick: dry, bright click
n = int(0.05 * SR); t = np.arange(n) / SR
tk = band(rng.standard_normal(n), 2500, 9000) * np.exp(-t / 0.004) + 0.6 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t / 0.007)
tk *= np.minimum(t / 0.0005, 1); save("tick", tk, peak=0.5)

# ding: soft chime (fundamental + bell partials), with a gentle second voice a fifth up
n = int(1.4 * SR); t = np.arange(n) / SR
def bell(f0, d):
    return sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / (d / (1 + 0.6 * i))) for i, (r, a) in enumerate([(1, 1), (2.0, 0.28), (2.76, 0.18), (5.4, 0.06)]))
dg = bell(1318.5, 0.55) * np.minimum(t / 0.003, 1)
d2 = np.zeros(n); o = int(0.07 * SR); d2[o:] = (bell(1975.5, 0.45) * np.minimum(t / 0.003, 1))[:n - o] * 0.55
save("ding", dg + d2 * 0.8, dg * 0.8 + d2, peak=0.6)

# impact: sub drop + air burst + short room
n = int(1.3 * SR); t = np.arange(n) / SR
sub = np.sin(2 * np.pi * np.cumsum(42 + 90 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.32) * np.minimum(t / 0.002, 1)
air = band(rng.standard_normal(n), 120, 2500) * np.exp(-t / 0.08) * 0.5
ir = rng.standard_normal(int(0.8 * SR)) * np.exp(-np.arange(int(0.8 * SR)) / SR / 0.22); ir[:int(0.01 * SR)] = 0
x = sub + air; wet = np.convolve(x, ir)[:n] / np.sqrt((ir ** 2).sum()) * 0.25
save("impact", x + wet, x + np.roll(wet, 300), peak=0.9)
print("sfx ok")
