"""EDL for the MNMC weight-loss / PCOS patient review (1-minute reel).
Content pieces in OUTPUT order (hook first, then the conversation, re-ordered by question so it ends on the
recommendation). Inside each piece every quiet unvoiced run >= 0.14 s is cut down to 0.10 s of air; piece edges
keep 0.05 s. Boundaries on the 1/30 s grid. -> n1/work/edl.json"""
import json, math, os, numpy as np
FPS = 30
Z = np.load("n1/f0.npz"); F0, DB = Z["F0"], Z["DB"]
up = lambda t: math.ceil(t * FPS - 1e-6) / FPS
dn = lambda t: math.floor(t * FPS + 1e-6) / FPS
# (sec, label, speaker, src_in, src_out)
P = [
 # the husband first (client request): the doctor's question to him, then his whole answer
 ("hus", "Q7", "D", 92.40, 97.90),    # Aap ko baqi jo families hain jin ka weight zyada hai, un ke miyan ko kya recommend karenge?
 ("hus", "H7", "H", 97.92, 105.50),   # (husband) [unclear opening] apni biwi ko khoobsurat dekhna chahte hain, ya apne ghar walon ko
                                      # khoobsurat dekhna chahte hain, to [unclear tail]   - whole answer, up to the doctor's "thank you"
 ("hook", "H1", "P", 13.70, 16.97),   # Main yehi soch karti, pata nahi mera weight loss hoga ya nahi   (grey)
 ("hook", "H2", "P", 36.48, 39.39),   # First month mein mera 5-6 kgs weight lose hua hai
 ("main", "Q1", "D", 5.04, 9.77),     # Aap jab mere paas aaye thay, to aap ne kya socha tha?
 ("main", "A1", "P", 13.70, 16.97),   # Main yehi soch karti, pata nahi mera weight loss hoga ya nahi.
 ("main", "A1b", "P", 22.95, 27.80),  # Phir matlab kaafi positive response hai injection ka.
 ("main", "Q2", "D", 33.9333, 35.97),  # Aur kitna weight lose hua aap ka pehle mahine mein?
 ("main", "A2", "P", 36.48, 39.55),   # First month mein mera 5-6 kgs weight lose hua hai.
 ("main", "A2b", "P", 39.92, 42.23),  # Diet se bhi, injection se bhi.   (a clipped half "MashaAllah" in between is left out)
 ("main", "A3", "P", 42.83, 46.09),   # Sleep cycle acha ho gaya, hormones balance hona start ho gaye.   (her cycle line moved to PCOS)
 ("main", "Q4", "D", 50.62, 52.42),   # Aur aap ko PCOS ka issue tha?
 ("main", "A4", "P", 52.50, 55.59),   # Ji ji, PCOS ka issue tha, jis ki wajah se mera cycle irregular tha,
 ("main", "A4b", "P", 48.30, 49.33),  # woh regular ho gaya.   (from her sleep/hormones answer, so the cycle is said once)
 ("main", "Q5", "D", 74.05, 77.02),   # Aap ki family members ne kuch change dekha aap mein?
 ("main", "A5", "P", 77.05, 89.10),   # Ji, mere in-laws ne bhi bohat saara change dekha hai, ... body bilkul shape mein aati ja rahi hai.
 ("main", "Q6", "D", 56.62, 57.78),   # Aap kya recommend karti hain?
 ("main", "A6", "P", 58.08, 62.10),   # Main sab ko ye recommend karungi ke woh aap ke paas visit karein, apna weight lose karein.
]
quiet = (DB < -37)
out = []; o = 0.0
for sec, lab, spk, a, b in P:
    i0, i1 = int(a * 100), int(b * 100)
    # edges: trim leading/trailing quiet down to 0.05 s
    while i0 < i1 and quiet[i0]: i0 += 1
    while i1 > i0 and quiet[i1 - 1]: i1 -= 1
    a2, b2 = max(a, i0 / 100 - 0.05), min(b, i1 / 100 + 0.05)
    cuts = []; i = i0
    while i < i1:
        if quiet[i]:
            j = i
            while j < i1 and quiet[j]: j += 1
            if j - i >= 16: cuts.append((up(i / 100 + 0.05), dn(j / 100 - 0.05)))
            i = j
        else: i += 1
    segs = []; x = up(a2) if lab != "H1" else up(a2)
    for c0, c1 in cuts:
        if c1 - c0 >= 2 / FPS - 1e-6 and c0 > x: segs.append((x, c0)); x = c1
    segs.append((x, dn(b2)))
    for x, y in segs:
        if y - x < 2 / FPS - 1e-6: continue
        d = round((y - x) * FPS) / FPS
        out.append(dict(sec=sec, lab=lab, spk=spk, src_in=round(x, 4), src_out=round(y, 4), out_in=round(o, 4))); o += d
os.makedirs("n1/work", exist_ok=True)
json.dump(out, open("n1/work/edl.json", "w"), indent=1)
hook = sum(round((p["src_out"]-p["src_in"])*FPS)/FPS for p in out if p["sec"] == "hook")
print(f"{len(out)} pieces  hook {hook:.2f} s  total speech {o:.2f} s")
from collections import OrderedDict
d = OrderedDict()
for p in out: d[p["lab"]] = d.get(p["lab"], 0) + round((p["src_out"]-p["src_in"])*FPS)/FPS
print("  ".join(f"{k} {v:.2f}" for k, v in d.items()))
