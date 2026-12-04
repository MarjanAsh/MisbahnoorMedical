"""Pre-rendered assets for the MNMC patient-review reel v2 (weight-loss-reel look).
 - emoji chips: white pill, colour emoji, navy text, blue check badge; pop in / fade out (RGBA mov, 1080x220 strip)
 - photo cards: real MNMC images, white border, soft shadow, pop-in (RGBA mov, full frame)
 - warm light-leak track for the transitions
Usage: python3 -I assets.py WORKDIR SHARED_ASSETS_DIR"""
import json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, SA = sys.argv[1], sys.argv[2]
A = f"{W}/assets"; os.makedirs(A, exist_ok=True)
FPS = 30; FW, FH = 1080, 1920
BLUE = (49, 192, 243); NAVY = (14, 27, 58); PILL = (246, 247, 244)
tl = json.load(open(f"{W}/timeline.json"))
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
TXT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 46)

def ease_out_back(x, s=1.7): x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_in(x): return x * x * x

def chip_png(emoji, text, check):
    """the chip at 2x for clean edges, returned at 1x (RGBA, tight + shadow margin)"""
    S = 2; H = 92 * S; pad = 30 * S; es = 58 * S; gap = 16 * S; cs = 44 * S
    e = Image.new("RGBA", (136, 136), (0, 0, 0, 0)); ImageDraw.Draw(e).text((0, 0), emoji, font=EMO, embedded_color=True)
    e = e.crop(e.getbbox()).resize((es, es), Image.LANCZOS)
    f2 = TXT.font_variant(size=46 * S); tw = int(f2.getlength(text))
    w = pad + es + gap + tw + (gap + cs if check else 0) + pad
    M = 40 * S
    im = Image.new("RGBA", (w + 2 * M, H + 2 * M), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([M, M + 10 * S, M + w, M + H + 10 * S], H // 2, fill=90)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(16 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([M, M, M + w, M + H], H // 2, fill=PILL + (255,))
    im.alpha_composite(e, (M + pad, M + (H - es) // 2))
    asc, desc = f2.getmetrics()
    d.text((M + pad + es + gap, M + H // 2), text, font=f2, fill=NAVY, anchor="lm")
    if check:
        cx = M + pad + es + gap + tw + gap + cs // 2; cy = M + H // 2; r = cs // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE)
        k = r / 22
        d.line([(cx - 10 * k, cy + 1 * k), (cx - 3 * k, cy + 8 * k), (cx + 11 * k, cy - 7 * k)], fill=(255, 255, 255), width=int(5 * k), joint="curve")
    return im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS)

def chip_mov(name, c, dur):
    n = max(8, int(round(dur * FPS))); tin, tout = 9, 6
    CH = 220
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{CH}", "-r", "30", "-i", "-",
                          "-c:v", "png", "-f", "mov", f"{A}/{name}"], stdin=subprocess.PIPE)
    for i in range(n):
        if i < tin: a = i / tin; s = 0.6 + 0.4 * ease_out_back(a); op = min(1, a * 1.8); dy = (1 - a) * 18
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.08 * ease_in(a); op = 1 - a; dy = 0
        else: s = 1; op = 1; dy = 0
        sz = (max(2, int(c.size[0] * s)), max(2, int(c.size[1] * s)))
        r = c.resize(sz, Image.LANCZOS)
        al = np.array(r.getchannel("A"), np.float32) * op; r.putalpha(Image.fromarray(al.astype(np.uint8)))
        f = Image.new("RGBA", (FW, CH), (0, 0, 0, 0)); f.alpha_composite(r, (int(FW / 2 - sz[0] / 2), int(CH / 2 - sz[1] / 2 + dy)))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

for k, ch in enumerate(tl["chips"]):
    c = chip_png(ch["emoji"], ch["text"], ch["check"])
    assert c.size[0] <= FW - 40, (ch["text"], c.size)
    chip_mov(f"chip{k:02d}.mov", c, ch["b"] - ch["a"])
    if k == 0: c.save(f"{A}/chip_preview.png")
print("chips", len(tl["chips"]))

# ---------- photo cards ----------
def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    img.putalpha(m); return img
def card_clip(name, im, dur, cw, cy, kb=(1.0, 1.07), pan=(0, 0)):
    im = im.convert("RGB"); ch = int(cw * im.size[1] / im.size[0]); n = int(round(dur * FPS)); tin, tout = 9, 7
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{FH}", "-r", "30", "-i", "-",
                          "-c:v", "png", "-f", "mov", f"{A}/{name}"], stdin=subprocess.PIPE)
    sh = Image.new("L", (cw + 160, ch + 160), 0); ImageDraw.Draw(sh).rounded_rectangle([80, 95, 80 + cw, 95 + ch], 40, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    for i in range(n):
        u = i / (n - 1); z = kb[0] + (kb[1] - kb[0]) * u
        iw, ih = im.size; sw, shh = iw / z, ih / z
        ox = (iw - sw) / 2 + pan[0] * u * iw; oy = (ih - shh) / 2 + pan[1] * u * ih
        inner = im.crop((int(ox), int(oy), int(ox + sw), int(oy + shh))).resize((cw, ch), Image.LANCZOS)
        ImageDraw.Draw(inner).rounded_rectangle([2, 2, cw - 3, ch - 3], 36, outline=(255, 255, 255), width=8)
        if i < tin: a = i / tin; s = 0.55 + 0.45 * ease_out_back(a, 1.6); dy = (1 - a) * 140; op = min(1, a * 1.6); blur = (1 - a) * 6
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.22 * ease_in(a); dy = -a * 60; op = 1 - a; blur = a * 5
        else: s = 1; dy = 0; op = 1; blur = 0
        c = rounded(inner.copy(), 38)
        if blur > 0.3: c = c.filter(ImageFilter.GaussianBlur(blur))
        cs = (max(2, int(cw * s)), max(2, int(ch * s))); c = c.resize(cs, Image.LANCZOS)
        shs = sh.resize((int(sh.size[0] * s), int(sh.size[1] * s)), Image.BILINEAR)
        f = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); y = cy + dy
        shadow = Image.new("RGBA", shs.size, (0, 0, 0, 255)); shadow.putalpha(shs.point(lambda v: int(v * op)))
        f.alpha_composite(shadow, (int(FW / 2 - shs.size[0] / 2), int(y - shs.size[1] / 2)))
        al = np.array(c.getchannel("A"), dtype=np.float32) * op; c.putalpha(Image.fromarray(al.astype(np.uint8)))
        f.alpha_composite(c, (int(FW / 2 - cs[0] / 2), int(y - cs[1] / 2)))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
for c in tl["cards"]:
    card_clip(c["file"], Image.open(f"{SA}/{c['img']}"), c["b"] - c["a"], c["cw"], c["cy"], pan=tuple(c["pan"]))
print("cards", len(tl["cards"]))

# ---------- warm light-leak track ----------
LW, LH = 270, 480; N = int(tl["TOTAL"] * FPS) + 2; EV = tl["leaks"]; GAIN = 0.6
yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LW}x{LH}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv444p", f"{A}/leak.mp4"], stdin=subprocess.PIPE)
blank = np.zeros((LH, LW, 3), np.uint8).tobytes()
for i in range(N):
    t = i / FPS; fr = None
    for k, e in enumerate(EV):
        d = t - (e - 0.18)
        if 0 <= d < 0.5:
            a = math.sin(math.pi * d / 0.5) ** 1.5
            sx = LW * (1.15 - 1.4 * d / 0.5) if k % 2 == 0 else LW * (-0.15 + 1.4 * d / 0.5); sy = LH * (0.25 + 0.3 * d / 0.5)
            r = np.exp(-(((xx - sx) / (LW * 0.75)) ** 2 + ((yy - sy) / (LH * 0.5)) ** 2))
            c1 = np.array([255, 160, 62], np.float32) / 255; core = np.array([255, 236, 196], np.float32) / 255
            img = (r[..., None] * c1 * 0.95 + (r ** 3)[..., None] * core * 0.9) * a * GAIN
            fr = (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()
    p.stdin.write(fr or blank)
p.stdin.close(); p.wait()
for f in ("endbg.png", "logo_end.mov", "logo_head.png", "gluco.png", "sleep.png", "ot.png"): shutil.copy(f"{SA}/{f}", f"{A}/{f}")
print("assets ok")
