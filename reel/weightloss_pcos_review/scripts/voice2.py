"""Sample-exact voice for the EDL with ~24 ms equal-gain crossfades centred on every cut (no dips inside held
vowels). Piece lengths are frame-exact so the voice stays locked to the video.  Usage: voice2.py SRC WORKDIR [rate]"""
import json, subprocess, sys, numpy as np
SRC, W = sys.argv[1], sys.argv[2]; SR = int(sys.argv[3]) if len(sys.argv) > 3 else 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)
edl = json.load(open(f"{W}/edl.json"))
h = int(0.012 * SR)
lens = [round(round((p["src_out"] - p["src_in"]) * 30) / 30 * SR) for p in edl]
y = np.zeros((sum(lens) + 2 * h, 2), np.float32)
ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 2 * h)))[:, None]
O = h
for k, p in enumerate(edl):
    s0 = round(p["src_in"] * SR); L = lens[k]
    seg = x[max(0, s0 - h): s0 + L + h].copy()
    if s0 - h < 0: seg = np.vstack([np.zeros((h - s0, 2), np.float32), seg])
    if len(seg) < L + 2 * h: seg = np.vstack([seg, np.zeros((L + 2 * h - len(seg), 2), np.float32)])
    if k > 0: seg[:2 * h] *= ramp
    else: seg[:h] = 0
    if k < len(edl) - 1: seg[-2 * h:] *= ramp[::-1]
    else: seg[-h:] = 0
    y[O - h: O + L + h] += seg; O += L
y = y[h: h + sum(lens)]
fi = int(0.015 * SR); y[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]      # soft start
fmt = ["-c:a", "pcm_s24le"] if SR == 48000 else ["-ac", "1", "-c:a", "pcm_s16le"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *fmt,
                f"{W}/aroll_voice.wav" if SR == 48000 else f"{W}/edit16k.wav"], input=y.tobytes(), check=True)
print("voice", len(y) / SR, "s", len(edl), "pieces")
