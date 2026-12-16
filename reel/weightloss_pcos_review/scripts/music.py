"""Light medical / corporate music bed for the weight-loss review reel, synthesised (no samples, royalty-free).
 - intro (0 .. H1A, when the husband opens the reel): warm pad and sparse felt piano, a clean stop before the hook
 - hook (H1A .. HOOK): low drone, ECG monitor beeps and a soft heartbeat, a noise riser into the main section
 - main (HOOK .. END): felt-piano arpeggios on C - G/B - Am7 - Fmaj7 (one chord a bar), warm pad, soft bass from bar 3,
   light shaker from bar 5, a muffled kick from bar 11; tempo fitted so whole bars land on END
 - outro (END .. TOTAL): F add9 -> C add9, held and faded
All stereo 48 kHz, written to WORKDIR/assets/music.wav.  Usage: python3 -I music.py WORKDIR"""
import json, sys, wave
import numpy as np
W = sys.argv[1]
tl = json.load(open(f"{W}/timeline.json"))
HOOK, END, TOTAL = tl["HOOK"], tl["END"], tl["TOTAL"]
H1A = tl.get("H1A", 0.0)           # the husband's section (0 .. H1A) opens the reel when > 0
SR = 48000; N = int(TOTAL * SR) + SR
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def midi(s): return 12 * (int(s[-1]) + 1) + NOTE[s[0]] + (1 if "#" in s else 0)
def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + n] += sig[:n] * gain * gl * 1.41; R[i:i + n] += sig[:n] * gain * gr * 1.41

def piano(m, vel=0.8, dur=3.2):
    """felt piano: slightly inharmonic partials, pitch-dependent two-stage decay, soft hammer"""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    B = 0.00035; tau0 = 2.6 * (262 / f) ** 0.45
    out = np.zeros(n)
    for k in range(1, 13):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 9000: break
        amp = (1 / k ** 1.25) * (0.55 + 0.45 * vel) ** (k * 0.35)
        tk = tau0 / (1 + 0.45 * (k - 1))
        env = 0.7 * np.exp(-t / (tk * 0.25)) + 0.3 * np.exp(-t / tk)
        for det in (-0.6, 0.6):                                # two strings, a few cents apart
            out += amp * env * np.sin(2 * np.pi * fk * (1 + det * 5.78e-4) * t + rng.uniform(0, 6.28)) * 0.5
    hn = rng.standard_normal(int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / (0.002 * SR))
    hn = np.convolve(hn, np.ones(6) / 6, "same") * 0.05 * vel
    out[:len(hn)] += hn
    att = np.minimum(t / 0.004, 1); rel = np.minimum((dur - t) / 0.25, 1).clip(0, 1)
    return out * att * rel * vel

