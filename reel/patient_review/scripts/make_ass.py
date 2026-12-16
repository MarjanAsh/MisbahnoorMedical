"""Captions + graphics (ASS) and the timeline plan (plan.json) for the MNMC patient-review reel.
Caption engine and graphic shapes follow reel/v3/make_ass.py + gfx.py (v4 style); colours moved to
navy / white / gold. Every event is anchored to a SOURCE time and mapped through edl.json."""
import json, math, sys
from PIL import ImageFont
FONTS = '/usr/share/fonts/opentype/inter/'
_ff = {}
def text_w(text, face, fs):
    """rendered width in px of `text` at ASS \\fs`fs` (libass \\fs = ascender+descender = 1.21 em for Inter, so em = fs/1.21; checked on a render)"""
    if face not in _ff: _ff[face] = ImageFont.truetype(FONTS + face + '.otf', 100)
    return _ff[face].getlength(text) * fs / 100 / 1.21
def fit_fs(texts, face, avail, fs_max):
    return min(fs_max, int(min(avail / text_w(t, face, 1) for t in texts)))
W = sys.argv[1]
edl = json.load(open(f"{W}/edl.json"))
words = json.load(open(f"{W}/words_out.json"))
SPEECH = edl[-1]["out_in"] + edl[-1]["src_out"] - edl[-1]["src_in"]
END = round(SPEECH, 3); TOTAL = round(END + 4.5, 3)

def o(t):
    """source time -> output time (snaps into the nearest kept piece)"""
    best = None
    for p in edl:
        if p["src_in"] - 1e-3 <= t <= p["src_out"] + 1e-3: return p["out_in"] + t - p["src_in"]
        d = min(abs(t - p["src_in"]), abs(t - p["src_out"]))
        if best is None or d < best[0]:
            best = (d, p["out_in"] if t < p["src_in"] else p["out_in"] + p["src_out"] - p["src_in"])
    return best[1]

def ts(t):
    t = max(t, 0); cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

# ---------- palette (ASS is &HBBGGRR&) ----------
GOLD = "&H4EC1F2&"      # #F2C14E
GOLD_D = "&H2B86B8&"    # #B8862B (gold on white)
NAVY = "&H3A1F0B&"      # #0B1F3A
WHITE = "&HFFFFFF&"

# ---------- caption keywords ----------
KEY = {"sugar", "dhai", "saal", "aaram", "consult", "change", "8–10", "mahine", "sukoon", "neend", "thankful",
       "prescribe", "ali", "town", "station", "societies", "recommend", "beti", "appendix", "hospitals", "satisfaction",
       "emergency", "dr.", "umar", "cooperate", "urgently", "operate", "operation", "theater", "satisfied", "sahuliyat",
       "father", "83", "staff", "doctors", "achay", "core", "heart", "services", "trained", "jazak", "allah", "thank"}
def norm(w): return w.lower().strip(",.?")
def iskey(w): return norm(w) in KEY

# groups (same rules as v4: <= 4 words, width budget, break on punctuation / gaps / cuts)
cuts = [p["out_in"] for p in edl[1:]]
groups = []; cur = []; budget = 0
for w in words:
    c = len(w["w"]) * (1.9 if iskey(w["w"]) else 1.0)
    gap = cur and (w["s"] - cur[-1]["e"] > 0.35)
    cut = cur and any(cur[-1]["s"] < x <= w["s"] + 0.02 for x in cuts)
    if cur and (len(cur) >= 4 or budget + c > 30 or gap or cut):
        groups.append(cur); cur = []; budget = 0
    cur.append(w); budget += c + 1
    if w["w"][-1] in ".?," and w["w"] != "Dr.": groups.append(cur); cur = []; budget = 0
if cur: groups.append(cur)

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,60,&H00FFFFFF,&H00FFFFFF,&H003A1F0B,&H8C0B0A06,0,0,0,0,100,100,0,0,1,0,5,2,80,80,0
Style: Chip,Inter SemiBold,38,&H00FFFFFF,&H00FFFFFF,&H263A1F0B,&H263A1F0B,0,0,0,0,100,100,0,0,3,22,0,5,40,40,0
Style: G,Inter Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0
Style: T,Inter Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H800B0A06,0,0,0,0,100,100,0,0,1,0,4,5,40,40,0
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
POP = "\\fscx55\\fscy55\\t(0,110,\\fscx110\\fscy110)\\t(110,190,\\fscx100\\fscy100)"
def ksize(w): return 112 if len(w) <= 9 else 96
def fmt(w, new):
    t = w["w"].upper()
    if iskey(w["w"]): base = "{\\fs%d\\c%s\\bord4\\3c%s\\blur0.6" % (ksize(w["w"]), GOLD, NAVY)
    else: base = "{\\fs60\\c&HFFFFFF&\\bord0"
    return base + (POP if new else "") + "}" + t + "{\\r}"
