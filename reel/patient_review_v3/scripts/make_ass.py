"""Captions + graphics (ASS) and timeline (timeline.json) for the MNMC patient-review reel, v2.
Look follows the MNMC weight-loss reel: white captions with sky-blue keywords (navy outline), white emoji
chips with a blue check, a hook in a 'selected text box', stat counters with an icon tile, full-screen B-roll,
warm light leaks and a navy end card. Times are written on the v2 edit and mapped onto this one with M().
Usage: python3 -I make_ass.py WORKDIR"""
import json, math, sys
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
END = round(edl[-1]["out_in"] + round((edl[-1]["src_out"] - edl[-1]["src_in"]) * 30) / 30, 4)
ED = 4.5; TOTAL = round(END + ED, 4)
# graphics times below were placed on the v2 edit (edl_v2.json); M() carries them onto this edit (v3 removed two repeats)
_old = json.load(open(f"{W}/edl_v2.json"))
def M(t, side="s"):
    src = None
    for p in _old:
        d = round((p["src_out"] - p["src_in"]) * 30) / 30
        if p["out_in"] - 1e-3 <= t <= p["out_in"] + d + 1e-3: src = p["src_in"] + t - p["out_in"]; break
    if src is None: return t - (_old[-1]["out_in"] + round((_old[-1]["src_out"] - _old[-1]["src_in"]) * 30) / 30) + END
    for p in edl:
        d = round((p["src_out"] - p["src_in"]) * 30) / 30
        if p["src_in"] - 1e-3 <= src <= p["src_in"] + d + 1e-3: return round(p["out_in"] + src - p["src_in"], 3)
    nxt = [p for p in edl if p["src_in"] > src]; prv = [p for p in edl if p["src_in"] < src]
    if side == "s" and nxt: return nxt[0]["out_in"]
    p = prv[-1]; return round(p["out_in"] + round((p["src_out"] - p["src_in"]) * 30) / 30, 3)

# ---------- words (output time); a few timings corrected from an English pass on the edited audio ----------
words = json.load(open(f"{W}/words_out.json"))
FIX = {"from": M(74.42), "years": M(66.66), "old.": M(66.90)}
for w in words:
    if w["w"] in FIX and abs(w["s"] - FIX[w["w"]]) < 0.7: w["s"] = FIX[w["w"]]
for w in words:
    if w["w"] == "Jazak": w["s"], w["e"] = M(79.55), M(79.84)
    if w["w"] == "Allah,": w["s"], w["e"] = M(79.85), M(80.15)
for a, b in zip(words, words[1:]):
    if a["e"] > b["s"]: a["e"] = b["s"]

KEY = {"sugar", "dhai", "saal", "aaram", "consult", "change", "8–10", "mahine", "sukoon", "neend", "thankful",
       "prescribe", "ali", "town", "station", "societies", "recommend", "beti", "appendix", "hospitals", "satisfaction",
       "emergency", "dr.", "umar", "cooperate", "urgently", "operate", "operation", "theater", "satisfied", "sahuliyat",
       "father", "83", "staff", "doctors", "achay", "core", "heart", "services", "trained", "jazak", "allah", "thank"}
def norm(w): return w.lower().strip(",.?")
def iskey(w): return norm(w) in KEY

# content boundaries (where the conversation was cut, not the breath trims): captions never run across them
bounds = [p["out_in"] for p, q in zip(edl[1:], edl[:-1]) if p["i"] != q["i"]]
groups = []; cur = []; budget = 0
for w in words:
    c = len(w["w"]) * (1.9 if iskey(w["w"]) else 1.0)
    gap = cur and (w["s"] - cur[-1]["e"] > 0.40)
    cut = cur and any(cur[-1]["s"] < x <= w["s"] + 0.02 for x in bounds)
    if cur and (len(cur) >= 4 or budget + c > 28 or gap or cut):
        groups.append(cur); cur = []; budget = 0
    cur.append(w); budget += c + 1
    if w["w"][-1] in ".?," and w["w"] != "Dr.": groups.append(cur); cur = []; budget = 0