def pad(ms, dur, att=1.6, relt=1.8, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for m in ms:
        f = hz(m)
        for det in (-7, 0, 7):                                 # cents
            ff = f * 2 ** (det / 1200)
            ph = rng.uniform(0, 6.28)
            for k in range(1, 7):                              # soft saw, rolled off
                out += np.sin(2 * np.pi * ff * k * t + ph * k) * (1 / k) * (bright ** (k - 1)) / 3
    env = np.minimum(t / att, 1) * np.minimum((dur - t) / relt, 1).clip(0, 1)
    lfo = 1 + 0.06 * np.sin(2 * np.pi * 0.18 * t)
    return out * env * lfo / max(1, len(ms))

def bass(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    return s * np.minimum(t / 0.01, 1) * np.exp(-t / 1.1) * np.minimum((dur - t) / 0.08, 1).clip(0, 1)

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def hp_noise(n, fc=6000):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, n)

# ---------------- intro bed under the husband (0 .. H1A): warm pad and a sparse felt piano, stopping just before the grey hook ----------------
if H1A > 1.0:
    INB = max(1, round(H1A / 2.5)); IBAR = H1A / INB
    IPROG = [(["F2", "A2", "C3", "E3", "G3"], ["A3", "C4", "E4", "G4"]), (["C3", "E3", "G3", "D4"], ["G3", "C4", "E4", "D4"]),
             (["A2", "C3", "E3", "G3"], ["E3", "A3", "C4", "E4"]), (["G2", "B2", "D3", "A3"], ["D4", "G3", "B3", "D4"])]
    for b in range(INB):
        t0 = b * IBAR; padn, arp = IPROG[b % 4]; last = b == INB - 1
        pd = pad([midi(x) for x in padn], IBAR + (0.35 if last else 1.4), att=0.9 if b else 0.4, relt=0.35 if last else 1.4, bright=0.45)
        add(pd, t0, 0, 0.12)
        for i, nn in enumerate(arp):
            tt = t0 + i * IBAR / 4
            if tt > H1A - 0.45: break
            add(piano(midi(nn), 0.52 + 0.08 * (i == 0) + rng.uniform(-0.03, 0.03), 2.2), tt + rng.uniform(-0.005, 0.005), pan=(midi(nn) - 62) / 30, gain=0.26)
    k = int(H1A * SR); fz = int(0.35 * SR)                                # clean stop before the flash into the grey hook
    for ch in (L, R): ch[k - fz:k] *= np.linspace(1, 0, fz); ch[k:] = 0          # nothing of the intro rings into the hook

# ---------------- hook bed (H1A .. HOOK) ----------------
HL = HOOK - H1A
th = np.arange(int((HL + 0.6) * SR)) / SR
drone = (np.sin(2 * np.pi * hz(36) * th) + 0.5 * np.sin(2 * np.pi * hz(43) * th) + 0.25 * np.sin(2 * np.pi * hz(48) * th * 1.001))
drone *= np.minimum(th / (0.5 if H1A > 1.0 else 1.2), 1) * np.minimum((HL + 0.5 - th) / 0.4, 1).clip(0, 1) * 0.10
add(drone, H1A, 0, 1.0)
beep_n = int(0.11 * SR); bt = np.arange(beep_n) / SR
beep = np.sin(2 * np.pi * 1046.5 * bt) * np.minimum(bt / 0.004, 1) * np.minimum((0.11 - bt) / 0.02, 1) * 0.10
hb_n = int(0.16 * SR); ht = np.arange(hb_n) / SR
thump = lambda f0, g: np.sin(2 * np.pi * (f0 + 25 * np.exp(-ht / 0.02)) * ht) * np.exp(-ht / 0.045) * np.minimum(ht / 0.003, 1) * g
t = H1A + 0.35
while t < HOOK - 0.5:
    add(beep, t, 0.25, 1.0)
    add(thump(58, 0.55), t + 0.02); add(thump(50, 0.4), t + 0.22)
    t += 0.86
# riser into the main section
rs = int(2.4 * SR); rt = np.arange(rs) / SR
nz = rng.standard_normal(rs); X = np.fft.rfft(nz); fr = np.fft.rfftfreq(rs, 1 / SR)
riser = np.zeros(rs)
for k in range(12):                                            # 12 overlapping bands sweeping up
    a, b = k * rs // 12, min(rs, (k + 2) * rs // 12)
    fc = 300 * (2 ** (k * 0.36)); band = np.exp(-((np.log(np.maximum(fr, 1) / fc)) ** 2) / 0.35)
    seg = np.fft.irfft(X * band, rs); w = np.zeros(rs); w[a:b] = np.hanning(b - a); riser += seg * w
riser *= (rt / rt[-1]) ** 2.2 * 0.22
riser += np.sin(2 * np.pi * (220 + 660 * (rt / rt[-1]) ** 2) * rt) * (rt / rt[-1]) ** 3 * 0.03
add(riser, HOOK - 2.4, 0, 1.0)

# ---------------- main ----------------
nb = max(1, round((END - HOOK) / 2.62)); BAR = (END - HOOK) / nb; BEAT = BAR / 4; E8 = BEAT / 2
PROG = [("C3", ["C3", "E3", "G3", "B3", "D4"], ["C4", "G4", "B4", "D5", "E5", "D5", "B4", "G4"]),
        ("B2", ["B2", "D3", "G3", "A3", "D4"], ["B3", "G4", "A4", "D5", "B4", "A4", "G4", "D4"]),
        ("A2", ["A2", "C3", "E3", "G3", "C4"], ["A3", "E4", "G4", "C5", "E5", "C5", "G4", "E4"]),
        ("F2", ["F2", "A2", "C3", "E3", "G3"], ["F3", "C4", "E4", "G4", "A4", "G4", "E4", "C4"])]
ACC = [1.0, 0.55, 0.72, 0.55, 0.85, 0.55, 0.68, 0.5]
for b in range(nb):
    t0 = HOOK + b * BAR; bassn, padn, arp = PROG[b % 4]
    lift = 1.0 if b < 8 else 1.12
    add(pad([midi(x) for x in padn], BAR + 1.6, att=1.2 if b else 0.3), t0, 0, 0.13 * (0.7 if b == 0 else 1.0))
    for i, nn in enumerate(arp):
        v = ACC[i] * (0.62 if b < 2 else 0.7) * lift + rng.uniform(-0.04, 0.04)
        m = midi(nn) + (12 if (b >= 12 and i in (3, 4)) else 0)
        add(piano(m, v, 2.6), t0 + i * E8 + rng.uniform(-0.006, 0.006), pan=(m - 66) / 30, gain=0.30)
    if b >= 2:
        add(bass(midi(bassn), BEAT * 2.5), t0, 0, 0.17); add(bass(midi(bassn), BEAT * 1.4), t0 + BEAT * 2.5, 0, 0.11)
    if b >= 4:
        for i in range(8):
            sh = hp_noise(int(0.06 * SR)) * np.exp(-np.arange(int(0.06 * SR)) / (0.012 * SR)) * (0.035 if i % 2 else 0.022)
            add(sh, t0 + i * E8 + 0.01 * (i % 2), 0.35, 1.0)
    if b >= 10 and b < nb:
        for i in (0, 2):
            kn = int(0.25 * SR); kt = np.arange(kn) / SR
            kick = np.sin(2 * np.pi * (52 + 70 * np.exp(-kt / 0.03)) * kt) * np.exp(-kt / 0.10) * 0.20
            add(kick, t0 + i * BEAT, 0, 1.0)
# soft impact on the downbeat after the hook
kn = int(1.4 * SR); kt = np.arange(kn) / SR
boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-kt / 0.05)) * kt) * np.exp(-kt / 0.45) * 0.55
add(boom, HOOK, 0, 1.0)

