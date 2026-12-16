"""10 ms rows: t, dB, HF share (4-10 kHz), f0 (Hz, 0 if unvoiced). Source 48 kHz mono.  Usage: fine.py a:b ..."""
import sys, subprocess, numpy as np
raw = subprocess.run(["ffmpeg","-v","error","-i","dl/src.mp4","-vn","-ac","1","-ar","32000","-f","f32le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, np.float32); SR = 32000
f = np.fft.rfftfreq(1024, 1/SR); hf = (f > 4000) & (f < 10000)
for rg in sys.argv[1:]:
    a, b = map(float, rg.split(":")); out = []
    for t in np.arange(a, b, 0.02):
        s = x[int(t*SR):int(t*SR)+1024]; s = s - s.mean()
        db = 20*np.log10(np.sqrt(np.mean(s**2))+1e-9)
        m = np.abs(np.fft.rfft(s*np.hanning(1024)))**2; hs = m[hf].sum()/(m.sum()+1e-12)
        ac = np.correlate(s[:800], s[:800], "full")[799:]; ac /= ac[0]+1e-9
        lo, hi = SR//400, SR//70; k = lo + int(np.argmax(ac[lo:hi])); f0 = SR/k if ac[k] > 0.5 else 0
        out.append(f"{t:.2f}:{db:.0f}/{hs*100:.0f}%/{f0:.0f}")
    print(rg); print("  ".join(out))
