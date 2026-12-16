"""Captions + graphics (ASS) and timeline for the MNMC weight-loss / PCOS patient review (1-minute reel).
Same look as the patient-review reel v3 (white captions, sky-blue keywords, white chips, stat tiles, brand tag,
doctor ticker, navy end card) with 3D icons (Microsoft Fluent Emoji 3D, MIT) in place of every emoji glyph.
Hook (0 .. HOOK): the patient's doubt line, a flash, then her first-month result as a counted stat.
All times are OUTPUT seconds of WORKDIR/edl.json.   Usage: python3 -I make_ass.py WORKDIR"""
import json, sys
from PIL import ImageFont
W = sys.argv[1]
FONTS = '/usr/share/fonts/opentype/inter/'
_ff = {}
def text_w(text, face, fs):
    if face not in _ff: _ff[face] = ImageFont.truetype(FONTS + face + '.otf', 100)
    return _ff[face].getlength(text) * fs / 100 / 1.21
def ts(t):
    t = max(t, 0); cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
edl = json.load(open(f"{W}/edl.json"))
def dur(p): return round((p["src_out"] - p["src_in"]) * 30) / 30
END = round(edl[-1]["out_in"] + dur(edl[-1]), 4)
HOOK = round(max(p["out_in"] + dur(p) for p in edl if p["sec"] == "hook"), 4)
ED = 5.5; TOTAL = round(END + ED, 4)
SEC = {}
for p in edl:
    a, b = SEC.get(p["lab"], (99, 0)); SEC[p["lab"]] = (min(a, p["out_in"]), max(b, p["out_in"] + dur(p)))

words = json.load(open(f"{W}/words_out.json"))
def at(w, lab, k=0):
    """output time of the k-th occurrence of word w in section lab"""
    hits = [x for x in words if x["lab"] == lab and x["w"].lower().strip(",.?!") == w.lower()]
    return hits[k]["s"]

KEY = {"weight", "loss", "lose", "5–6", "kgs", "injection", "positive", "diet", "sleep", "hormones", "balance", "regular",
       "pcos", "change", "shape", "recommend", "visit", "family", "in-laws", "families", "khoobsurat", "biwi"}
def norm(w): return w.lower().strip(",.?!")
def iskey(w): return norm(w) in KEY

bounds = [p["out_in"] for p, q in zip(edl[1:], edl[:-1]) if p["lab"] != q["lab"]]
groups = []; cur = []; budget = 0
for w in words:
    c = len(w["w"]) * (1.9 if iskey(w["w"]) else 1.0)
    gap = cur and (w["s"] - cur[-1]["e"] > 0.40)
    cut = cur and any(cur[-1]["s"] < x <= w["s"] + 0.02 for x in bounds)
    if cur and (len(cur) >= 4 or budget + c > 28 or gap or cut):
        groups.append(cur); cur = []; budget = 0
    cur.append(w); budget += c + 1
    if w["w"][-1] in ".?,!": groups.append(cur); cur = []; budget = 0
if cur: groups.append(cur)
def _w(g): return sum(text_w(x["w"].upper(), "Inter-Black", (116 if len(norm(x["w"])) <= 9 else 98) if iskey(x["w"]) else 54) + 30 for x in g)
merged = []
for g in groups:
    if (merged and len(g) == 1 and len(norm(g[0]["w"])) <= 5 and merged[-1][-1]["w"][-1] not in ".?!" and len(merged[-1]) <= 4
            and g[0]["s"] - merged[-1][-1]["e"] < 0.3 and not any(merged[-1][-1]["s"] < x <= g[0]["s"] + 0.02 for x in bounds)
            and _w(merged[-1] + g) <= 960):
        merged[-1] = merged[-1] + g
    else: merged.append(g)
groups = merged
merged = []; skip = False
for gi, g in enumerate(groups):
    if skip: skip = False; continue
    nx = groups[gi + 1] if gi + 1 < len(groups) else None
    if (nx and len(g) == 1 and g[0]["w"][-1] not in ".?,!" and len(nx) <= 3 and nx[0]["s"] - g[0]["e"] < 0.3
            and not any(g[0]["s"] < x <= nx[0]["s"] + 0.02 for x in bounds) and _w(g + nx) <= 960):
        merged.append(g + nx); skip = True
    else: merged.append(g)