if cur: groups.append(cur)
# fold one-word orphans ("kiya.", "di,") back into the previous group when it still fits and nothing was cut between
def _w(g): return sum(text_w(x["w"].upper(), "Inter-Black", (116 if len(norm(x["w"])) <= 9 else 98) if iskey(x["w"]) else 54) + 30 for x in g)
merged = []
for g in groups:
    if (merged and len(g) == 1 and len(norm(g[0]["w"])) <= 5 and merged[-1][-1]["w"][-1] not in ".?" and len(merged[-1]) <= 4 and g[0]["s"] - merged[-1][-1]["e"] < 0.3
            and not any(merged[-1][-1]["s"] < x <= g[0]["s"] + 0.02 for x in bounds) and _w(merged[-1] + g) <= 960):
        merged[-1] = merged[-1] + g
    else: merged.append(g)
groups = merged
# and a lone lead-in word ("Aur") joins the group after it
merged = []; skip = False
for gi, g in enumerate(groups):
    if skip: skip = False; continue
    nx = groups[gi + 1] if gi + 1 < len(groups) else None
    if (nx and len(g) == 1 and g[0]["w"][-1] not in ".?," and len(nx) <= 3 and nx[0]["s"] - g[0]["e"] < 0.3
            and not any(g[0]["s"] < x <= nx[0]["s"] + 0.02 for x in bounds) and _w(g + nx) <= 960):
        merged.append(g + nx); skip = True
    else: merged.append(g)
groups = merged

# ---------- palette (ASS &HBBGGRR&) ----------
BLUE = "&HF3C031&"     # #31C0F3
NAVY = "&H331905&"     # #051933 outline
NAVY2 = "&H3A1F0B&"    # #0B1F3A
WHITE = "&HFFFFFF&"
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
tl = dict(END=END, TOTAL=TOTAL, broll=[], cards=[], chips=[], leaks=[], whoosh=[], pop=[], tick=[], ding=[])

# ---------- captions (word-by-word pop, <= 4 words, blue keywords) ----------
CAP_Y, MAXW = 1415, 960
NF = 54
def ksize(w): return 116 if len(norm(w)) <= 9 else 98
def gwidth(g):
    return sum(text_w(x["w"].upper(), "Inter-Black", ksize(x["w"]) if iskey(x["w"]) else NF) + text_w("\u00a0 \u00a0", "Inter-Black", NF) for x in g)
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

# ---------- vector helpers ----------
def rr(x, y, w, h, r):
    k = 0.5523 * r
    return (f"m {x+r} {y} l {x+w-r} {y} b {x+w-r+k} {y} {x+w} {y+r-k} {x+w} {y+r} l {x+w} {y+h-r} "
            f"b {x+w} {y+h-r+k} {x+w-r+k} {y+h} {x+w-r} {y+h} l {x+r} {y+h} b {x+r-k} {y+h} {x} {y+h-r+k} {x} {y+h-r} "
            f"l {x} {y+r} b {x} {y+r-k} {x+r-k} {y} {x+r} {y}")
def rect(x, y, w, h): return f"m {x} {y} l {x+w} {y} l {x+w} {y+h} l {x} {y+h}"

# ---------- brand tag (top-left): official logo (overlaid in build) + name ----------
BA, BB = 0.3, END - 0.05
ev.append(f"Dialogue: 3,{ts(BA)},{ts(BB)},T,,0,0,0,,{{\\an4\\pos(150,146)\\fs34\\shad2\\4a&H80&\\fad(300,250)}}MISBAH NOOR")
ev.append(f"Dialogue: 3,{ts(BA)},{ts(BB)},T,,0,0,0,,{{\\an4\\pos(151,182)\\fnInter\\b1\\fs21\\fsp5\\c{BLUE}\\shad2\\4a&H80&\\fad(300,250)}}MEDICAL COMPLEX")
tl["brand"] = dict(a=BA, b=BB, x=52, y=118, w=88)