for gi, g in enumerate(groups):
    gend = min(g[-1]["e"] + 0.25, groups[gi + 1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.4)
    gend = min(gend, END - 0.05)
    for k, w in enumerate(g):
        st = w["s"]; en = g[k + 1]["s"] if k + 1 < len(g) else gend
        if en <= st: en = st + 0.05
        txt = "{\\fs60}\\h \\h".join(fmt(x, x is w) for x in g[:k + 1])
        rest = "\\h \\h".join("{\\alpha&HFF&" + (f"\\fs{ksize(x['w'])}" if iskey(x["w"]) else "\\fs60") + "}" + x["w"].upper() for x in g[k + 1:])
        ev.append(f"Dialogue: 5,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\an2\\pos(540,1370)}}{txt} {rest}".rstrip())

# ---------- vector helpers (from gfx.py) ----------
def rr(x, y, w, h, r):
    k = 0.5523 * r
    return (f"m {x+r} {y} l {x+w-r} {y} b {x+w-r+k} {y} {x+w} {y+r-k} {x+w} {y+r} l {x+w} {y+h-r} "
            f"b {x+w} {y+h-r+k} {x+w-r+k} {y+h} {x+w-r} {y+h} l {x+r} {y+h} b {x+r-k} {y+h} {x} {y+h-r+k} {x} {y+h-r} "
            f"l {x} {y+r} b {x} {y+r-k} {x+r-k} {y} {x+r} {y}")
def circ(cx, cy, r): return rr(cx - r, cy - r, 2 * r, 2 * r, r)
def check(cx, cy, s=1.0):
    p = [(-17, 1), (-6, 12), (17, -12), (22, -7), (-6, 21), (-22, 6)]
    return "m " + " l ".join(f"{cx+a*s:.0f} {cy+b*s:.0f}" for a, b in p)
POPIN = "\\fscx70\\fscy70\\t(0,140,\\fscx104\\fscy104)\\t(140,220,\\fscx100\\fscy100)"
def panel(a, b, x, y, w, h, layer=8):
    org = f"\\org({x+w//2},{y+h//2})"
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,10)\\c&H0B0A06&\\alpha&H88&\\blur14\\fad(150,150){org}{POPIN}\\p1}}{rr(x,y,w,h,44)}{{\\p0}}")
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{WHITE}\\alpha&H06&\\fad(150,150){org}{POPIN}\\p1}}{rr(x,y,w,h,44)}{{\\p0}}")
    # gold top accent
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\fad(150,150){org}{POPIN}\\p1}}m {x+44} {y} l {x+w-44} {y} l {x+w-44} {y+7} l {x+44} {y+7}{{\\p0}}")
def header(a, b, x, y, text, layer=9):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an4\\pos({x},{y})\\fnInter Bold\\fs32\\fsp4\\c{GOLD_D}\\shad0\\fad(200,150)}}{text}")
def row(a, b, x, y, text, fs=54, layer=9):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY}\\fad(60,150)\\org({x},{y})\\fscx30\\fscy30\\t(0,140,\\fscx112\\fscy112)\\t(140,220,\\fscx100\\fscy100)\\p1}}{circ(x,y,30)}{{\\p0}}")
    ev.append(f"Dialogue: {layer+1},{ts(a+0.05)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\fad(60,150)\\p1}}{check(x,y,0.9)}{{\\p0}}")
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an4\\move({x+70},{y},{x+56},{y},0,200)\\fnInter Black\\fs{fs}\\c{NAVY}\\shad0\\fad(120,150)}}{text}")

plan = dict(END=END, TOTAL=TOTAL, broll=[], cards=[], leaks=[], whoosh=[], pop=[], tick=[], ding=[])

