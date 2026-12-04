"""QA contact sheet: frames at given times, labelled, 4 per row at 270x480."""
import subprocess, sys, io
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]; ts = [float(t) for t in sys.argv[3].split(",")]
tw, th = 270, 480; cols = 6; rows = (len(ts) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
for i, t in enumerate(ts):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = (i % cols) * tw, (i // cols) * (th + 24); sheet.paste(im, (x, y + 24)); d.text((x + 6, y + 5), f"{t:.2f}s", fill=(255, 220, 120))
sheet.save(out, quality=88)
print(out, sheet.size)
