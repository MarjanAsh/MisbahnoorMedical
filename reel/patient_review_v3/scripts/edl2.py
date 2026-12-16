"""Tighter EDL for the patient-review re-edit.
Starts from the approved content cut (work/edl.json) and removes, inside it:
 - every pause / breath run >= 0.12 s, leaving 0.04 s of air on each side (pr2/runs.json)
 - the middle of strongly held (stretched) vowels >= 0.45 s, leaving ~0.26 s of the vowel (pr2/held.json)
All boundaries on the 1/30 s video grid. Writes pr2/work/edl.json and pr2/work/words_out.json."""
import json, math, numpy as np
FPS = 30
old = json.load(open("work/edl.json"))
runs = json.load(open("pr2/runs.json")); held = json.load(open("pr2/held.json"))
Z = np.load("pr2/f0.npz"); F0 = Z["F0"]
up = lambda t: math.ceil(t * FPS - 1e-6) / FPS
dn = lambda t: math.floor(t * FPS + 1e-6) / FPS
rem = []
for r in runs:
    if r["d"] < 0.12: continue
    a, b = r["s"] + 0.04, r["e"] - 0.04
    if r["kind"] == "edge-in": a = r["s"]            # leading air of a piece: trim from the piece start
    if r["kind"] == "edge-out": b = r["e"]           # trailing air: trim to the piece end
    a, b = up(a), dn(b)
    if b - a >= 2 / FPS - 1e-6: rem.append((a, b, "pause"))
SKIP = (41.33, 129.47)   # QA: these held spans cover a word boundary ("main|aath", "hoon|main") -> not cut
for s, e, d, f0, ctx in held:
    if d < 0.45 or any(abs(s - k) < 0.02 for k in SKIP): continue
    r = d - 0.26; c = (s + e) / 2
    # pick frame-grid cut points near the centre whose f0 match best
    best = None
    for a in np.arange(dn(c - r / 2) - 2 / FPS, dn(c - r / 2) + 3 / FPS, 1 / FPS):
        b = a + round(r * FPS) / FPS
        fa, fb = F0[int(a * 100)], F0[int(b * 100)]
        if fa <= 0 or fb <= 0 or a < s + 0.1 or b > e - 0.1: continue
        sc = abs(fa - fb) / fa
        if best is None or sc < best[0]: best = (sc, round(a, 4), round(b, 4), fa, fb)
    if best:
        rem.append((best[1], best[2], "held"))
        print(f"held {s:.2f}-{e:.2f} cut {best[1]:.3f}-{best[2]:.3f} f0 {best[3]:.0f}->{best[4]:.0f}  {ctx}")
# v3 review: the doctor's question was said twice ("Acha, mujhe ye batayein, | sab se pehle ... batayein") and
# "last night" twice ("second day, last night phir ... to last night taqreeban"). Cut the first of each, at quiet frames.
EXTRA = [(12.5333, 13.6667), (36.3333, 37.0)]
for a, b in EXTRA: rem.append((a, b, "repeat"))
rem.sort()
# subtract removals from the old kept pieces
pieces = []
for p in old:
    segs = [(p["src_in"], p["src_out"])]
    for a, b, _ in rem:
        nxt = []
        for x, y in segs:
            if b <= x or a >= y: nxt.append((x, y)); continue
            if a > x: nxt.append((x, a))
            if b < y: nxt.append((b, y))
        segs = nxt
    for x, y in segs:
        if y - x >= 2 / FPS - 1e-6: pieces.append((round(x, 4), round(y, 4), p["i"], p["j"]))
out = []; o = 0.0
for x, y, i, j in pieces:
    out.append(dict(src_in=x, src_out=y, out_in=round(o, 4), i=i, j=j)); o += round((y - x) * FPS) / FPS
json.dump(out, open("pr2/work/edl.json", "w"), indent=1)
print(f"{len(old)} -> {len(out)} pieces; speech {old[-1]['out_in'] + old[-1]['src_out'] - old[-1]['src_in']:.2f} -> {o:.2f} s; removals {len(rem)}")

def old_out_to_src(t):
    for p in old:
        d = p["src_out"] - p["src_in"]
        if p["out_in"] - 1e-3 <= t <= p["out_in"] + d + 1e-3: return p["src_in"] + t - p["out_in"]
def src_to_new(t, side):
    for p in out:
        if p["src_in"] - 1e-3 <= t <= p["src_out"] + 1e-3: return p["out_in"] + t - p["src_in"]
    if side == "s":
        nxt = [p for p in out if p["src_in"] > t]; return nxt[0]["out_in"] if nxt else None
    prv = [p for p in out if p["src_out"] < t]; return prv[-1]["out_in"] + prv[-1]["src_out"] - prv[-1]["src_in"] if prv else None
wo = []
for w in json.load(open("work/words_out.json")):
    ss, se = old_out_to_src(w["s"]), old_out_to_src(w["e"])
    if any(a - 0.02 <= (ss + se) / 2 <= b + 0.02 for a, b in EXTRA): continue      # words of the removed repeats
    s = src_to_new(ss, "s"); e = src_to_new(se, "e")
    if e is None or e < s + 0.05: e = s + 0.12
    wo.append(dict(s=round(s, 3), e=round(e, 3), w=w["w"], src=w["src"]))
wo[0]["w"] = wo[0]["w"][:1].upper() + wo[0]["w"][1:]
json.dump(wo, open("pr2/work/words_out.json", "w"), indent=0, ensure_ascii=False)