groups = merged

BLUE = "&HF3C031&"; NAVY = "&H331905&"; NAVY2 = "&H3A1F0B&"; WHITE = "&HFFFFFF&"
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,54,&H00FFFFFF,&H00FFFFFF,&H00331905,&H60000000,0,0,0,0,100,100,0,0,1,3,3,2,40,40,0
Style: G,Inter Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0
Style: T,Inter Black,60,&H00FFFFFF,&H00FFFFFF,&H00331905,&H70000000,0,0,0,0,100,100,0,0,1,0,3,5,40,40,0
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
tl = dict(HOOK=HOOK, END=END, TOTAL=TOTAL, broll=[], cards=[], chips=[], icons=[], leaks=[], whoosh=[], pop=[], tick=[], ding=[], impact=[])

# ---------- captions ----------
CAP_Y, MAXW, NF = 1415, 960, 54
def ksize(w): return 116 if len(norm(w)) <= 9 else 98
def gwidth(g):
    return sum(text_w(x["w"].upper(), "Inter-Black", ksize(x["w"]) if iskey(x["w"]) else NF) + text_w("   ", "Inter-Black", NF) for x in g)
POP = "\\fscx55\\fscy55\\t(0,110,\\fscx110\\fscy110)\\t(110,190,\\fscx100\\fscy100)"
for gi, g in enumerate(groups):
    sc = min(1.0, MAXW / gwidth(g))
    gend = min(g[-1]["e"] + 0.25, groups[gi + 1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.4)
    gend = min(gend, END - 0.05)
    def fmt(w, new, vis=True):
        fs = round((ksize(w["w"]) if iskey(w["w"]) else NF) * sc)
        if not vis: return "{\\alpha&HFF&\\fs%d}" % fs + w["w"].upper()
        base = "{\\fs%d\\c%s\\bord5\\3c%s\\shad4" % (fs, BLUE, NAVY) if iskey(w["w"]) else "{\\fs%d\\c&HFFFFFF&\\bord3\\shad3" % fs
        return base + (POP if new else "") + "}" + w["w"].upper() + "{\\r}"
    sp = "{\\fs%d}\\h \\h" % round(NF * sc)
    for k, w in enumerate(g):
        st = w["s"]; en = g[k + 1]["s"] if k + 1 < len(g) else gend
        if en <= st: en = st + 0.05
        txt = sp.join([fmt(x, x is w) for x in g[:k + 1]] + [fmt(x, False, False) for x in g[k + 1:]])
        ev.append(f"Dialogue: 5,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\an2\\pos(540,{CAP_Y})}}{txt}")

def rr(x, y, w, h, r):
    k = 0.5523 * r
    return (f"m {x+r} {y} l {x+w-r} {y} b {x+w-r+k} {y} {x+w} {y+r-k} {x+w} {y+r} l {x+w} {y+h-r} "
            f"b {x+w} {y+h-r+k} {x+w-r+k} {y+h} {x+w-r} {y+h} l {x+r} {y+h} b {x+r-k} {y+h} {x} {y+h-r+k} {x} {y+h-r} "
            f"l {x} {y+r} b {x} {y+r-k} {x+r-k} {y} {x+r} {y}")
def rect(x, y, w, h): return f"m {x} {y} l {x+w} {y} l {x+w} {y+h} l {x} {y+h}"
def icon(name, a, b, x, y, size, anim="pop"):
    tl["icons"].append(dict(name=name, a=round(a, 3), b=round(b, 3), x=int(x), y=int(y), size=int(size), anim=anim))

def label(a, b, y, text, fs=40, sp=6, face="Inter-Bold", layer=7, fad="200,200", extra=""):
    """white letter-spaced label on a navy pill, so it reads on the white wall"""
    w = int(text_w(text, face, fs) + sp * (len(text) - 1) * 0.83) + 64; h = int(fs * 1.55); x = 540 - w // 2; y0 = y - h // 2
    fn = "\\fnInter\\b1" if face == "Inter-Bold" else "\\fnInter SemiBold"
    ev.append(f"Dialogue: {layer-1},{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\alpha&H30&\\bord2\\3c{BLUE}\\3a&H60&\\fad({fad})\\p1}}{rr(x,y0,w,h,h//2)}{{\\p0}}")
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an5\\pos(540,{y+2}){fn}\\fs{fs}\\fsp{sp}\\shad0\\fad({fad}){extra}}}{text}")