# ---------- persistent header pill: official logo + name ----------
L, Tp, PW, PH = 230, 160, 620, 110
hA, hB = 0.25, END - 0.05
ev.append(f"Dialogue: 2,{ts(hA)},{ts(hB)},G,,0,0,0,,{{\\an7\\pos(0,8)\\c&H0B0A06&\\alpha&H90&\\blur12\\fad(300,250)\\p1}}{rr(L,Tp,PW,PH,55)}{{\\p0}}")
ev.append(f"Dialogue: 2,{ts(hA)},{ts(hB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY}\\alpha&H1C&\\bord2\\3c{GOLD}\\3a&H30&\\fad(300,250)\\p1}}{rr(L,Tp,PW,PH,55)}{{\\p0}}")
ev.append(f"Dialogue: 3,{ts(hA)},{ts(hB)},T,,0,0,0,,{{\\an4\\pos({L+158},{Tp+38})\\fs36\\c{GOLD}\\shad0\\fad(300,250)}}MISBAH NOOR")
ev.append(f"Dialogue: 3,{ts(hA)},{ts(hB)},T,,0,0,0,,{{\\an4\\pos({L+159},{Tp+76})\\fnInter Bold\\fs23\\fsp5\\shad0\\fad(300,250)}}MEDICAL COMPLEX")
ev.append(f"Dialogue: 3,{ts(hA)},{ts(hB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\alpha&H60&\\fad(300,250)\\p1}}m {L+478} {Tp+24} l {L+480} {Tp+24} l {L+480} {Tp+86} l {L+478} {Tp+86}{{\\p0}}")
ev.append(f"Dialogue: 3,{ts(hA)},{ts(hB)},T,,0,0,0,,{{\\an4\\pos({L+496},{Tp+40})\\fnInter Bold\\fs22\\fsp3\\shad0\\fad(300,250)}}PATIENT")
ev.append(f"Dialogue: 3,{ts(hA)},{ts(hB)},T,,0,0,0,,{{\\an4\\pos({L+496},{Tp+71})\\fnInter Bold\\fs22\\fsp3\\c{GOLD}\\shad0\\fad(300,250)}}REVIEW")
plan["header"] = dict(a=hA, b=hB, x=L + 22, y=Tp + (PH - 75) // 2)

# ---------- B-roll (full-screen stills, Ken Burns) ----------
def broll(img, a_src, b_out=None, b_src=None, push=0.09):
    a = o(a_src); b = b_out if b_out is not None else o(b_src)
    plan["broll"].append(dict(img=img, a=round(a, 3), b=round(b, 3), push=push)); plan["leaks"].append(a); plan["whoosh"].append(a - 0.06)
    return a, b
piece_end = lambda src: max(p["out_in"] + p["src_out"] - p["src_in"] for p in edl if p["src_in"] <= src <= p["src_out"] + 0.01)
broll("gluco.png", 22.24, b_src=25.80)                       # "kisi doctor se medicine li, to mujhe aaram nahi tha aa raha"
sl_a, sl_b = broll("sleep.png", 40.80, b_out=piece_end(44.9))  # "taqreeban main 8-10 mahine baad bare sukoon ki neend soya hoon"
broll("ot.png", 119.86, b_src=122.46)                        # "operation theater dikhayein ge .. dekha"

# ---------- photo cards (real images) ----------
def card(name, a_src, dur):
    a = o(a_src); plan["cards"].append(dict(file=name, a=round(a, 3))); plan["whoosh"].append(a - 0.04); return a, a + dur
card("c_rx.mov", 48.95, 1.75)                                # "aap ne bari achi medicine prescribe ki hai" -> real MNMC prescription pad
la, lb = card("c_loc.mov", 75.62, 2.70)                      # "Ye Ali Town Station ke qareeb hai" -> real exterior
plan["leaks"] += [o(75.533), o(87.667)]

# location chip
def chip(a, b, text, y=1480):
    ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},Chip,,0,0,0,,{{\\an5\\move(540,{y+40},540,{y},0,260)\\fad(220,180)}}{{\\fnDejaVu Sans\\c{GOLD}}}●{{\\r\\fnInter SemiBold}}  {text}")
    plan["pop"].append(a)
chip(o(75.75), o(80.75) - 0.05, "Ali Town Station, Raiwind Road · Thokar Niaz Baig")