# ---------- hook: "EK FAMILY / 3 MAREEZ" in a selected text box ----------
HA, HB = 0.05, 2.70
ev.append(f"Dialogue: 6,{ts(HA)},{ts(HB)},T,,0,0,0,,{{\\an5\\pos(540,352)\\fnInter\\b0\\fs46\\fsp9\\shad3\\fad(200,180)}}EK FAMILY")
bx, by, bw, bh = 200, 392, 680, 182
ev.append(f"Dialogue: 6,{ts(HA+0.12)},{ts(HB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\alpha&H20&\\fad(150,180)\\clip({bx-4},{by-4},{bx-4},{by+bh+4})\\t(0,260,\\clip({bx-4},{by-4},{bx+bw+4},{by+bh+4}))\\p1}}"
          f"{rect(bx,by,bw,3)} {rect(bx,by+bh-3,bw,3)} {rect(bx,by,3,bh)} {rect(bx+bw-3,by,3,bh)}{{\\p0}}")
for hx, hy in ((bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)):
    ev.append(f"Dialogue: 7,{ts(HA+0.30)},{ts(HB)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{WHITE}\\bord2\\3c{BLUE}\\fad(120,180)\\p1}}{rect(hx-9,hy-9,18,18)}{{\\p0}}")
ev.append(f"Dialogue: 6,{ts(HA+0.18)},{ts(HB)},T,,0,0,0,,{{\\an5\\pos(540,{by+bh//2+4})\\fs150\\c{BLUE}\\bord6\\3c{NAVY}\\shad5\\fad(0,180)"
          f"\\org(540,{by+bh//2})\\fscx55\\fscy55\\t(0,170,\\fscx106\\fscy106)\\t(170,280,\\fscx100\\fscy100)}}3 MAREEZ")
ev.append(f"Dialogue: 6,{ts(HA+0.55)},{ts(HB)},T,,0,0,0,,{{\\an5\\move(540,{by+bh+70},540,{by+bh+52},0,250)\\fnInter SemiBold\\fs36\\shad3\\fad(220,180)}}Sugar  •  Beti ka appendix  •  83 saal ke father")
tl["tick"] += [HA + 0.18]; tl["pop"] += [HA + 0.55]

# ---------- stat counter (icon tile + label + big blue value), weight-loss-reel style ----------
def icon_tile(a, b, cx, cy, glyph, gfs=78):
    s = 124; x, y = cx - s // 2, cy - s // 2; org = f"\\org({cx},{cy})"
    pop = "\\fscx60\\fscy60\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)"
    ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{BLUE}\\alpha&H60&\\blur14\\fad(150,200){org}{pop}\\p1}}{rr(x-6,y-6,s+12,s+12,32)}{{\\p0}}")
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c{NAVY2}\\bord3\\3c{BLUE}\\fad(150,200){org}{pop}\\p1}}{rr(x,y,s,s,28)}{{\\p0}}")
    ev.append(f"Dialogue: 8,{ts(a+0.05)},{ts(b)},T,,0,0,0,,{{\\an5\\pos({cx},{cy+2})\\fnDejaVu Sans\\fs{gfs}\\shad0\\fad(150,200){org}{pop}}}{glyph}")
def big(a, b, y, text, fs, layer=7, extra=""):
    ev.append(f"Dialogue: {layer-1},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{fs}\\c{BLUE}\\alpha&H70&\\bord10\\3c{BLUE}\\3a&HA0&\\blur12\\shad0\\fad(0,200){extra}}}{text}")
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{fs}\\c{BLUE}\\bord6\\3c{NAVY}\\shad5\\fad(0,200){extra}}}{text}")

