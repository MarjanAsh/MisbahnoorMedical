"""Pre-rendered assets for the MNMC patient-review reel (navy / white / gold).
Adapted from reel/v3/assets.py (v4 style): photo cards with pop-in + shadow, light-leak track,
end-card background. New: gold card border, navy-washed end background, animated official logo."""
import numpy as np, subprocess, math, sys, json
from PIL import Image, ImageFilter, ImageDraw
A = sys.argv[1]           # assets dir (inputs + outputs)
SRC = sys.argv[2]         # source video (for the prescription-pad still)
TOTAL = float(sys.argv[3])
EV = json.loads(sys.argv[4])  # light-leak event times
FPS = 30; W, H = 1080, 1920
GOLD = (242, 193, 78); NAVY = (11, 31, 58)

def ease_out_back(x, s=1.6): x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_in(x): return x * x * x
def ease_out(x): return 1 - (1 - x) ** 3

def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    img.putalpha(m); return img

def card_clip(name, im, dur, cw=760, cy=740, kb=(1.0, 1.08), pan=(0, 0), border=GOLD):
    im = im.convert("RGB"); ar = im.size[1] / im.size[0]; ch = int(cw * ar)
    n = int(round(dur * FPS)); tin = 9; tout = 8
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-c:v", "png", "-f", "mov", f"{A}/{name}"], stdin=subprocess.PIPE)
    sh = Image.new("L", (cw + 160, ch + 160), 0); ImageDraw.Draw(sh).rounded_rectangle([80, 95, 80 + cw, 95 + ch], 40, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    for i in range(n):
        u = i / (n - 1); z = kb[0] + (kb[1] - kb[0]) * u
        iw, ih = im.size; sw, shh = iw / z, ih / z
        ox = (iw - sw) / 2 + pan[0] * u * iw; oy = (ih - shh) / 2 + pan[1] * u * ih
        inner = im.crop((int(ox), int(oy), int(ox + sw), int(oy + shh))).resize((cw, ch), Image.LANCZOS)
        if border:
            ImageDraw.Draw(inner).rounded_rectangle([2, 2, cw - 3, ch - 3], 38, outline=border, width=5)
        if i < tin: a = i / tin; s = 0.55 + 0.45 * ease_out_back(a); dy = (1 - a) * 140; op = min(1, a * 1.6); blur = (1 - a) * 6
        elif i >= n - tout: a = (i - (n - tout)) / tout; s = 1 - 0.22 * ease_in(a); dy = -a * 60; op = 1 - a; blur = a * 5
        else: s = 1; dy = 0; op = 1; blur = 0
        c = rounded(inner.copy(), 40)
        if blur > 0.3: c = c.filter(ImageFilter.GaussianBlur(blur))
        cs = (max(2, int(cw * s)), max(2, int(ch * s))); c = c.resize(cs, Image.LANCZOS)
        shs = sh.resize((int(sh.size[0] * s), int(sh.size[1] * s)), Image.BILINEAR)
        f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cx = W // 2; y = cy + dy
        shadow = Image.new("RGBA", shs.size, (0, 0, 0, 255)); shadow.putalpha(shs.point(lambda v: int(v * op)))
        f.alpha_composite(shadow, (int(cx - shs.size[0] / 2), int(y - shs.size[1] / 2)))
        al = np.array(c.getchannel("A"), dtype=np.float32) * op; c.putalpha(Image.fromarray(al.astype(np.uint8)))
        f.alpha_composite(c, (int(cx - cs[0] / 2), int(y - cs[1] / 2)))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

# 1) photo cards (real images only)
card_clip("c_loc.mov", Image.open(f"{A}/A.png"), 2.70, cw=660, cy=770, kb=(1.0, 1.07))  # top edge y~360, clear of header pill
rx = subprocess.run(["ffmpeg", "-v", "error", "-ss", "162.55", "-i", SRC, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                    capture_output=True, check=True).stdout
open(f"{A}/rx_frame.png", "wb").write(rx)
rxi = Image.open(f"{A}/rx_frame.png").convert("RGB").crop((450, 1330, 1080, 1920))
rxi.save(f"{A}/rx_card.png")
card_clip("c_rx.mov", rxi, 1.75, cw=800, cy=760, kb=(1.0, 1.06), pan=(-0.02, 0))

# 2) gold light-leak track (270x480, screen-blended later)
LW, LH = 270, 480; N = int(TOTAL * FPS) + 2
GAIN = 0.6   # bright white-wall footage: a softer warm glow instead of a white-out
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
            col = np.array([255, 160, 62], np.float32) / 255; core = np.array([255, 236, 196], np.float32) / 255
            img = (r[..., None] * col * 0.95 + (r ** 3)[..., None] * core * 0.9) * a * GAIN
            fr = (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()
    p.stdin.write(fr or blank)
p.stdin.close(); p.wait()

# 3) end-card background: blurred real exterior, navy wash, soft vignette
im = Image.open(f"{A}/A.png").convert("RGB")
big = im.resize((int(1920 * im.size[0] / im.size[1]), 1920), Image.LANCZOS)
c = Image.new("RGB", (1080, 1920)); c.paste(big, ((1080 - big.size[0]) // 2, 0))
c = c.filter(ImageFilter.GaussianBlur(30))
arr = np.array(c).astype(np.float32)
yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
v = np.clip(1 - (((xx - 540) / 900) ** 2 + ((yy - 900) / 1300) ** 2), 0, 1)[..., None]
wash = 0.80 - 0.10 * v
arr = arr * (1 - wash) + np.array(NAVY, np.float32) * wash
arr *= (0.78 + 0.22 * v)
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f"{A}/endbg.png")

# 4) animated official logo for the end card (RGBA mov, 4.5 s): pop + settle, soft glow
logo = Image.open(f"{A}/mnmc_logo_white.png").convert("RGBA")
LWD = 600; lg = logo.resize((LWD, int(LWD * logo.size[1] / logo.size[0])), Image.LANCZOS)
glow = Image.new("RGBA", (lg.size[0] + 200, lg.size[1] + 200), (0, 0, 0, 0))
ga = Image.new("L", glow.size, 0); ga.paste(lg.getchannel("A"), (100, 100)); ga = ga.filter(ImageFilter.GaussianBlur(40))
glow = Image.new("RGBA", glow.size, GOLD + (0,)); glow.putalpha(ga.point(lambda q: int(q * 0.35)))
n = int(4.5 * FPS); CY = 520
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "png", "-f", "mov", f"{A}/logo_end.mov"], stdin=subprocess.PIPE)
for i in range(n):
    t = i / FPS; a = min(1, max(0, (t - 0.10) / 0.45))
    s = (0.7 + 0.3 * ease_out_back(a)) * (1 + 0.025 * t / 4.5)
    op = ease_out(min(1, a * 1.4))
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if op > 0:
        for src, base in ((glow, glow.size), (lg, lg.size)):
            sz = (max(2, int(base[0] * s)), max(2, int(base[1] * s)))
            r = src.resize(sz, Image.LANCZOS)
            al = np.array(r.getchannel("A"), np.float32) * op; r.putalpha(Image.fromarray(al.astype(np.uint8)))
            f.alpha_composite(r, (int(W / 2 - sz[0] / 2), int(CY - sz[1] / 2)))
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()

# 5) small header logo (static PNG; overlaid with fades in build)
hl = logo.resize((118, int(118 * logo.size[1] / logo.size[0])), Image.LANCZOS); hl.save(f"{A}/logo_head.png")
print("assets ok", hl.size, lg.size)
