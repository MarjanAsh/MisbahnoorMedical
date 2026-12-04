"""Cut the kept pieces out of the source one by one (accurate seek, re-encode), then join them:
video intermediate (high quality) + voice wav with 15 ms fades at every cut."""
import json, subprocess, sys, os
SRC, W = sys.argv[1], sys.argv[2]
edl = json.load(open(f"{W}/edl.json"))
os.makedirs(f"{W}/pieces", exist_ok=True)
lst = open(f"{W}/pieces/list.txt", "w")
for k, p in enumerate(edl):
    a, b = p["src_in"], p["src_out"]; d = b - a
    n = round(d * 30)
    out = f"{W}/pieces/p{k:02d}.mov"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.4f}", "-i", SRC, "-t", f"{d:.4f}",
                    "-vf", "fps=30", "-frames:v", str(n),
                    "-af", f"afade=t=in:d=0.015,afade=t=out:st={d-0.015:.4f}:d=0.015,apad,atrim=0:{n/30:.4f}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s24le", "-ar", "48000", out], check=True)
    lst.write(f"file 'p{k:02d}.mov'\n")
lst.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/pieces/list.txt",
                "-map", "0:v", "-c:v", "copy", f"{W}/aroll.mp4",
                "-map", "0:a", "-c:a", "pcm_s24le", f"{W}/aroll_voice.wav"], check=True)
print("aroll ok")