# stat 1: over the sleep B-roll - "8-10 MAHINE BAAD / SUKOON KI NEEND"
SA, SB = M(23.15), M(26.35)
icon_tile(SA, SB, 540, 370, "☾", 84)
ev.append(f"Dialogue: 7,{ts(SA+0.12)},{ts(SB)},T,,0,0,0,,{{\\an5\\pos(540,492)\\fnInter\\b1\\fs46\\fsp3\\shad3\\fad(200,200)}}8–10 MAHINE BAAD")
fs1 = min(124, int(980 / text_w("SUKOON KI NEEND", "Inter-Black", 1)))
big(SA + 0.30, SB, 612, "SUKOON KI NEEND", fs1, extra="\\org(540,612)\\fscx60\\fscy60\\t(0,170,\\fscx106\\fscy106)\\t(170,280,\\fscx100\\fscy100)")
tl["tick"].append(SA); tl["ding"].append(SA + 0.30)

# stat 2: "FATHER KI UMAR / 83 SAAL" counting up onto the spoken "83" (66.36)
FA, FB = M(65.55), M(67.95); LAND = M(66.36)
icon_tile(FA, FB, 540, 360, "♥", 76)
ev.append(f"Dialogue: 7,{ts(FA+0.10)},{ts(FB)},T,,0,0,0,,{{\\an5\\pos(540,480)\\fnInter\\b1\\fs46\\fsp3\\shad3\\fad(200,200)}}FATHER KI UMAR")
n = 16
for i in range(n):
    t1 = FA + 0.15 + (LAND - FA - 0.15) * i / n; t2 = FA + 0.15 + (LAND - FA - 0.15) * (i + 1) / n
    v = round(83 * (i + 1) / (n + 1))
    big(t1, t2, 616, f"{v} SAAL", 168, extra="\\fad(0,0)")
big(LAND, FB, 616, "83 SAAL", 168, extra="\\org(540,616)\\fscx112\\fscy112\\t(0,180,\\fscx100\\fscy100)")
tl["tick"].append(FA + 0.15); tl["ding"].append(LAND)

# ---------- emoji chips (rendered as PNG clips in assets.py) ----------
def chip(a, b, emoji, text, check=True, y=1560):
    a, b = M(a), M(b, "e")
    tl["chips"].append(dict(a=round(a, 3), b=round(b, 3), emoji=emoji, text=text, check=check, y=y)); tl["pop"].append(a)
chip(4.12, 5.86, "🩸", "Sugar: dhai saal pehle diagnose", check=False)
chip(8.61, 9.66, "😟", "Pehle aaram nahi aa raha tha", check=False)
chip(12.19, 13.40, "🩺", "2 din pehle consult kiya")
chip(16.25, 17.00, "✅", "Pehle din: aaram aaya")
chip(20.01, 21.40, "💊", "Doosra din: medicine change")
chip(26.97, 29.30, "🙏", "Thankful to Doctor sahab", check=False)
chip(31.45, 35.90, "📍", "Ali Town Station, Raiwind Road", check=False)
chip(37.87, 39.30, "🧒", "Beti ka appendix", check=False)
chip(43.83, 45.30, "🚑", "Emergency situation", check=False)
chip(48.20, 52.95, "🩺", "Dr. Umar ne urgently operate kiya")
chip(57.99, 58.84, "👍", "OT dekh kar satisfied")
chip(68.83, 71.62, "⭐", "Staff aur doctors bare achay")
chip(73.72, 76.40, "💙", "Dil se satisfied")
chip(76.59, 79.40, "🏅", "Very well trained staff")

# ---------- B-roll (full screen, Ken Burns) and photo cards (real MNMC images) ----------
def broll(img, a, b, push=0.08):
    a, b = M(a), M(b, "e")
    tl["broll"].append(dict(img=img, a=a, b=b, push=push)); tl["leaks"].append(a); tl["whoosh"].append(a - 0.06)
def card(file, img, a, b, cw, cy, pan=(0, 0)):
    a, b = M(a), M(b, "e")
    tl["cards"].append(dict(file=file, img=img, a=a, b=b, cw=cw, cy=cy, pan=pan)); tl["whoosh"].append(a - 0.04)
