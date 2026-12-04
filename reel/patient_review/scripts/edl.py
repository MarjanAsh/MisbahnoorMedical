"""Edit decision list for the MNMC diabetes/appendix testimonial.
Pieces are word-index ranges into the whisper large-v3 (ur) word list; cut points are snapped
to the quietest 10 ms frame near each word boundary, then to a video frame (1/30 s).
Writes edl.json (pieces in source/output time) and words_out.json (roman words, output time)."""
import json, sys, numpy as np
W = sys.argv[1]  # work dir
d = json.load(open(f"{W}/asr_ur_large.json"))
words = [w for s in d for w in s["words"]]
db = np.load(f"{W}/db.npy")
dbs = np.convolve(db, np.ones(3) / 3, "same")
FPS = 30

# roman spelling per kept word index (checked by hand against the Urdu transcript)
R = {}
def put(i0, txt):
    for k, t in enumerate(txt.split("|")):
        R[i0 + k] = t
put(24, "Acha,|mujhe|ye|batayein,|sab|se|pehle|to|aap|apni|sugar|ke|baare|mein|batayein.")
put(41, "Meri|sugar|taqreeban|dhai|saal|pehle|diagnose|hui|thi,|to|kisi|doctor|se|medicine|li,|to|mujhe|aah|aaram|nahi|tha|aa raha.")
put(63, "To|Doctor|sahab|se|main|maine|-|phir|aaj|se|do|din|pehle|consult|kiya.")
put(78, "Doctor|sahab|ne|mujhe|pehle|din|ek|medicine|di,|us|se|mujhe|aaram|aaya.|Aur|second|day,|last|night|phir|Doctor|sahab|ne|medicine|change|kar|ke|di,|to|last|night|taqreeban|main|8–10|-|mahine|baad|bare|sukoon|ki|neend|soya|hoon.")
put(122, "I'm|thankful|to|Doctor|sahab|ke|aap|ke|paas|aaya|main,|aap|ne|bari|achi|medicine|prescribe|ki|hai.")
put(214, "Ye|Ali|Town|Station|ke|qareeb|hai,|ye|societies|hain|kaafi|zyada,|to|aap|kya|recommend|karte|hain|in|ko?")
put(251, "August|mein|meri|beti|ka")
put(266, "appendix|diagnose|hua|tha.|To|phir")
put(273, "kuch|aas|paas|ke|hos-|pitals|mein|gaya,|to|mujhe|udhar|satis-|faction|nahi|hui.|Emergency|ki|situation|bhi|thi.")
put(305, "To|main|ne|phir|idhar|beti|ko|le|ke aaya.")
put(317, "Aap|ke|Dr.|Umar|ne|bara|cooperate|kiya,|aur|sara|assess|kar|ke|to|bara|urgently|operate|kiya.")
put(335, "Us|se|pehle|main|ne|kaha|ji,|mujhe|pehle|operation|theater|dikhayein|ge.|Main|ne|operation|theater|dekha,|to|then|I|became|satisfied.")
put(359, "Baqi|tamam|sahuliyat|achi|hain|idhar.")
put(365, "Phir|abhi|paanch|din|pehle|apne|father|ko|le|ke|aaya|hoon|main,|un|ki|bari|tabiyat|kharab,|he|is|83|-|years|old.")
put(406, "To|bara|acha|aap|ke|staff|ne|idhar|deal|kiya,|aap|ke|doctors|bare|achay|idhar.")
put(424, "To|the|core|of|my|heart|I|am|satisfied|from|the|services|you|provided,|your|very|well|trained|staff|here|you|have.")
put(453, "Jazak|Allah,|thank|you|so|much.")
# merged tokens: second half becomes "-" (not captioned; first half carries the whole word)
R[67] = "maine"; R[68] = "-"; R[121] = "Aur"; R[221] = "idhar"; R[382] = "kharab thi,"
for a, txt in [(277, "hospitals"), (284, "satisfaction"), (306, "maine"), (338, "maine"), (348, "Maine")]:
    R[a] = txt; R[a + 1] = "-"

