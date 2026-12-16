"""Urdu (Nastaliq) translation subtitles for the whole conversation, one line at a time on a navy bar under the
Roman-Urdu captions. Rendered with Noto Nastaliq Urdu (OFL) through raqm (HarfBuzz + FriBiDi) so the joins are right.
Each line starts on its first spoken word (words_out.json) and runs to the next line or the end of its section.
Writes WORKDIR/assets/urdu.mov (1080x200 RGBA, placed with its centre at Y) and urdu_preview.png.
Usage: python3 -I urdu.py WORKDIR FONT"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, FONT = sys.argv[1], sys.argv[2]
FPS = 30; FW, SH = 1080, 200; Y = 1525
words = json.load(open(f"{W}/words_out.json")); edl = json.load(open(f"{W}/edl.json")); tl = json.load(open(f"{W}/timeline.json"))
def dur(p): return round((p["src_out"] - p["src_in"]) * 30) / 30
SEC = {}
for p in edl:
    a, b = SEC.get(p["lab"], (99, 0)); SEC[p["lab"]] = (min(a, p["out_in"]), max(b, p["out_in"] + dur(p)))
def at(w, lab, k=0):
    return [x for x in words if x["lab"] == lab and x["w"].lower().strip(",.?!") == w][k]["s"]
LINES = [
    ("H1", "main", 0, "میں یہی سوچتی تھی کہ"),
    ("H1", "pata", 0, "پتا نہیں میرا وزن کم ہوگا یا نہیں؟"),
    ("H2", "first", 0, "پہلے ہی مہینے میں"),
    ("H2", "5–6", 0, "میرا 5 سے 6 کلو وزن کم ہو گیا!"),
    ("Q1", "aap", 0, "جب آپ میرے پاس آئی تھیں"),
    ("Q1", "to", 0, "تو آپ نے کیا سوچا تھا؟"),
    ("A1", "main", 0, "میں یہی سوچتی تھی کہ"),
    ("A1", "pata", 0, "پتا نہیں میرا وزن کم ہوگا یا نہیں۔"),
    ("A1b", "phir", 0, "پھر انجیکشن کے کافی مثبت نتائج آئے۔"),
    ("Q2", "aur", 0, "پہلے مہینے میں آپ کا کتنا وزن کم ہوا؟"),
    ("A2", "first", 0, "پہلے مہینے میں میرا 5 سے 6 کلو وزن کم ہوا۔"),
    ("A2b", "diet", 0, "ڈائٹ سے بھی، اور انجیکشن سے بھی۔"),
    ("A3", "mera", 0, "میری نیند کا نظام بہتر ہو گیا،"),
    ("A3", "mere", 0, "میرے ہارمونز متوازن ہونا شروع ہو گئے۔"),
    ("A3", "mera", 1, "میرا سائیکل بے قاعدہ تھا،"),
    ("A3", "woh", 0, "وہ باقاعدہ ہو گیا۔"),
    ("Q4", "aur", 0, "اور کیا آپ کو پی سی او ایس کا مسئلہ تھا؟"),
    ("A4", "ji", 0, "جی جی، پی سی او ایس کا مسئلہ تھا،"),
    ("A4", "jis", 0, "جس کی وجہ سے میرا سائیکل بے قاعدہ تھا۔"),
    ("Q5", "aap", 0, "کیا آپ کے گھر والوں نے آپ میں کوئی تبدیلی دیکھی؟"),
    ("A5", "ji", 0, "جی، میرے سسرال والوں نے بھی بہت تبدیلی دیکھی ہے،"),
    ("A5", "meri", 0, "میری امی اور بہنیں سب یہی کہہ رہی ہیں"),
    ("A5", "aap", 0, "کہ آپ کا جسم شیپ میں آنا شروع ہو گیا ہے۔"),
    ("A5", "pehle", 0, "پہلے چہرہ پھولا ہوا سا تھا، جسم بھی بھرا بھرا تھا،"),
    ("A5", "woh", 0, "اب جسم بالکل شیپ میں آتا جا رہا ہے۔"),
    ("Q6", "aap", 0, "آپ کیا مشورہ دیتی ہیں؟"),
    ("A6", "main", 0, "میں سب کو یہی مشورہ دوں گی"),
    ("A6", "ke", 0, "کہ وہ آپ کے پاس آئیں،"),
    ("A6", "aur", 0, "اور اپنا وزن کم کریں۔"),
    ("Q7", "aap", 0, "باقی جن فیملیز کا وزن زیادہ ہے،"),
    ("Q7", "un", 0, "آپ اُن کے شوہروں کو کیا مشورہ دیں گے؟"),
    ("H7", "apni", 0, "اپنی بیوی کو خوبصورت دیکھنا چاہتے ہیں،"),
    ("H7", "ya", 0, "یا اپنے گھر والوں کو خوبصورت دیکھنا چاہتے ہیں۔"),
]
ORDER = list(dict.fromkeys(p["lab"] for p in edl))
items = []
for i, (lab, w, k, txt) in enumerate(LINES):
    s = at(w, lab, k) - 0.06
    nxt = LINES[i + 1] if i + 1 < len(LINES) else None
    e = SEC[lab][1] - 0.04
    if nxt and nxt[0] == lab: e = at(nxt[1], nxt[0], nxt[2]) - 0.06
    elif nxt and ORDER.index(nxt[0]) == ORDER.index(lab) + 1: e = min(SEC[lab][1] + 0.15, at(nxt[1], nxt[0], nxt[2]) - 0.06)
    items.append(dict(a=round(max(0.0, s), 3), b=round(min(e, tl["END"] - 0.05), 3), text=txt, lab=lab))
for x, y in zip(items, items[1:]): x["b"] = min(x["b"], y["a"])

S = 2; NAVYB = (11, 31, 58); BLUE = (49, 192, 243)
font = ImageFont.truetype(FONT, 48 * S, layout_engine=ImageFont.Layout.RAQM)
try: font.set_variation_by_name("SemiBold")
except Exception: pass
def line_img(txt):
    f = font
    def ink(f):
        L = Image.new("L", (2400 * S, 300 * S), 0); ImageDraw.Draw(L).text((100 * S, 60 * S), txt, font=f, fill=255, direction="rtl", language="ur")
        return L.getbbox()
    bb = ink(f); tw = bb[2] - bb[0]
    if tw > 940 * S: f = font.font_variant(size=int(48 * S * 940 * S / tw)); bb = ink(f); tw = bb[2] - bb[0]
    th = bb[3] - bb[1]; padx, pady = 36 * S, 18 * S
    bw, bh = tw + 2 * padx, max(th + 2 * pady, 80 * S)
    im = Image.new("RGBA", (FW * S, SH * S), (0, 0, 0, 0))
    x0, y0 = (FW * S - bw) // 2, (SH * S - bh) // 2
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 8 * S, x0 + bw, y0 + bh + 8 * S], 22 * S, fill=110)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(12 * S)))
    box = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 22 * S, fill=NAVYB + (214,), outline=BLUE + (150,), width=2 * S)
    im.alpha_composite(box); d = ImageDraw.Draw(im)
    tx = x0 + padx - (bb[0] - 100 * S); ty = y0 + pady - (bb[1] - 60 * S)
    d.text((tx, ty + 2 * S), txt, font=f, fill=(0, 0, 0, 120), direction="rtl", language="ur")
    d.text((tx, ty), txt, font=f, fill=(255, 255, 255, 255), direction="rtl", language="ur")
    return im.resize((FW, SH), Image.LANCZOS)
imgs = [line_img(x["text"]) for x in items]
N = int(round(tl["TOTAL"] * FPS)) + 2; FADE = 4
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{SH}", "-r", "30", "-i", "-",
                      "-c:v", "png", "-f", "mov", f"{W}/assets/urdu.mov"], stdin=subprocess.PIPE)
blank = np.zeros((SH, FW, 4), np.uint8)
arr = [np.array(im, np.float32) for im in imgs]
for i in range(N):
    t = i / FPS; out = None
    for k, x in enumerate(items):
        if x["a"] - 0.001 <= t < x["b"]:
            fi = min(1, (t - x["a"]) * FPS / FADE + 0.25); fo = min(1, (x["b"] - t) * FPS / FADE)
            o = arr[k].copy(); o[..., 3] *= max(0, min(fi, fo)); out = o.astype(np.uint8); break
    p.stdin.write((out if out is not None else blank).tobytes())
p.stdin.close(); p.wait()
sheet = Image.new("RGBA", (FW, SH * 6), (120, 120, 120, 255))
for k, im in enumerate(imgs[:6]): sheet.alpha_composite(im, (0, k * SH))
sheet.save(f"{W}/assets/urdu_preview.png")
tl["urdu"] = dict(y=Y, h=SH, lines=items)
json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1, ensure_ascii=False)
for x in items: print(f"{x['a']:6.2f}-{x['b']:6.2f} {x['lab']:4s} {x['text']}")
