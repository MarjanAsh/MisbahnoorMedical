"""Find pause/breath runs inside the kept pieces of work/edl.json (source seconds)."""
import json, numpy as np
F = np.load("pr2/feat.npz"); db, vo, ce = F["db"], F["vo"], F["ce"]
off = 0.016  # frame i covers i*10ms .. +32ms -> centre
nons = (db < -42) | ((vo < 0.45) & (db < -27) & (ce < 4200))
# close 1-2 frame holes
n2 = nons.copy()
for i in range(2, len(nons) - 2):
    if not nons[i] and nons[i-1] and (nons[i+1] or nons[i+2]): n2[i] = True
edl = json.load(open("work/edl.json"))
words = [w for s in json.load(open("work/asr_ur_large.json")) for w in s["words"]]
runs = []
for k, p in enumerate(edl):
    a, b = p["src_in"], p["src_out"]
    i = int(a * 100)
    while i < int(b * 100):
        if n2[i]:
            j = i
            while j < int(b * 100) and n2[j]: j += 1
            s, e = max(a, i / 100 + off), min(b, j / 100 + off)
            if e - s >= 0.10:
                kind = "edge-in" if s <= a + 0.02 else ("edge-out" if e >= b - 0.02 else "inner")
                br = float(np.mean((db[i:j] > -42)))  # share of breath-level frames
                ctx = [w["w"].strip() for w in words if w["e"] > s - 0.5 and w["s"] < e + 0.5]
                runs.append(dict(k=k, s=round(s, 3), e=round(e, 3), d=round(e - s, 3), kind=kind, breath=round(br, 2), ctx=" ".join(ctx)))
            i = j
        else: i += 1
json.dump(runs, open("pr2/runs.json", "w"), indent=0, ensure_ascii=False)
tot = sum(r["d"] for r in runs)
print(len(runs), "runs, total", round(tot, 2), "s; removable if trimmed to 0.07:", round(sum(max(0, r["d"] - 0.07) for r in runs), 2))
for r in runs: print(f'{r["k"]:2d} {r["s"]:7.2f}-{r["e"]:7.2f} {r["d"]:.2f} {r["kind"]:8s} br{r["breath"]:.2f}  {r["ctx"]}')