# kept pieces: (first word idx, last word idx, in override, out override)  overrides in source seconds,
# set where the energy profile showed whisper's word edges were off (checked with a QA transcription of the cut)
PIECES = [
    (24, 38, None, None),                       # A  doctor: hook question
    (41, 51, None, 21.6333), (52, 57, 22.2333, None),   # B sugar history (long "kisi.. doctor" pause, "aah" removed)
    (59, 77, None, None),                       #    aaram nahi tha aa raha. To Doctor sahab se maine phir aaj se do din pehle consult kiya
    (78, 121, None, 44.9333),                      #    first day / second day / 8-10 mahine baad sukoon ki neend .. aur
    (122, 140, 45.50, None),                    #    I'm thankful .. achi medicine prescribe ki hai
    (214, 233, None, None),                     # C  doctor: Ali Town Station, societies, recommend?
    (251, 255, None, 89.5667), (266, 271, None, None), (273, 292, None, None),  # D daughter
    (305, 313, None, None), (317, 334, None, None), (335, 357, None, 123.8667),
    (359, 388, 124.7667, None),                 # E  baqi sahuliyat .. father, 83 years old
    (406, 421, None, None),                     #    staff and doctors
    (424, 445, None, 153.2667), (453, 458, None, None),  # F closing
]

def quiet(a, b):
    """quietest 10 ms frame in [a, b]"""
    i0, i1 = max(0, int(a * 100)), int(b * 100)
    if i1 <= i0: return a
    k = int(np.argmin(dbs[i0:i1])); return (i0 + k) / 100 + 0.005

def frame(t): return round(t * FPS) / FPS

pieces = []
for i, j, oi, oo in PIECES:
    ws, we = words[i]["s"], words[j]["e"]
    prev_e = words[i - 1]["e"] if i > 0 else 0
    next_s = words[j + 1]["s"] if j + 1 < len(words) else we + 1
    a = oi if oi is not None else quiet(max(prev_e - 0.02, ws - 0.22), ws + 0.04)
    b = oo if oo is not None else quiet(we - 0.04, min(next_s + 0.02, we + 0.22))
    a = frame(a); b = frame(b)
    if pieces: assert a >= pieces[-1][1] - 1e-6, f"overlap at {a}"
    pieces.append([a, b, i, j])

# compress long internal pauses (> 0.5 s of low energy) to 0.24 s
thr = np.percentile(db, 10) + 9
final = []
for a, b, i, j in pieces:
    cur = a; t = int(a * 100) + 5
    while t < int(b * 100) - 5:
        if dbs[t] < thr:
            u = t
            while u < int(b * 100) and dbs[u] < thr: u += 1
            if (u - t) / 100 > 0.5:
                cut_a, cut_b = frame(t / 100 + 0.12), frame(u / 100 - 0.12)
                final.append([cur, cut_a, i, j]); cur = cut_b
            t = u
        else: t += 1
    final.append([cur, b, i, j])

out = []; o = 0.0
for a, b, i, j in final:
    out.append(dict(src_in=a, src_out=b, out_in=round(o, 4), i=i, j=j)); o += b - a
json.dump(out, open(f"{W}/edl.json", "w"), indent=1)

def o_of(t):
    for p in out:
        if p["src_in"] - 1e-3 <= t < p["src_out"] + 1e-3:
            return p["out_in"] + t - p["src_in"]
    return None

wo = []
for i, j, _, _ in PIECES:
    for k in range(i, j + 1):
        txt = R.get(k)
        if txt is None or txt in ("-", "aah"): continue
        w = words[k]
        s = o_of(max(w["s"], [p for p in out if p["i"] == i][0]["src_in"]))
        if s is None:
            # word start fell inside a removed pause: use the next piece start
            nxt = [p for p in out if p["src_in"] >= w["s"] - 1e-3]
            s = nxt[0]["out_in"] if nxt else None
        e = o_of(min(w["e"], max(p["src_out"] for p in out if p["i"] == i) - 0.01))
        if s is None: continue
        if e is None or e < s: e = s + 0.25
        wo.append(dict(s=round(s, 3), e=round(e, 3), w=txt, src=round(w["s"], 2)))
json.dump(wo, open(f"{W}/words_out.json", "w"), indent=0, ensure_ascii=False)
print(f"{len(out)} pieces, total {o:.2f}s, {len(wo)} words")
for p in out: print(f"  {p['src_in']:7.3f}-{p['src_out']:7.3f} -> {p['out_in']:6.2f}  ({p['src_out']-p['src_in']:.2f}s) w{p['i']}-{p['j']}")
