"""Print an energy / voicing profile of source windows (20 ms steps) with whisper word marks.
Usage: prof.py WAV16K ASR_JSON a:b [a:b ...]   (source seconds)"""
import sys, json, subprocess, numpy as np
wav, asr = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg","-v","error","-i",wav,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
x = np.frombuffer(raw, np.float32)
words = [w for s in json.load(open(asr)) for w in s["words"]]
H = 320  # 20 ms
for rg in sys.argv[3:]:
    a, b = map(float, rg.split(":"))
    dbs, vs = [], []
    for t in np.arange(a, b, 0.02):
        s = x[int(t*16000):int(t*16000)+640]
        if len(s) < 640: break
        s = s - s.mean(); e = np.sqrt(np.mean(s**2)) + 1e-9; db = 20*np.log10(e)
        ac = np.correlate(s, s, "full")[639:]; ac /= ac[0] + 1e-9
        lo, hi = 16000//400, 16000//70
        v = ac[lo:hi].max()
        dbs.append(db); vs.append(v)
    print(f"== {a:.2f}-{b:.2f}")
    print("  t  " + "".join(str(int(round((a+i*0.02)*10))%10) if i%5==0 else " " for i in range(len(dbs))))
    print("  dB " + "".join(str(min(9,max(0,int((d+60)/6)))) for d in dbs))
    print("  v  " + "".join("V" if v>0.6 else ("v" if v>0.4 else ".") for v in vs))
    ws = [w for w in words if w["e"] > a and w["s"] < b]
    print("  w  " + "  ".join(f"{w['s']:.2f}-{w['e']:.2f}:{w['w'].strip()}" for w in ws))