broll("gluco.png", 6.20, 9.68)        # "kisi doctor se medicine li, to mujhe aaram nahi tha aa raha"
broll("sleep.png", 21.40, 26.38)      # "last night taqreeban main 8-10 mahine baad bare sukoon ki neend soya hoon"
card("c_rx.mov", "rx_card.png", 29.62, 31.27, 760, 800, (-0.02, 0))   # "aap ne bari achi medicine prescribe ki hai" -> real MNMC Rx pad
card("c_ext.mov", "A.png", 31.30, 34.05, 640, 800)                     # "Ye Ali Town Station ke qareeb hai" -> real exterior
card("c_er.mov", "B.png", 45.40, 47.25, 640, 800)                      # "To maine phir idhar beti ko le ke aaya" -> MNMC Emergency 24/7 entrance
broll("ot.png", 54.80, 57.40)         # "mujhe pehle operation theater dikhayein ge. Maine operation theater dekha"
card("c_in.mov", "D.png", 58.85, 61.02, 580, 800)                      # "Baqi tamam sahuliyat achi hain idhar" -> real MNMC entrance / reception
tl["leaks"] += [M(31.30), END]

# ---------- end card ----------
E0 = END
tl["whoosh"].append(E0 - 0.08); tl["ding"].append(E0 + 0.55)
def et(a, y, txt, extra, layer=7):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(TOTAL)},T,,0,0,0,,{{\\an5\\move(540,{y+30},540,{y},0,320)\\fad(260,0){extra}}}{txt}")
et(E0 + 0.40, 800, "Sugar Treatment  •  Surgery  •  Emergency 24/7", "\\fnInter SemiBold\\fs36\\c&HE8E8E8&\\shad2")
et(E0 + 0.50, 900, "MISBAH NOOR", "\\fs104\\shad3")
et(E0 + 0.60, 1008, "MEDICAL COMPLEX", f"\\fs88\\c{BLUE}\\bord5\\3c{NAVY}\\shad4")
et(E0 + 0.85, 1128, "176-A Main Ali Town Station, Raiwind Road", "\\fnInter SemiBold\\fs38\\shad2")
et(E0 + 0.90, 1180, "Thokar Niaz Baig, Lahore", "\\fnInter SemiBold\\fs38\\shad2")
pa = E0 + 1.05
PHONE = "0316-8021067  |  042-32460381"; PFS = 46
pw = int(PFS * 0.93 + text_w("  " + PHONE, "Inter-Bold", PFS)) + 2 * 48; px = 540 - pw // 2
ev.append(f"Dialogue: 6,{ts(pa)},{ts(TOTAL)},G,,0,0,0,,{{\\an7\\pos(0,0)\\c&H2A1608&\\alpha&H18&\\bord3\\3c{BLUE}\\fad(260,0)\\p1}}{rr(px,1252,pw,100,50)}{{\\p0}}")
et(pa + 0.05, 1302, "{\\fnDejaVu Sans\\c" + BLUE + "}☎{\\fnInter\\b1\\c&HFFFFFF&}  " + PHONE, f"\\fs{PFS}\\shad0")
et(E0 + 1.35, 1440, "Aaj hi consult karein", "\\fnInter\\b0\\fs50\\shad2")

open(f"{W}/captions.ass", "w").write(hdr + "\n".join(ev) + "\n")
tl["leaks"] = sorted(set(round(x, 3) for x in tl["leaks"]))
json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1, ensure_ascii=False)
json.dump(tl, open(f"{W}/plan.json", "w"), indent=1, ensure_ascii=False)
print(len(groups), "groups", len(ev), "events  END", END, "TOTAL", TOTAL, "content cuts", len(bounds))
for g in groups[:60]: print(f"{g[0]['s']:6.2f} {gwidth(g):4.0f}", " ".join(x["w"] for x in g))
