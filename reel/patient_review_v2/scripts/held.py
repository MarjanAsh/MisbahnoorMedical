"""Find held (stretched) vowels inside kept pieces: steady f0 and level for >= 0.38 s. Writes pr2/f0.npz cache."""
import json, os, subprocess, numpy as np
SR = 32000
if not os.path.exists("pr2/f0.npz"):
    raw = subprocess.run(["ffmpeg","-v","error","-i","dl/src.mp4","-vn","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    x = np.frombuffer(raw, np.float32); N = len(x)//320 - 4
    f = np.fft.rfftfreq(1024, 1/SR); hfm = (f > 4000) & (f < 10000)
    F0 = np.zeros(N); DB = np.zeros(N); HF = np.zeros(N)
    for i in range(N):
        s = x[i*320:i*320+1024]; s = s - s.mean()
        DB[i] = 20*np.log10(np.sqrt(np.mean(s**2))+1e-9)
        m = np.abs(np.fft.rfft(s*np.hanning(1024)))**2; HF[i] = m[hfm].sum()/(m.sum()+1e-12)
        ac = np.correlate(s[:800], s[:800], "full")[799:]; ac /= ac[0]+1e-9
        lo, hi = SR//400, SR//70; k = lo + int(np.argmax(ac[lo:hi])); F0[i] = SR/k if ac[k] > 0.5 else 0
    np.savez("pr2/f0.npz", F0=F0, DB=DB, HF=HF)
Z = np.load("pr2/f0.npz"); F0, DB, HF = Z["F0"], Z["DB"], Z["HF"]
edl = json.load(open("work/edl.json"))
words = [w for s in json.load(open("work/asr_ur_large.json")) for w in s["words"]]
ok = (F0 > 0) & (HF < 0.10) & (DB > -25)
res = []
for p in edl:
    i, end = int(p["src_in"]*100), int(p["src_out"]*100)
    while i < end:
        if ok[i]:
            j = i + 1
            while j < end and ok[j] and abs(F0[j]-F0[j-1]) < 0.06*F0[j-1] and abs(DB[j]-np.median(DB[i:j])) < 5: j += 1
            d = (j - i)/100
            if d >= 0.38:
                s, e = i/100 + 0.016, j/100 + 0.016
                ctx = [w["w"].strip() for w in words if w["e"] > s - 0.4 and w["s"] < e + 0.4]
                res.append((round(s,2), round(e,2), round(d,2), int(np.median(F0[i:j])), " ".join(ctx)))
            i = j
        else: i += 1
json.dump(res, open("pr2/held.json","w"), ensure_ascii=False)
for r in res: print(r)