# ---------------- outro ----------------
ED = TOTAL - END
add(pad([midi(x) for x in ["F2", "C3", "G3", "A3", "C4"]], 1.6 + 0.8, att=0.3, relt=0.8), END, 0, 0.14)
add(bass(midi("F2"), 1.5), END, 0, 0.15)
for i, nn in enumerate(["F3", "C4", "G4", "A4"]):
    add(piano(midi(nn), 0.6, 2.2), END + i * 0.16, (midi(nn) - 66) / 30, 0.22)
tc = END + 1.55
add(pad([midi(x) for x in ["C3", "G3", "D4", "E4", "G4"]], TOTAL - tc + 0.2, att=0.25, relt=min(2.2, TOTAL - tc)), tc, 0, 0.15)
add(bass(midi("C2"), TOTAL - tc), tc, 0, 0.16)
for i, nn in enumerate(["C4", "G4", "E5", "D5", "G5"]):
    add(piano(midi(nn), 0.66 - 0.05 * i, TOTAL - tc - 0.1 * i), tc + i * 0.12, (midi(nn) - 66) / 30, 0.24)
add(boom * 0.6, tc, 0, 1.0)

# ---------------- room + master ----------------
ir_n = int(1.9 * SR); it = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-it / 0.42); irR = rng.standard_normal(ir_n) * np.exp(-it / 0.42)
irL[:int(0.012 * SR)] = 0; irR[:int(0.017 * SR)] = 0
def conv(x, ir):
    n = len(x) + len(ir); nf = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return y / np.sqrt((ir ** 2).sum())
wl, wr = conv(L, irL), conv(R, irR)

outL, outR = L + 0.22 * wl, R + 0.22 * wr
def shelf(x):                                                  # high-pass 55 Hz + 4 dB less 80-200 Hz, room for the voice
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (55 / np.maximum(f, 1)) ** 4)
    lg = np.clip((np.log(np.maximum(f, 1)) - np.log(150)) / (np.log(400) - np.log(150)), 0, 1)
    g *= 0.63 + 0.37 * lg
    return np.fft.irfft(X * g, len(x))
outL, outR = shelf(outL), shelf(outR)
fade = np.ones(N); fo = int(1.6 * SR); e = int(TOTAL * SR)
fade[e - fo:e] = np.linspace(1, 0, fo) ** 1.5; fade[e:] = 0
outL *= fade; outR *= fade
pk = max(np.abs(outL).max(), np.abs(outR).max()); outL, outR = outL / pk * 0.89, outR / pk * 0.89
y = (np.stack([outL, outR], 1)[:e] * 32767).astype(np.int16)
w = wave.open(f"{W}/assets/music.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
print(f"music ok {TOTAL:.2f} s  bars {nb} x {BAR:.3f} s ({60 / BEAT:.1f} bpm)")
