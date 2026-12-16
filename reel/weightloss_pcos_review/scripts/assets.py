"""Pre-rendered graphics for the 1-minute weight-loss / PCOS review reel. Every icon is a 3D render (Microsoft Fluent
Emoji 3D, MIT licence) - no emoji font anywhere.
 - chips: white pill, 3D icon, navy text, blue check badge; pop in / fade out          -> chipNN.mov (1080x220 RGBA)
 - icons: a 3D icon with a soft shadow that pops in, floats and fades                  -> icoNN.mov (RGBA)
 - checklist cards (three improvements; the husband's points), rows ticked on the spoken words -> checklist.mov, points.mov
 - B-roll: stock clip as a rounded card over its own blurred, darkened copy             -> brNN.mp4 (full frame)
 - clinic photo card (real MNMC exterior), warm light-leak track, end-card plates
Usage: python3 -I assets.py WORKDIR SHARED_ASSETS_DIR ICON_DIR BROLL_DIR"""
import json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, SA, ICD, BRD = sys.argv[1:5]
A = f"{W}/assets"; os.makedirs(A, exist_ok=True)
FPS = 30; FW, FH = 1080, 1920
BLUE = (49, 192, 243); NAVY = (14, 27, 58); NAVYB = (11, 31, 58); PILL = (246, 247, 244)
tl = json.load(open(f"{W}/timeline.json"))
FD = "/usr/share/fonts/opentype/inter/"
def font(face, size): return ImageFont.truetype(FD + face + ".otf", size)
_ic = {}
def ic(name):
    if name not in _ic: _ic[name] = Image.open(f"{ICD}/{name}.png").convert("RGBA")
    return _ic[name]
def ease_out_back(x, s=1.7): x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x * x * x
def writer(path, w, h, codec="png"):
    args = ["-c:v", "png", "-f", "mov"] if codec == "png" else ["-c:v", "libx264", "-crf", "13", "-preset", "medium", "-pix_fmt", "yuv420p"]
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba" if codec == "png" else "rgb24",
                             "-s", f"{w}x{h}", "-r", "30", "-i", "-", *args, path], stdin=subprocess.PIPE)
def with_alpha(im, op):
    if op >= 0.999: return im
    im = im.copy(); al = np.array(im.getchannel("A"), np.float32) * max(0, op); im.putalpha(Image.fromarray(al.astype(np.uint8))); return im