# ---------- brand tag ----------
BA, BB = 0.3, END - 0.05
ev.append(f"Dialogue: 2,{ts(BA)},{ts(BB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\alpha&H40&\\bord2\\3c{BLUE}\\3a&H90&\\fad(300,250)\\p1}}{rr(36,104,396,96,28)}{{\\p0}}")
ev.append(f"Dialogue: 3,{ts(BA)},{ts(BB)},T,,0,0,0,,{{\\an4\\pos(150,146)\\fs34\\shad2\\4a&H80&\\fad(300,250)}}MISBAH NOOR")
ev.append(f"Dialogue: 3,{ts(BA)},{ts(BB)},T,,0,0,0,,{{\\an4\\pos(151,182)\\fnInter\\b1\\fs21\\fsp5\\c{BLUE}\\shad2\\4a&H80&\\fad(300,250)}}MEDICAL COMPLEX")
tl["brand"] = dict(a=BA, b=BB, x=52, y=118, w=88)

def flash(t, peak="&H00&", out=260):
    ev.append(f"Dialogue: 9,{ts(t-0.04)},{ts(t+out/1000+0.05)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&HFFFFFF&\\alpha&HFF&\\t(0,40,\\alpha{peak})\\t(40,{out},\\alpha&HFF&)\\p1}}{rect(0,0,1080,1920)}{{\\p0}}")

# ---------- HOOK 1: the doubt (desaturated in build) ----------
H1a, H1b = SEC["H1"]; H2a, H2b = SEC["H2"]
tl["H1A"] = round(H1a, 4)
if H1a > 0.5:                                    # the husband opens the reel: a soft flash and a whoosh into the grey doubt line
    flash(H1a, "&H50&", 240); tl["whoosh"].append(H1a - 0.30); tl["leaks"].append(H1a)
HA, HB = H1a + 0.05, H1b - 0.04
label(HA, HB, 346, "SHURU MEIN SOCHA THA...", 36, 7, fad="200,120")
bx, by, bw, bh = 150, 392, 780, 214
ev.append(f"Dialogue: 6,{ts(HA+0.12)},{ts(HB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\alpha&H48&\\fad(150,120)\\clip({bx-4},{by-4},{bx-4},{by+bh+4})\\t(0,260,\\clip({bx-4},{by-4},{bx+bw+4},{by+bh+4}))\\p1}}{rect(bx,by,bw,bh)}{{\\p0}}")
ev.append(f"Dialogue: 6,{ts(HA+0.12)},{ts(HB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\alpha&H20&\\fad(150,120)\\clip({bx-4},{by-4},{bx-4},{by+bh+4})\\t(0,260,\\clip({bx-4},{by-4},{bx+bw+4},{by+bh+4}))\\p1}}"
          f"{rect(bx,by,bw,3)} {rect(bx,by+bh-3,bw,3)} {rect(bx,by,3,bh)} {rect(bx+bw-3,by,3,bh)}{{\\p0}}")
for hx, hy in ((bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)):
    ev.append(f"Dialogue: 7,{ts(HA+0.30)},{ts(HB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{WHITE}\\bord2\\3c{BLUE}\\fad(120,120)\\p1}}{rect(hx-9,hy-9,18,18)}{{\\p0}}")
L1, L2 = "WEIGHT LOSS", "HOGA YA NAHI?"
fsh = int(min(112, (bw - 70) / (text_w(L2, "Inter-Black", 1))))
cy0 = by + bh // 2
ev.append(f"Dialogue: 7,{ts(HA+0.22)},{ts(HB)},T,,0,0,0,,{{\\an5\\pos(540,{cy0-fsh*0.50:.0f})\\fs{fsh}\\c&HFFFFFF&\\bord5\\3c{NAVY}\\shad4\\fad(0,120)"
          f"\\org(540,{cy0})\\fscx55\\fscy55\\t(0,170,\\fscx106\\fscy106)\\t(170,280,\\fscx100\\fscy100)}}{L1}")
