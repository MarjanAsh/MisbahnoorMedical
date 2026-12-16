"""10 ms features of the source audio: dB (rms), voicing (normalised autocorr peak 70-400 Hz), spectral centroid.
Writes pr2/feat.npz"""
import numpy as np, subprocess
raw = subprocess.run(["ffmpeg","-v","error","-i","work/audio16k.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, np.float32)
N = len(x)//160 - 4; db = np.zeros(N); vo = np.zeros(N); ce = np.zeros(N)
f = np.fft.rfftfreq(512, 1/16000); win = np.hanning(512)
for i in range(N):
    s = x[i*160:i*160+512]; s = s - s.mean()
    e = np.sqrt(np.mean(s**2)) + 1e-9; db[i] = 20*np.log10(e)
    ac = np.correlate(s[:480], s[:480], "full")[479:]; ac = ac/(ac[0]+1e-9); vo[i] = ac[40:229].max()
    m = np.abs(np.fft.rfft(s*win)); ce[i] = (m*f).sum()/(m.sum()+1e-9)
np.savez("pr2/feat.npz", db=db, vo=vo, ce=ce)
print(N, np.percentile(db,[5,10,50,90]).round(1))