def shadowed(icon, size, blur=None):
    """icon at size x size plus a soft drop shadow, on a transparent square 1.5x size"""
    B = int(size * 1.5) // 2 * 2; im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    i = icon.resize((size, size), Image.LANCZOS); o = (B - size) // 2
    sh = Image.new("L", (B, B), 0); sh.paste(i.getchannel("A").point(lambda v: v * 0.45), (o, o + max(3, size // 18)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur or max(3, size / 16)))
    im.paste(Image.new("RGBA", (B, B), (0, 10, 30, 255)), (0, 0), sh); im.alpha_composite(i, (o, o)); return im

# ---------- chips ----------
TXT = font("Inter-Bold", 46)
def chip_png(iname, text, check):
    S = 2; H = 92 * S; pad = 26 * S; es = 66 * S; gap = 14 * S; cs = 44 * S
    e = ic(iname).resize((es, es), Image.LANCZOS)
    f2 = TXT.font_variant(size=46 * S); tw = int(f2.getlength(text))
    w = pad + es + gap + tw + (gap + cs if check else 0) + pad + 6 * S
    M = 40 * S
    im = Image.new("RGBA", (w + 2 * M, H + 2 * M), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([M, M + 10 * S, M + w, M + H + 10 * S], H // 2, fill=90)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(16 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([M, M, M + w, M + H], H // 2, fill=PILL + (255,))
    esh = Image.new("L", im.size, 0); esh.paste(e.getchannel("A").point(lambda v: v * 0.35), (M + pad, M + (H - es) // 2 + 4 * S))
    im.paste(Image.new("RGBA", im.size, (0, 10, 30, 255)), (0, 0), esh.filter(ImageFilter.GaussianBlur(4 * S)))
    im.alpha_composite(e, (M + pad, M + (H - es) // 2))
    d = ImageDraw.Draw(im)
    d.text((M + pad + es + gap, M + H // 2), text, font=f2, fill=NAVY, anchor="lm")
    if check:
        cx = M + pad + es + gap + tw + gap + cs // 2 + 4 * S; cy = M + H // 2; r = cs // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE)
        k = r / 22
        d.line([(cx - 10 * k, cy + 1 * k), (cx - 3 * k, cy + 8 * k), (cx + 11 * k, cy - 7 * k)], fill=(255, 255, 255), width=int(5 * k), joint="curve")
    return im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS)
def chip_mov(name, c, dur):
    n = max(8, int(round(dur * FPS))); tin, tout = 9, 6; CH = 220
    p = writer(f"{A}/{name}", FW, CH)
    for i in range(n):
        if i < tin: a = i / tin; s = 0.6 + 0.4 * ease_out_back(a); op = min(1, a * 1.8); dy = (1 - a) * 18
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.08 * ease_in(a); op = 1 - a; dy = 0
        else: s = 1; op = 1; dy = 0
        sz = (max(2, int(c.size[0] * s)), max(2, int(c.size[1] * s)))
        r = with_alpha(c.resize(sz, Image.LANCZOS), op)
        f = Image.new("RGBA", (FW, CH), (0, 0, 0, 0)); f.alpha_composite(r, (int(FW / 2 - sz[0] / 2), int(CH / 2 - sz[1] / 2 + dy)))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
for k, ch in enumerate(tl["chips"]):
    c = chip_png(ch["icon"], ch["text"], ch["check"])
    assert c.size[0] <= FW - 20, (ch["text"], c.size)
    chip_mov(f"chip{k:02d}.mov", c, ch["b"] - ch["a"])
    if k == 1: c.save(f"{A}/chip_preview.png")
print("chips", len(tl["chips"]))

# ---------- 3D icon pops ----------
for k, it in enumerate(tl["icons"]):
    size = it["size"]; base = shadowed(ic(it["name"]), size * 2); B = base.size[0] // 2
    n = max(8, int(round((it["b"] - it["a"]) * FPS))); tin, tout = 10, 6
    p = writer(f"{A}/ico{k:02d}.mov", B, B)
    ph = k * 1.7
    for i in range(n):
        t = i / FPS
        if i < tin: a = i / tin; s = 0.25 + 0.75 * ease_out_back(a, 2.2); op = min(1, a * 2); rot = -16 * (1 - ease_out(a))
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.15 * ease_in(a); op = 1 - a; rot = 0
        else: s = 1; op = 1; rot = 0
        bob = 3.0 * math.sin(2 * math.pi * t / 2.4 + ph) * min(1, i / tin); rot += 2.0 * math.sin(2 * math.pi * t / 3.1 + ph)
        sz = max(4, int(B * s)) // 2 * 2
        r = base.resize((sz * 2, sz * 2), Image.LANCZOS).rotate(rot, Image.BICUBIC).resize((sz, sz), Image.LANCZOS)
        f = Image.new("RGBA", (B, B), (0, 0, 0, 0)); f.alpha_composite(with_alpha(r, op), ((B - sz) // 2, int((B - sz) / 2 + bob)))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    it["box"] = B
json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1, ensure_ascii=False)
print("icons", len(tl["icons"]))

# ---------- checklist cards: the three improvements (A3) and the husband's points (H7) ----------
def card_mov(cl, out, PX0=150, PX1=930, ROWFS=44, preview=None):
    nr = len(cl["rows"]); S = 2; PY0 = 20; PY1 = 94 + 80 * nr; CW, CHT = FW, PY1 + 26
    HDR = font("Inter-Black", 32 * S); ROW = font("Inter-Bold", ROWFS * S)
    def panel():
        im = Image.new("RGBA", (CW * S, CHT * S), (0, 0, 0, 0))
        sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([PX0 * S, (PY0 + 12) * S, PX1 * S, (PY1 + 12) * S], 34 * S, fill=110)
        im.putalpha(sh.filter(ImageFilter.GaussianBlur(18 * S)))
        body = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(body)
        d.rounded_rectangle([PX0 * S, PY0 * S, PX1 * S, PY1 * S], 34 * S, fill=NAVYB + (222,), outline=BLUE + (255,), width=3 * S)
        im.alpha_composite(body)
        d = ImageDraw.Draw(im)
        tx = cl["title"]; sp = 6 * S; x = 540 * S - (HDR.getlength(tx) + sp * (len(tx) - 1)) / 2
        for ch in tx: d.text((x, 54 * S), ch, font=HDR, fill=BLUE, anchor="lm"); x += HDR.getlength(ch) + sp
        d.line([(PX0 + 40) * S, 84 * S, (PX1 - 40) * S, 84 * S], fill=(255, 255, 255, 50), width=2 * S)
        return im.resize((CW, CHT), Image.LANCZOS)
    PAN = panel()
    ROWY = [128 + 80 * k for k in range(nr)]
    def row_img(r, ticked_s):
        """one row at 2x: icon, text, check badge (empty ring, or filled scaled by ticked_s)"""
        im = Image.new("RGBA", ((PX1 - PX0) * S, 80 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cy = 40 * S
        sic = shadowed(ic(r["icon"]), 64 * S); im.alpha_composite(sic, (int(60 * S - sic.size[0] / 2), int(cy - sic.size[1] / 2)))
        d.text((110 * S, cy), r["text"], font=ROW, fill=(255, 255, 255), anchor="lm")
        cx = (PX1 - PX0 - 62) * S; R = 24 * S
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255, 90), width=3 * S)
        if ticked_s > 0.01:
            R2 = R * ticked_s; d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=BLUE + (255,))
            k = R2 / 22
            d.line([(cx - 10 * k, cy + 1 * k), (cx - 3 * k, cy + 8 * k), (cx + 11 * k, cy - 7 * k)], fill=(255, 255, 255), width=max(1, int(5 * k)), joint="curve")
        return im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS)
    for r in cl["rows"]:
        tw = ROW.getlength(r["text"]) / S; room = (PX1 - PX0 - 62 - 24 - 14) - 110
        assert tw <= room, (r["text"], tw, room)
    n = int(round((cl["b"] - cl["a"]) * FPS)); tin, tout = 9, 7
    p = writer(f"{A}/{out}", CW, CHT)
    cache = {}
    for i in range(n):
        t = cl["a"] + i / FPS
        if i < tin: a = i / tin; s = 0.9 + 0.1 * ease_out_back(a); op = min(1, a * 1.6)
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.05 * ease_in(a); op = 1 - a
        else: s = 1; op = 1
        f = PAN.copy()
        for r, y in zip(cl["rows"], ROWY):
            u = (t - r["show"]) * FPS / 8
            if u <= 0: continue
            u = min(1, u); v = (t - r["tick"]) * FPS / 7
            ts_ = 0 if v <= 0 else (ease_out_back(min(1, v), 2.4) if v < 1 else 1)
            key = (r["text"], round(ts_, 2))
            if key not in cache: cache[key] = row_img(r, ts_)
            ri = with_alpha(cache[key], ease_out(u))
            f.alpha_composite(ri, (int(PX0 - 40 * (1 - ease_out(u))), y - 40))
        if s != 1:
            g = f.resize((int(CW * s), int(CHT * s)), Image.LANCZOS); f = Image.new("RGBA", (CW, CHT), (0, 0, 0, 0)); f.alpha_composite(g, ((CW - g.size[0]) // 2, (CHT - g.size[1]) // 2))
        f = with_alpha(f, op)
        if preview and abs(t - (cl["rows"][-1]["tick"] + 0.4)) < 0.02: f.save(f"{A}/{preview}")
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    print(out, n, "frames")
card_mov(tl["checklist"], "checklist.mov", preview="checklist_preview.png")
if "points" in tl: card_mov(tl["points"], "points.mov", PX0=90, PX1=990, ROWFS=42, preview="points_preview.png")

# ---------- B-roll cards (stock clips) ----------
BW_, BH_ = 1080, 1280; CWD = 900; CHD = int(CWD * BH_ / BW_); CYC = 880
mask = Image.new("L", (CWD, CHD), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, CWD - 1, CHD - 1], 40, fill=255)
shd = Image.new("L", (CWD + 200, CHD + 200), 0); ImageDraw.Draw(shd).rounded_rectangle([100, 118, 100 + CWD, 118 + CHD], 44, fill=170)
shd = shd.filter(ImageFilter.GaussianBlur(30))
for k, b in enumerate(tl["broll"]):
    d = b["b"] - b["a"]; n = int(round(d * FPS)) + 2
    src = f"{BRD}/{b['file']}"
    L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    k_ = max(1.0, (d + 0.15) / L)
    vf = (f"setpts={k_:.4f}*PTS,framerate=fps=30," if k_ > 1.0 else "fps=30,") + f"scale={BW_}:{BH_}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, BH_, BW_, 3)
    p = writer(f"{A}/br{k:02d}.mp4", FW, FH, codec="x264")
    for i in range(n):
        im = Image.fromarray(fr[min(i, len(fr) - 1)])
        bg = im.resize((135, 160), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((1620, 1920), Image.BICUBIC).crop((270, 0, 1350, 1920))
        bg = Image.fromarray((np.array(bg, np.float32) * 0.50 + np.array(NAVY, np.float32) * 0.18).clip(0, 255).astype(np.uint8))
        u = i / max(1, n - 1); z = 1.0 + 0.06 * u; sw, sh_ = BW_ / z, BH_ / z
        inner = im.crop((int((BW_ - sw) / 2), int((BH_ - sh_) / 2), int((BW_ + sw) / 2), int((BH_ + sh_) / 2))).resize((CWD, CHD), Image.LANCZOS)
        ImageDraw.Draw(inner).rounded_rectangle([2, 2, CWD - 3, CHD - 3], 38, outline=(255, 255, 255), width=7)
        a = min(1, i / 8); s = 0.92 + 0.08 * ease_out_back(a); dy = (1 - ease_out(a)) * 60
        cw, chh = int(CWD * s), int(CHD * s)
        card = inner.resize((cw, chh), Image.LANCZOS); m = mask.resize((cw, chh), Image.LANCZOS)
        ss = shd.resize((int(shd.size[0] * s), int(shd.size[1] * s)), Image.BILINEAR)
        frame = bg.convert("RGBA")
        frame.paste(Image.new("RGBA", ss.size, (0, 0, 0, 255)), (FW // 2 - ss.size[0] // 2, int(CYC + dy - ss.size[1] / 2)), ss)
        frame.paste(card, (FW // 2 - cw // 2, int(CYC + dy - chh / 2)), m)
        p.stdin.write(frame.convert("RGB").tobytes())
        if i == n // 2: frame.convert("RGB").save(f"{A}/br{k:02d}_preview.jpg", quality=85)
    p.stdin.close(); p.wait()
    b["out"] = f"br{k:02d}.mp4"
json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1, ensure_ascii=False)
print("broll", len(tl["broll"]))

# ---------- clinic photo card ----------
def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    img.putalpha(m); return img
def card_clip(name, im, dur, cw, cy, kb=(1.0, 1.07), pan=(0, 0)):
    im = im.convert("RGB"); ch = int(cw * im.size[1] / im.size[0]); n = int(round(dur * FPS)); tin, tout = 9, 7
    p = writer(f"{A}/{name}", FW, FH)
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
        f.alpha_composite(with_alpha(c, op), (int(FW / 2 - cs[0] / 2), int(y - cs[1] / 2)))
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
    t = i / FPS; fr_ = None
    for k, e in enumerate(EV):
        d = t - (e - 0.18)
        if 0 <= d < 0.5:
            a = math.sin(math.pi * d / 0.5) ** 1.5
            sx = LW * (1.15 - 1.4 * d / 0.5) if k % 2 == 0 else LW * (-0.15 + 1.4 * d / 0.5); sy = LH * (0.25 + 0.3 * d / 0.5)
            r = np.exp(-(((xx - sx) / (LW * 0.75)) ** 2 + ((yy - sy) / (LH * 0.5)) ** 2))
            c1 = np.array([255, 160, 62], np.float32) / 255; core = np.array([255, 236, 196], np.float32) / 255
            img = (r[..., None] * c1 * 0.95 + (r ** 3)[..., None] * core * 0.9) * a * GAIN
            fr_ = (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()
    p.stdin.write(fr_ or blank)
p.stdin.close(); p.wait()
for f in ("endbg.png", "logo_end.mov", "logo_head.png"): shutil.copy(f"{SA}/{f}", f"{A}/{f}")
print("assets ok")