ev.append(f"Dialogue: 7,{ts(at('hoga','H1'))},{ts(HB)},T,,0,0,0,,{{\\an5\\pos(540,{cy0+fsh*0.52:.0f})\\fs{fsh}\\c{BLUE}\\bord5\\3c{NAVY}\\shad4\\fad(0,120)"
          f"\\org(540,{cy0+fsh*0.52:.0f})\\fscx50\\fscy50\\t(0,150,\\fscx110\\fscy110)\\t(150,260,\\fscx100\\fscy100)}}{L2}")
icon("thought_balloon", HA + 0.45, HB, bx + bw - 26, by - 18, 150)
tl["tick"] += [HA + 0.12]; tl["pop"] += [HA + 0.45, at("hoga", "H1")]

# ---------- flash into HOOK 2: the result ----------
flash(H2a, "&H00&", 280); tl["impact"].append(H2a); tl["whoosh"].append(H2a - 0.30)
def icon_tile(a, b, cx, cy, iname, isz=104):
    s = 128; x, y = cx - s // 2, cy - s // 2; org = f"\\org({cx},{cy})"
    pop = "\\fscx60\\fscy60\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)"
    ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\alpha&H60&\\blur14\\fad(150,200){org}{pop}\\p1}}{rr(x-6,y-6,s+12,s+12,34)}{{\\p0}}")
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\bord3\\3c{BLUE}\\fad(150,200){org}{pop}\\p1}}{rr(x,y,s,s,30)}{{\\p0}}")
    icon(iname, a + 0.06, b, cx, cy, isz)
def big(a, b, y, text, fs, layer=7, extra="", col=None):
    col = col or BLUE
    ev.append(f"Dialogue: {layer-1},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{fs}\\c{col}\\alpha&H70&\\bord10\\3c{col}\\3a&HA0&\\blur12\\shad0\\fad(0,200){extra}}}{text}")
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{fs}\\c{col}\\bord6\\3c{NAVY}\\shad5\\fad(0,200){extra}}}{text}")
SA, SB = H2a + 0.04, H2b - 0.06; LAND = at("5–6", "H2")
icon_tile(SA, SB, 540, 362, "chart_decreasing")
label(SA + 0.10, SB, 488, "PEHLE HI MAHINE MEIN", 40, 4)
steps_ = ["1 KG", "2 KG", "3 KG", "4 KG"]
for i, v in enumerate(steps_):
    t1 = SA + 0.12 + (LAND - SA - 0.12) * i / len(steps_); t2 = SA + 0.12 + (LAND - SA - 0.12) * (i + 1) / len(steps_)
    big(t1, t2, 622, v, 176, extra="\\fad(0,0)")
big(LAND, SB, 622, "5–6 KG", 176, extra="\\org(540,622)\\fscx114\\fscy114\\t(0,180,\\fscx100\\fscy100)")
label(at('weight', 'H2'), SB, 748, "WEIGHT LOSS", 38, 6)
tl["tick"].append(SA + 0.12); tl["ding"].append(LAND)

# ---------- title over the first question ----------
flash(HOOK, "&H60&", 220); tl["leaks"].append(HOOK)
TA, TB = HOOK + 0.12, SEC["Q1"][1] - 0.15
title = "PATIENT REVIEW"; tfs = 50
tw_ = int(text_w(title, "Inter-Black", tfs)); pw = 96 + 22 + tw_ + 48; px = 540 - pw // 2; py = 338
ev.append(f"Dialogue: 6,{ts(TA)},{ts(TB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\alpha&H18&\\bord3\\3c{BLUE}\\fad(200,220)\\org(540,{py+48})\\fscx70\\fscy70\\t(0,180,\\fscx103\\fscy103)\\t(180,280,\\fscx100\\fscy100)\\p1}}{rr(px,py,pw,96,48)}{{\\p0}}")
ev.append(f"Dialogue: 7,{ts(TA+0.10)},{ts(TB)},T,,0,0,0,,{{\\an4\\pos({px+96+22},{py+50})\\fs{tfs}\\shad0\\fad(200,220)}}{title}")
icon("stethoscope", TA + 0.05, TB, px + 54, py + 48, 92)
label(TA + 0.35, TB, py + 146, "Weight Loss  •  PCOS  •  Injection + Diet", 38, 1, face="Inter-SemiBold", fad="220,220")
tl["whoosh"].append(TA - 0.10); tl["pop"].append(TA + 0.35)

