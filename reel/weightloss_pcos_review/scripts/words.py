"""Caption words (Roman Urdu) for the weight-loss review, timed in OUTPUT seconds of n1/work/edl.json.
Times come from whisper word timings: 's' = source seconds (piece-by-piece transcription), 'e1' = output seconds
of the first edit (edl_v1.json, re-transcribed in context). Both go through source time onto the current edit.
-> n1/work/words_out.json  [{s, e, w, lab}]"""
import json
FPS = 30
edl = json.load(open("n1/work/edl.json")); e1 = json.load(open("n1/work/edl_v1.json"))
def dur(p): return round((p["src_out"] - p["src_in"]) * FPS) / FPS
def e1_to_src(t, lab):
    for p in e1:
        if p["lab"] == lab and p["out_in"] - 1e-3 <= t <= p["out_in"] + dur(p) + 1e-3: return p["src_in"] + t - p["out_in"]
    ps = [p for p in e1 if p["lab"] == lab]; best = min(ps, key=lambda p: min(abs(t - p["out_in"]), abs(t - p["out_in"] - dur(p))))
    return best["src_in"] if t < best["out_in"] else best["src_out"]
def src_to_out(t, labs):
    ps = [p for p in edl if p["lab"] in labs]
    for p in ps:
        if p["src_in"] - 1e-3 <= t <= p["src_in"] + dur(p) + 1e-3: return p["out_in"] + t - p["src_in"]
    nxt = [p for p in ps if p["src_in"] > t]
    return nxt[0]["out_in"] if nxt else ps[-1]["out_in"] + dur(ps[-1]) - 0.1