# one row size for every card: the largest that fits the longest row of any card (679 px text column)
CARD_ROWS = ["Pehla din: aaram aaya", "Doosra din: medicine change", "Appendix diagnose", "Emergency situation",
             "Sugar ka ilaaj", "Beti ka appendix operation", "83 saal ke father"]
CARD_FS = fit_fs(CARD_ROWS, 'Inter-Black', 679, 54)
# ---------- card 1: sugar treatment ----------
A, B = o(32.25), sl_a - 0.06
panel(A, B, 110, 790, 860, 320); header(A + 0.05, B, 175, 862, "SUGAR KA ILAAJ")
ROWS = [(33.42, "Pehla din: aaram aaya", 955), (38.20, "Doosra din: medicine change", 1050)]
for src, txt, y in ROWS:
    row(o(src), B, 195, y, txt, CARD_FS); plan["pop"].append(o(src))

# ---------- card 2: daughter ----------
A, B = o(88.70), o(102.95)
panel(A, B, 110, 790, 860, 320); header(A + 0.05, B, 175, 862, "BETI  •  6 SAAL")
ROWS = [(94.10, "Appendix diagnose", 955), (101.30, "Emergency situation", 1050)]
for src, txt, y in ROWS:
    row(o(src), B, 195, y, txt, CARD_FS); plan["pop"].append(o(src))

# ---------- lower third: Dr. Umar ----------
a0, b0 = o(111.70), o(114.30)
ev.append(f"Dialogue: 4,{ts(a0)},{ts(b0)},G,,0,0,0,,{{\\an7\\pos(110,1050)\\c{GOLD}\\bord0\\fad(150,120)\\clip(110,1050,122,1195)\\p1}}m 0 0 l 12 0 12 145 0 145{{\\p0}}")
ev.append(f"Dialogue: 4,{ts(a0)},{ts(b0)},T,,0,0,0,,{{\\an7\\move(90,1052,145,1052,0,260)\\fs70\\fad(150,120)}}DR. UMAR")
ev.append(f"Dialogue: 4,{ts(a0+0.1)},{ts(b0)},T,,0,0,0,,{{\\an7\\move(90,1136,145,1136,0,260)\\fs38\\fnInter SemiBold\\c&HE6E6E6&\\fad(150,120)}}Beti ka operation kiya")
plan["pop"].append(a0)

# ---------- satisfied badge ----------
bx, by, r = 540, 1030, 66
ba, bb = o(123.36), o(123.36) + 1.30
ev.append(f"Dialogue: 4,{ts(ba)},{ts(bb)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\fad(80,150)\\org({bx},{by})\\fscx40\\fscy40\\t(0,160,\\fscx110\\fscy110)\\t(160,260,\\fscx100\\fscy100)\\p1}}{circ(bx,by,r)}{{\\p0}}")
ev.append(f"Dialogue: 5,{ts(ba+0.08)},{ts(bb)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY}\\fad(60,150)\\p1}}m {bx-30} {by+2} l {bx-12} {by+20} l {bx+30} {by-22} l {bx+38} {by-14} l {bx-12} {by+36} l {bx-38} {by+10}{{\\p0}}")
plan["ding"].append(ba)

# ---------- ring counter: 83 saal ----------
cx, cy, R1, R2 = 540, 1020, 108, 94
def ring(frac):
    n = max(2, int(72 * frac)); pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + 2 * math.pi * frac * i / n; pts.append((cx + R1 * math.cos(a), cy + R1 * math.sin(a)))
    for i in range(n, -1, -1):
        a = -math.pi / 2 + 2 * math.pi * frac * i / n; pts.append((cx + R2 * math.cos(a), cy + R2 * math.sin(a)))
    return "m " + " l ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
a0 = o(132.55); b0 = a0 + 2.0
ev.append(f"Dialogue: 3,{ts(a0)},{ts(b0)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&HFFFFFF&\\alpha&HB0&\\fad(150,150)\\p1}}{ring(0.9999)}{{\\p0}}")
ev.append(f"Dialogue: 3,{ts(a0)},{ts(b0)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY}\\alpha&H38&\\fad(150,150)\\p1}}m {cx-R2} {cy} b {cx-R2} {cy-R2*1.33} {cx+R2} {cy-R2*1.33} {cx+R2} {cy} b {cx+R2} {cy+R2*1.33} {cx-R2} {cy+R2*1.33} {cx-R2} {cy}{{\\p0}}")
steps = 24
for i in range(steps):
    t1 = a0 + 0.85 * i / steps; t2 = a0 + 0.85 * (i + 1) / steps if i < steps - 1 else b0
    fr = (i + 1) / steps; val = round(83 * fr)
    ev.append(f"Dialogue: 4,{ts(t1)},{ts(t2)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\p1}}{ring(fr if fr < 1 else 0.9999)}{{\\p0}}")
    ev.append(f"Dialogue: 4,{ts(t1)},{ts(t2)},T,,0,0,0,,{{\\an5\\pos({cx},{cy-12})\\fs84}}{val}")