# ---------- chips (3D icon, white pill, blue check) ----------
def chip(a, b, iname, text, check=True, y=1252):
    tl["chips"].append(dict(a=round(a, 3), b=round(b, 3), icon=iname, text=text, check=check, y=y)); tl["pop"].append(a)
chip(at("main", "A1") + 0.10, SEC["A1"][1] - 0.08, "thought_balloon", "Shuru mein doubt tha", check=False)
chip(at("positive", "A1b") - 0.10, SEC["A1b"][1] - 0.08, "syringe", "Injection ka positive response")
chip(at("first", "A2"), SEC["A2"][1] - 0.06, "chart_decreasing", "Pehle mahine: 5–6 kg weight loss")
chip(at("diet", "A2b"), SEC["A2b"][1] - 0.06, "green_salad", "Diet + Injection")
chip(at("in-laws", "A5") - 0.10, at("aap", "A5") - 0.05, "house", "Family ne change dekha")
chip(at("woh", "A5", 0) - 0.05, SEC["A5"][1] - 0.06, "sparkles", "Body shape mein aa rahi hai")
chip(at("recommend", "A6") - 0.10, at("visit", "A6") - 0.12, "sports_medal", "Sab ko recommend karungi")
chip(at("visit", "A6") - 0.05, SEC["A6"][1] - 0.06, "round_pushpin", "Ali Town Station, Raiwind Road", check=False)

# ---------- B-roll (stock clips as a card over their own blurred copy) and the clinic photo ----------
def broll(file, a, b, cue=None):
    tl["broll"].append(dict(file=file, a=round(a, 3), b=round(b, 3))); tl["leaks"].append(a); tl["whoosh"].append(a - 0.30)
broll("b_scale.mp4", SEC["Q2"][0], SEC["Q2"][1])                    # "Aur kitna weight lose hua aap ka pehle mahine mein?"
broll("b_food.mp4", SEC["A2b"][0], SEC["A2b"][1])                   # "Diet se bhi, injection se bhi."
broll("b_tape.mp4", at("aap", "A5") - 0.02, at("pehle", "A5") - 0.05)   # "aap ki body shape mein aana start ho gayi hai"
CA = at("visit", "A6") - 0.10
tl["cards"].append(dict(file="c_ext.mov", img="B.png", a=round(CA, 3), b=round(SEC["A6"][1], 3), cw=640, cy=800, pan=[0, 0])); tl["whoosh"].append(CA - 0.30)

# ---------- checklist (A3): three improvements ticked as she says them ----------
A3a, A3b = SEC["A3"]
tl["checklist"] = dict(a=round(A3a + 0.05, 3), b=round(A3b - 0.08, 3), y=300, title="SEHAT MEIN BEHTARI", rows=[
    dict(icon="crescent_moon", text="Sleep cycle acha", show=at("sleep", "A3") - 0.10, tick=at("acha", "A3")),
    dict(icon="balance_scale", text="Hormones balance", show=at("hormones", "A3") - 0.10, tick=at("balance", "A3"))])
tl["whoosh"].append(A3a - 0.25)
for r in tl["checklist"]["rows"]: tl["tick"].append(r["show"]); tl["ding"].append(r["tick"])

# ---------- PCOS stat (Q4 / A4) ----------
Q4a = SEC["Q4"][0]; A4b = SEC["A4b"][1]; PL = at("pcos", "Q4")
PA, PB = Q4a + 0.08, A4b - 0.08
icon_tile(PA, PB, 540, 362, "test_tube")
label(PA + 0.10, PB, 488, "DIAGNOSIS", 40, 6)
big(PL, PB, 610, "PCOS", 176, extra="\\org(540,610)\\fscx50\\fscy50\\t(0,170,\\fscx110\\fscy110)\\t(170,280,\\fscx100\\fscy100)")
SUBT = at("mera", "A4") - 0.05
sub = "Is wajah se cycle irregular tha"; sfs = 40; sw = int(text_w(sub, "Inter-Bold", sfs)) + 70; sx = 540 - sw // 2
ev.append(f"Dialogue: 6,{ts(SUBT)},{ts(PB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&HF4F7F6&\\alpha&H08&\\fad(180,200)\\org(540,722)\\fscx80\\fscy80\\t(0,160,\\fscx100\\fscy100)\\p1}}{rr(sx,694,sw,68,34)}{{\\p0}}")
ev.append(f"Dialogue: 7,{ts(SUBT)},{ts(PB)},T,,0,0,0,,{{\\an5\\pos(540,729)\\fnInter\\b1\\fs{sfs}\\c&H3A1B0E&\\shad0\\fad(180,200)}}{sub}")
tl["tick"] += [PA + 0.10]; tl["ding"].append(PL); tl["pop"].append(SUBT)
chip(at("woh", "A4b") - 0.08, SEC["A4b"][1] - 0.06, "spiral_calendar", "Ab cycle regular ho gaya")   # her cycle, said once, in the PCOS part

