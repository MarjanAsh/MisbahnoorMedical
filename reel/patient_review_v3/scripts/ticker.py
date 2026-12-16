"""Doctor ticker for the MNMC patient-review reel v3: a navy band under the brand tag with the doctor's name,
qualifications and both phone numbers scrolling right-to-left for the whole reel (end card included).
Writes WORKDIR/assets/ticker.mov (1080x64 RGBA, png) and ticker_preview.png.  Usage: python3 -I ticker.py WORKDIR"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; A = f"{W}/assets"
tl = json.load(open(f"{W}/timeline.json"))
FPS = 30; FW, H = 1080, 64; S = 2; SPEED = 120            # 120 px/s = exactly 4 px a frame, so the scroll never judders
BLUE = (49, 192, 243); NAVY = (11, 31, 58); WHITE = (255, 255, 255)
F = "/usr/share/fonts/opentype/inter/"
BOLD = ImageFont.truetype(F + "Inter-Bold.otf", 31 * S); SEMI = ImageFont.truetype(F + "Inter-SemiBold.otf", 30 * S)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch, size):
    e = Image.new("RGBA", (136, 136), (0, 0, 0, 0)); ImageDraw.Draw(e).text((0, 0), ch, font=EMO, embedded_color=True)
    return e.crop(e.getbbox()).resize((size, size), Image.LANCZOS)
SEP = ("sep",)
ITEMS = [("t", "Dr. Asim Iqbal", BOLD, WHITE), ("t", "  (FCPS, MRCP-UK)", BOLD, BLUE), SEP,
         ("t", "Certified in Diabetes from Aga Khan Medical University", SEMI, WHITE), SEP,
         ("e", "📞"), ("t", " 0316-8021067", BOLD, WHITE), SEP,
         ("e", "📞"), ("t", " 042-32460381", BOLD, WHITE), SEP]
GAP = 34 * S; ES = 32 * S
def width(it):
    if it[0] == "sep": return 2 * GAP + 12 * S
    if it[0] == "e": return ES
    return int(it[2].getlength(it[1]))
U2 = sum(width(i) for i in ITEMS); U = U2 // S; U2 = U * S          # one repeat, in 1x pixels (integer)
reps = 2 + FW // U
strip = Image.new("RGBA", (U2 * reps, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(strip)
cy = H * S // 2 + 1 * S
x = 0
for r in range(reps):
    x = r * U2
    for it in ITEMS:
        if it[0] == "sep":
            d.ellipse([x + GAP, cy - 6 * S, x + GAP + 12 * S, cy + 6 * S], fill=BLUE)
        elif it[0] == "e":
            strip.alpha_composite(emoji(it[1], ES), (x, cy - ES // 2))
        else:
            d.text((x, cy), it[1], font=it[2], fill=it[3], anchor="lm")
        x += width(it)
strip = strip.resize((U * reps, H), Image.LANCZOS)
# band: navy, slight vertical gradient, blue hairlines; text faded out at both ends
yy = np.linspace(0, 1, H)[:, None]
band = np.zeros((H, FW, 4), np.float32)
band[..., :3] = np.array(NAVY, np.float32) * (1.08 - 0.16 * yy)[..., None]
band[..., 3] = 232
band[:2, :, :3] = BLUE; band[:2, :, 3] = 235; band[-2:, :, :3] = BLUE; band[-2:, :, 3] = 235
band = Image.fromarray(band.clip(0, 255).astype(np.uint8), "RGBA")
ramp = np.ones(FW, np.float32); FE = 90
ramp[:FE] = np.linspace(0, 1, FE) ** 1.5; ramp[-FE:] = np.linspace(1, 0, FE) ** 1.5
N = int(round(tl["TOTAL"] * FPS)) + 2; FIN = 12
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "png", "-f", "mov", f"{A}/ticker.mov"], stdin=subprocess.PIPE)
sa = np.array(strip, np.float32)
for i in range(N):
    off = (i * SPEED // FPS) % U
    txt = sa[:, off:off + FW].copy(); txt[..., 3] *= ramp[None, :]
    a = txt[..., 3:4] / 255
    fr = np.array(band, np.float32)
    rgb = txt[..., :3] * a + fr[..., :3] * (1 - a)
    al = fr[..., 3:4] / 255 + a * (1 - fr[..., 3:4] / 255)
    out = np.concatenate([rgb, al * 255], -1)
    if i < FIN: out[..., 3] *= (i + 1) / FIN
    out = out.clip(0, 255).astype(np.uint8)
    if i == 75: Image.fromarray(out, "RGBA").save(f"{A}/ticker_preview.png")
    p.stdin.write(out.tobytes())
p.stdin.close(); p.wait()
print("ticker ok", N, "frames, unit", U, "px, cycle", round(U / SPEED, 1), "s")
