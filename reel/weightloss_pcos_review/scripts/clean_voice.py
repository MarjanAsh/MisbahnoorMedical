"""Voice cleanup on the whole source before cutting: 75 Hz high-pass, then stationary spectral gating
(noisereduce) with a noise profile taken from the room-tone gaps in the source (no one speaking).
Writes a mono-in-stereo 48 kHz wav that voice2.py cuts exactly like the camera audio.
Usage: clean_voice.py SRC OUT.wav [prop_decrease]"""
import subprocess, sys
import numpy as np, noisereduce as nr
from scipy.signal import butter, sosfiltfilt
SRC, OUT = sys.argv[1], sys.argv[2]; PD = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32).astype(np.float64)
x = sosfiltfilt(butter(4, 75, "highpass", fs=SR, output="sos"), x)
GAPS = [(2.96, 3.47), (4.41, 5.02), (13.10, 13.72), (23.29, 23.91), (25.82, 26.95), (28.54, 29.02), (36.01, 36.46), (67.49, 68.11)]
noise = np.concatenate([x[int(a * SR) + 1200:int(b * SR) - 1200] for a, b in GAPS])
y = nr.reduce_noise(y=x, sr=SR, y_noise=noise, stationary=True, prop_decrease=PD, n_fft=2048, win_length=2048, hop_length=512,
                    n_std_thresh_stationary=1.5, freq_mask_smooth_hz=400, time_mask_smooth_ms=60)
def lvl(s): return 10 * np.log10(np.mean(s ** 2) + 1e-12)
nz_in = np.mean([lvl(x[int(a * SR):int(b * SR)]) for a, b in GAPS]); nz_out = np.mean([lvl(y[int(a * SR):int(b * SR)]) for a, b in GAPS])
n = int(0.02 * SR); E = np.array([lvl(x[i:i + n]) for i in range(0, len(x) - n, n)]); L = np.where(E > np.percentile(E, 70))[0]
sp_in = np.mean([lvl(x[i * n:(i + 1) * n]) for i in L]); sp_out = np.mean([lvl(y[i * n:(i + 1) * n]) for i in L])
print(f"prop {PD}: room tone {nz_in:.1f} -> {nz_out:.1f} dB, speech {sp_in:.1f} -> {sp_out:.1f} dB, SNR {sp_in - nz_in:.1f} -> {sp_out - nz_out:.1f} dB")
y = np.stack([y, y], 1).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", OUT], input=y.tobytes(), check=True)