# ---------- the husband (Q7 / H7): the doctor asks him, his answer as a points card ----------
Q7a, Q7b = SEC["Q7"]; H7a, H7b = SEC["H7"]
if Q7a > 0.5: flash(Q7a, "&H70&", 220); tl["leaks"].append(Q7a); tl["whoosh"].append(Q7a - 0.30)
TA, TB = Q7a + 0.10, at("apni", "H7") - 0.30          # stays over his opening words, until the points card comes in
title = "HUSBAND KA PAIGHAM"; tfs = 48
tw_ = int(text_w(title, "Inter-Black", tfs)); pw = 96 + 22 + tw_ + 48; px = 540 - pw // 2; py = 338
ev.append(f"Dialogue: 6,{ts(TA)},{ts(TB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\alpha&H18&\\bord3\\3c{BLUE}\\fad(200,220)\\org(540,{py+48})\\fscx70\\fscy70\\t(0,180,\\fscx103\\fscy103)\\t(180,280,\\fscx100\\fscy100)\\p1}}{rr(px,py,pw,96,48)}{{\\p0}}")
ev.append(f"Dialogue: 7,{ts(TA+0.10)},{ts(TB)},T,,0,0,0,,{{\\an4\\pos({px+96+22},{py+50})\\fs{tfs}\\shad0\\fad(200,220)}}{title}")
icon("speech_balloon", TA + 0.05, TB, px + 54, py + 48, 92)
label(TA + 0.35, TB, py + 146, "Doosre shohar hazraat ke liye", 38, 1, face="Inter-SemiBold", fad="220,220")
tl["pop"] += [TA + 0.05, TA + 0.35]
tl["points"] = dict(a=round(at("apni", "H7") - 0.35, 3), b=round(H7b - 0.06, 3), y=300, title="HUSBAND NE KAHA", rows=[
    dict(icon="red_heart", text="Biwi ko khoobsurat dekhna hai?", show=at("apni", "H7") - 0.10, tick=at("khoobsurat", "H7", 0)),
    dict(icon="house", text="Ghar walon ko bhi?", show=at("ya", "H7") - 0.05, tick=at("khoobsurat", "H7", 1))])
tl["whoosh"].append(tl["points"]["a"] - 0.25)
for r in tl["points"]["rows"]: tl["tick"].append(r["show"]); tl["ding"].append(r["tick"])

# ---------- end card (outro) ----------
E0 = END
tl["leaks"].append(E0); tl["whoosh"].append(E0 - 0.30); tl["ding"].append(E0 + 0.55)
def et(a, y, txt, extra, layer=7, x=540, an=5):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(TOTAL)},T,,0,0,0,,{{\\an{an}\\move({x},{y+30},{x},{y},0,320)\\fad(260,0){extra}}}{txt}")
# services row with 3D icons
SV = [("chart_decreasing", "Weight Loss"), ("test_tube", "PCOS"), ("droplet", "Diabetes Care")]
SFS = 36; IS = 58; GAPI = 10; GAPS = 44
wid = [IS + GAPI + text_w(s, "Inter-SemiBold", SFS) for _, s in SV]; tot = sum(wid) + GAPS * (len(SV) - 1); x0 = 540 - tot / 2
for k, ((ic, s), wd) in enumerate(zip(SV, wid)):
    a = E0 + 0.35 + 0.10 * k
    icon(ic, a, TOTAL, x0 + IS / 2, 800, IS)
    et(a + 0.03, 802, s, f"\\fnInter SemiBold\\fs{SFS}\\c&HE8E8E8&\\shad2", x=int(x0 + IS + GAPI), an=4)
    x0 += wd + GAPS