ev.append(f"Dialogue: 4,{ts(a0)},{ts(b0)},T,,0,0,0,,{{\\an5\\pos({cx},{cy+46})\\fs24\\fnInter Bold\\fsp3\\c{GOLD}\\fad(200,150)}}SAAL")
plan["tick"].append(a0)

# ---------- card 3: one family, three patients (closing) ----------
A, B = o(145.40), o(153.20)
panel(A, B, 110, 790, 860, 415); header(A + 0.05, B, 175, 862, "EK FAMILY  •  3 MAREEZ")
ROWS = [(145.62, "Sugar ka ilaaj", 955), (147.20, "Beti ka appendix operation", 1050), (149.12, "83 saal ke father", 1145)]
for src, txt, y in ROWS:
    row(o(src), B, 195, y, txt, CARD_FS); plan["pop"].append(o(src))

# ---------- end card ----------
E0 = END
plan["leaks"].append(E0); plan["whoosh"].append(E0 - 0.08); plan["ding"].append(E0 + 0.55)
def et(a, y, txt, extra, layer=7):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(TOTAL)},T,,0,0,0,,{{\\an5\\move(540,{y+30},540,{y},0,320)\\fad(260,0){extra}}}{txt}")
et(E0 + 0.45, 830, "MISBAH NOOR", f"\\fs112\\c{GOLD}\\bord3\\3c{NAVY}")
et(E0 + 0.55, 935, "MEDICAL COMPLEX", "\\fs70\\fsp4")
ev.append(f"Dialogue: 7,{ts(E0+0.7)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{GOLD}\\fad(250,0)\\p1}}m 440 997 l 640 997 640 1003 440 1003{{\\p0}}")
et(E0 + 0.80, 1062, "Sugar ka ilaaj  •  Operation  •  Emergency 24/7", "\\fs36\\fnInter SemiBold\\c&HE6E6E6&")
et(E0 + 0.95, 1160, "176-A Main Ali Town Station, Raiwind Road", "\\fs40\\fnInter SemiBold")
et(E0 + 1.00, 1214, "Thokar Niaz Baig, Lahore", "\\fs40\\fnInter SemiBold")
pa = E0 + 1.15
PHONE = "0316-8021067  |  042-32460381"; PFS = 46
pw = int(PFS * 0.93 + text_w("  " + PHONE, "Inter-Bold", PFS)) + 2 * 48; px = 540 - pw // 2   # ☎ (DejaVu) ~0.93 fs wide
ev.append(f"Dialogue: 6,{ts(pa)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&H2A1608&\\alpha&H20&\\bord3\\3c{GOLD}\\fad(260,0)\\p1}}{rr(px,1292,pw,100,50)}{{\\p0}}")
et(pa + 0.05, 1342, "{\\fnDejaVu Sans\\c" + GOLD + "}☎{\\fnInter\\b1\\c&HFFFFFF&}  " + PHONE, f"\\fs{PFS}")
print("phone pill", px, pw)
et(E0 + 1.40, 1468, "Aaj hi contact karein", f"\\fs56\\c{GOLD}")

open(f"{W}/captions.ass", "w").write(hdr + "\n".join(ev) + "\n")
plan["leaks"] = sorted(set(round(x, 3) for x in plan["leaks"]))
json.dump(plan, open(f"{W}/plan.json", "w"), indent=1)
json.dump(groups, open(f"{W}/groups.json", "w"), indent=0, ensure_ascii=False)
print(len(groups), "groups", len(ev), "events  END", END, "TOTAL", TOTAL)
print("leaks", plan["leaks"])
for g in groups[:8]: print(f"{g[0]['s']:.2f}", " ".join(x["w"] for x in g))