S = "s"; E = "e1"
SPEC = [
 ("H1", S, [(13.75, "Main"), (13.97, "yehi"), (14.27, "soch"), (14.55, "karti,"), (14.87, "pata"), (15.01, "nahi"), (15.19, "mera"),
            (15.45, "weight"), (15.71, "loss"), (15.89, "hoga"), (16.27, "ya"), (16.47, "nahi?")]),
 ("H2", S, [(36.52, "First"), (36.66, "month"), (36.84, "mein"), (36.97, "mera"), (37.18, "5–6"), (37.92, "kgs"), (38.22, "weight"),
            (38.80, "lose"), (39.02, "hua"), (39.20, "hai!")]),
 ("Q1", S, [(5.39, "Aap"), (5.85, "jab"), (6.07, "mere"), (6.25, "paas"), (6.37, "aaye"), (6.57, "thay,"), (6.75, "to"), (7.47, "aap"),
            (8.05, "ne"), (8.85, "kya"), (9.11, "socha"), (9.33, "tha?")]),
 ("A1", S, [(13.75, "Main"), (13.97, "yehi"), (14.27, "soch"), (14.55, "karti,"), (14.87, "pata"), (15.01, "nahi"), (15.19, "mera"),
            (15.45, "weight"), (15.71, "loss"), (15.89, "hoga"), (16.27, "ya"), (16.47, "nahi.")]),
 ("A1b", S, [(23.00, "Phir"), (24.02, "matlab"), (24.28, "kaafi"), (24.60, "positive"), (25.02, "response"), (25.50, "hai"),
             (26.95, "injection"), (27.56, "ka.")]),
 ("Q2", S, [(33.96, "Aur"), (34.06, "kitna"), (34.37, "weight"), (34.60, "lose"), (34.80, "hua"), (34.98, "aap"), (35.12, "ka"),
            (35.20, "pehle"), (35.43, "mahine"), (35.70, "mein?")]),
 ("A2", S, [(36.52, "First"), (36.66, "month"), (36.84, "mein"), (36.97, "mera"), (37.18, "5–6"), (37.92, "kgs"), (38.22, "weight"),
            (38.80, "lose"), (39.02, "hua"), (39.20, "hai.")]),
 ("A2b", S, [(40.09, "Diet"), (40.36, "se"), (40.50, "bhi,"), (40.80, "injection"), (41.66, "se"), (41.80, "bhi.")]),
 ("A3", S, [(42.88, "Mera"), (43.18, "sleep"), (43.42, "cycle"), (43.72, "acha"), (44.04, "ho"), (44.10, "gaya,"), (44.32, "mere"),
            (44.58, "hormones"), (45.00, "balance"), (45.38, "hona"), (45.56, "start"), (45.86, "ho"), (45.96, "gaye."), (46.22, "Mera"),
            (47.08, "cycle"), (47.56, "irregular"), (48.16, "tha,"), (48.38, "woh"), (48.44, "regular"), (48.86, "ho"), (48.98, "gaya.")]),
 ("Q4", S, [(50.65, "Aur"), (50.87, "aap"), (51.03, "ko"), (51.29, "PCOS"), (51.85, "ka"), (51.95, "issue"), (52.15, "tha?")]),
 ("A4", E, [(31.64, "Ji"), (31.90, "ji,"), (32.00, "PCOS"), (32.46, "ka"), (32.56, "issue"), (32.74, "tha,"), (32.94, "jis"), (33.14, "ki"),
            (33.26, "wajah"), (33.40, "se"), (33.66, "mera"), (33.80, "cycle"), (34.18, "irregular"), (34.68, "tha.")]),
 ("Q5", E, [(34.80, "Aap"), (34.86, "ki"), (35.06, "family"), (35.38, "members"), (35.70, "ne"), (35.80, "kuch"), (36.30, "change"),
            (36.62, "dekha"), (36.82, "aap"), (36.94, "mein?")]),
 ("A5", E, [(37.18, "Ji,"), (37.52, "mere"), (38.04, "in-laws"), (38.36, "ne"), (38.44, "bhi"), (38.68, "bohat"), (38.76, "saara"),
            (39.02, "change"), (39.28, "dekha"), (39.58, "hai,"), (39.72, "meri"), (39.94, "mama"), (40.26, "aur"), (40.34, "sisters"),
            (40.78, "aur"), (40.90, "aisa"), (41.14, "sab"), (41.28, "keh"), (41.44, "rahe"), (41.60, "hain,"), (41.68, "aap"), (41.86, "ki"),
            (42.04, "body"), (42.24, "shape"), (42.52, "mein"), (42.64, "aana"), (42.84, "start"), (43.20, "ho"), (43.30, "gayi"),
            (43.52, "hai."), (43.70, "Pehle"), (43.92, "aisa"), (44.22, "fluffy"), (44.60, "sa"), (44.74, "face"), (44.98, "tha,"),
            (45.18, "fluffy"), (45.50, "fluffy"), (45.80, "body"), (46.06, "thi,"), (46.32, "woh"), (46.56, "body"), (47.02, "bilkul"),
            (47.36, "shape"), (47.60, "mein"), (47.72, "aati"), (47.86, "ja"), (47.98, "rahi"), (48.10, "hai.")]),
 ("Q6", E, [(48.24, "Aap"), (48.40, "kya"), (48.52, "recommend"), (48.84, "karti"), (49.00, "hain?")]),
 ("A6", E, [(49.38, "Main"), (49.52, "sab"), (49.84, "ko"), (49.92, "ye"), (50.04, "recommend"), (50.58, "karungi"), (50.88, "ke"),
            (51.00, "woh"), (51.10, "aap"), (51.32, "ke"), (51.46, "paas"), (51.70, "visit"), (51.92, "karein,"), (52.22, "aur"),
            (52.32, "apna"), (52.56, "weight"), (52.76, "lose"), (53.00, "karein.")]),
 # doctor to the husband, and the husband's answer: source seconds from whisper word timings of the cut (in context)
 ("Q7", S, [(92.52, "Aap"), (92.83, "ko"), (93.02, "baqi"), (93.51, "jo"), (93.88, "families"), (94.75, "hain,"), (94.85, "jin"),
            (95.16, "ka"), (95.23, "weight"), (95.52, "zyada"), (95.80, "hai,"), (95.90, "un"), (96.51, "ke"), (96.70, "miyan"),
            (96.96, "ko"), (97.08, "kya"), (97.28, "recommend"), (97.61, "karenge?")]),
 ("H7", S, [(100.44, "Apni"), (100.97, "biwi"), (101.20, "ko"), (101.33, "khoobsurat"), (101.78, "dekhna"), (102.05, "chahte"),
            (102.43, "hain,"), (102.59, "ya"), (102.87, "apne"), (103.05, "ghar"), (103.38, "walon"), (103.56, "ko"),
            (103.66, "khoobsurat"), (103.89, "dekhna"), (104.23, "chahte"), (104.47, "hain.")]),
]
out = []
for lab, mode, ws in SPEC:
    labs = [p for p in edl if p["lab"] == lab]; lab_end = labs[-1]["out_in"] + dur(labs[-1])
    ts = []
    for t, w in ws:
        src = t if mode == S else e1_to_src(t, lab)
        ts.append((round(src_to_out(src, [lab]), 3), w))
    for k, (t, w) in enumerate(ts):
        e = ts[k + 1][0] if k + 1 < len(ts) else lab_end - 0.02
        out.append(dict(s=t, e=round(max(e, t + 0.08), 3), w=w, lab=lab))
out.sort(key=lambda x: x["s"])
for a, b in zip(out, out[1:]):
    if b["s"] < a["s"] + 0.04: b["s"] = round(a["s"] + 0.04, 3)
    a["e"] = min(a["e"], b["s"])
json.dump(out, open("n1/work/words_out.json", "w"), indent=0, ensure_ascii=False)
for lab in dict.fromkeys(w["lab"] for w in out):
    print(lab, " ".join(f"{w['s']:.2f}:{w['w']}" for w in out if w["lab"] == lab))
