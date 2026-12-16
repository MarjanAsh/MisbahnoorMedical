"""Sample-exact voice track: same pieces as the video (frame-aligned), 15 ms fades at each cut."""
import json, subprocess, sys, numpy as np
SRC, W = sys.argv[1], sys.argv[2]
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)
edl = json.load(open(f"{W}/edl.json"))
f = int(0.015 * SR); ramp = np.linspace(0, 1, f)[:, None]
out = []
for p in edl:
    n = round((p["src_out"] - p["src_in"]) * 30)
    s0 = round(p["src_in"] * SR); L = round(n / 30 * SR)
    seg = x[s0:s0 + L].copy()
    if len(seg) < L: seg = np.vstack([seg, np.zeros((L - len(seg), 2), np.float32)])
    seg[:f] *= ramp; seg[-f:] *= ramp[::-1]
    out.append(seg)
y = np.vstack(out)
p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s24le", f"{W}/aroll_voice.wav"], input=y.tobytes(), check=True)
print("voice", len(y) / SR)