et(E0 + 0.55, 900, "MISBAH NOOR", "\\fs104\\shad3")
et(E0 + 0.65, 1008, "MEDICAL COMPLEX", f"\\fs88\\c{BLUE}\\bord5\\3c{NAVY}\\shad4")
A1t, A2t = "176-A Main Ali Town Station, Raiwind Road", "Thokar Niaz Baig, Lahore"
et(E0 + 0.85, 1128, A1t, "\\fnInter SemiBold\\fs38\\shad2")
et(E0 + 0.90, 1180, A2t, "\\fnInter SemiBold\\fs38\\shad2")
icon("round_pushpin", E0 + 0.85, TOTAL, 540 - text_w(A1t, "Inter-SemiBold", 38) / 2 - 34, 1126, 52)
pa = E0 + 1.05
PHONE = "0316-8021067  |  042-32460381"; PFS = 46; PIS = 60
pw = int(PIS + 18 + text_w(PHONE, "Inter-Bold", PFS)) + 2 * 46; px = 540 - pw // 2
ev.append(f"Dialogue: 6,{ts(pa)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&H2A1608&\\alpha&H18&\\bord3\\3c{BLUE}\\fad(260,0)\\p1}}{rr(px,1252,pw,100,50)}{{\\p0}}")
icon("telephone_receiver", pa + 0.05, TOTAL, px + 46 + PIS / 2, 1302, PIS)
et(pa + 0.05, 1302, PHONE, f"\\fnInter\\b1\\fs{PFS}\\shad0", x=int(px + 46 + PIS + 18), an=4)
# CTA that completes the husband's thought ("...ghar walon ko khoobsurat dekhna chahte hain" -> to zaroor visit karein), as the clinic's line
CT = E0 + 0.15; CTX = "TO ZAROOR VISIT KAREIN!"; CFS = 50; CIS = 64
cw_ = int(CIS + 16 + text_w(CTX, "Inter-Black", CFS)) + 2 * 40; cx_ = 540 - cw_ // 2; cy_ = 1440
pop_ = f"\\org(540,{cy_})\\fscx60\\fscy60\\t(0,170,\\fscx106\\fscy106)\\t(170,270,\\fscx100\\fscy100)"
ev.append(f"Dialogue: 6,{ts(CT)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\alpha&H60&\\blur16\\fad(200,0){pop_}\\p1}}{rr(cx_-6,cy_-56,cw_+12,112,56)}{{\\p0}}")
ev.append(f"Dialogue: 7,{ts(CT)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\bord3\\3c&HFFFFFF&\\fad(200,0){pop_}\\p1}}{rr(cx_,cy_-50,cw_,100,50)}{{\\p0}}")
ev.append(f"Dialogue: 8,{ts(CT+0.04)},{ts(TOTAL)},T,,0,0,0,,{{\\an4\\pos({cx_+40+CIS+16},{cy_+2})\\fs{CFS}\\c{NAVY}\\shad0\\fad(200,0){pop_}}}{CTX}")
icon("hospital", CT + 0.08, TOTAL, cx_ + 40 + CIS / 2, cy_, CIS)
tl["pop"].append(CT)
et(E0 + 1.35, 1572, "Aaj hi consult karein", "\\fnInter\\b0\\fs46\\shad2")
tl["pop"] += [pa + 0.05]

open(f"{W}/captions.ass", "w").write(hdr + "\n".join(ev) + "\n")
for k in ("leaks", "whoosh", "pop", "tick", "ding", "impact"): tl[k] = sorted(set(round(x, 3) for x in tl[k]))
json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1, ensure_ascii=False)
json.dump(tl, open(f"{W}/plan.json", "w"), indent=1, ensure_ascii=False)
print(len(groups), "groups", len(ev), "events  HOOK", HOOK, "END", END, "TOTAL", TOTAL)
for g in groups: print(f"{g[0]['s']:6.2f} {gwidth(g):4.0f}", " ".join(x["w"] for x in g))
