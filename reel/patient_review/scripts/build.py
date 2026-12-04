"""Video build for the MNMC patient-review reel (v4 pipeline, navy/white/gold branding).
A-roll punch-ins (zoom + horizontal focus, eased, motion-blurred), B-roll stills, photo cards, grade,
end card, gold light leaks, grain, ASS captions/graphics, then the official logo on top."""
import json, subprocess, sys
W, A, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
edl = json.load(open(f"{W}/edl.json")); plan = json.load(open(f"{W}/plan.json"))
END, TOTAL = plan["END"], plan["TOTAL"]

def o(t):
    best = None
    for p in edl:
        if p["src_in"] - 1e-3 <= t <= p["src_out"] + 1e-3: return p["out_in"] + t - p["src_in"]
        d = min(abs(t - p["src_in"]), abs(t - p["src_out"]))
        if best is None or d < best[0]: best = (d, p["out_in"] if t < p["src_in"] else p["out_in"] + p["src_out"] - p["src_in"])
    return best[1]

# punch-in plan, anchored to SOURCE times: (src time, zoom, horizontal focus 0=left .. 1=right)
LV_SRC = [
    (12.53, 1.14, 0.45),   # doctor: hook question
    (17.17, 1.16, 0.80),   # patient: "meri sugar taqreeban dhai saal"
    (20.30, 1.04, 0.65),   # "to kisi"
    (22.23, 1.00, 0.50),   # (glucometer B-roll on top)
    (25.78, 1.12, 0.45),   # "To Doctor sahab se" (camera on doctor)
    (27.86, 1.00, 0.50),   # "aaj se do din pehle consult kiya"
    (30.03, 1.10, 0.50),   # "Doctor sahab ne mujhe pehle din"
    (32.20, 1.00, 0.50),   # "us se mujhe aaram aaya" (card)
    (34.77, 1.12, 0.72),   # "second day, last night"
    (36.90, 1.00, 0.50),   # "phir Doctor sahab ne medicine change"
    (45.50, 1.14, 0.72),   # "I'm thankful"
    (48.72, 1.00, 0.50),   # "aap ne bari achi medicine"
    (75.53, 1.14, 0.32),   # doctor: "Ye Ali Town Station"
    (77.12, 1.00, 0.45),   # "idhar societies"
    (79.20, 1.10, 0.35),   # "to aap kya recommend karte hain"
    (87.67, 1.16, 0.74),   # patient: "August mein meri beti"
    (94.10, 1.00, 0.55),   # "appendix diagnose hua tha"
    (97.53, 1.14, 0.72),   # "kuch aas paas ke hospitals"
    (101.26, 1.00, 0.55),  # "Emergency ki situation"
    (108.03, 1.10, 0.70),  # "To maine phir idhar beti ko"
    (111.17, 1.00, 0.50),  # "Aap ke Dr. Umar"
    (114.20, 1.10, 0.76),  # "aur sara assess kar ke"
    (117.83, 1.00, 0.50),  # "Us se pehle"
    (122.46, 1.12, 0.76),  # "to then I became satisfied"
    (124.77, 1.00, 0.50),  # "Baqi tamam sahuliyat"
    (127.24, 1.10, 0.78),  # "Phir abhi paanch din pehle"
    (129.84, 1.00, 0.55),  # "un ki bari tabiyat"
    (132.20, 1.12, 0.78),  # "he is 83 years old"
    (139.30, 1.00, 0.50),  # "To bara acha aap ke staff"
    (142.20, 1.12, 0.78),  # "aap ke doctors bare achay"
    (145.33, 1.00, 0.50),  # "To the core of my heart" (card)
    (150.30, 1.08, 0.70),  # "your very well trained staff"
    (155.93, 1.14, 0.78),  # "JazakAllah, thank you so much"
]
LV = sorted((round(o(t), 3), z, f) for t, z, f in LV_SRC)
T = "(in/30)"; R = 0.13
def steps(idx):
    e = f"{LV[0][idx]}"
    for cur, prev in zip(LV[1:], LV[:-1]):
        d = cur[idx] - prev[idx]
        if abs(d) > 1e-6: e += f"+({d:.3f})*clip(({T}-{cur[0]})/{R},0,1)"
    return e
Z, FX = steps(1), steps(2)
mb = "+".join(f"between(t,{t-0.03:.2f},{t+0.17:.2f})" for t, _, _ in LV[1:])
G = ("curves=master='0/0.065 0.22/0.215 0.5/0.515 0.8/0.81 1/0.965',colortemperature=temperature=6000:mix=0.35,"
     "huesaturation=colors=c+b:saturation=-0.18,huesaturation=colors=r+y:saturation=0.06:intensity=0.01,eq=saturation=1.05")

inputs = ["-i", f"{W}/aroll.mp4"]
fc = [f"[0:v]fps=30,scale=1296:2304:flags=lanczos,setsar=1,zoompan=z='{Z}':x='(iw-iw/zoom)*({FX})':y='(ih-ih/zoom)*0.30':d=1:s=1080x1920:fps=30,"
      f"tmix=frames=3:weights='1 2 1':enable='{mb}'[b0]"]
cur = "b0"; k = 1
for b in plan["broll"]:
    a, e = b["a"], b["b"]; d = e - a; nfr = int(d * 30) + 2
    inputs += ["-loop", "1", "-t", f"{d+0.1:.2f}", "-i", f"{A}/{b['img']}"]
    fc.append(f"[{k}:v]fps=30,scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,"
              f"zoompan=z='1.0+{b['push']}*in/{nfr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,"
              f"trim=0:{d:.3f},setpts=PTS-STARTPTS,format=yuva420p,fade=t=in:d=0.12:alpha=1,fade=t=out:st={d-0.12:.3f}:d=0.12:alpha=1,"
              f"setpts=PTS+{a}/TB[o{k}];[{cur}][o{k}]overlay=eof_action=pass[b{k}]")
    cur = f"b{k}"; k += 1
for c in plan["cards"]:
    inputs += ["-i", f"{A}/{c['file']}"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{c['a']}/TB[o{k}];[{cur}][o{k}]overlay=eof_action=pass:format=auto[b{k}]")
    cur = f"b{k}"; k += 1
fc.append(f"[{cur}]{G},trim=0:{END:.3f},setpts=PTS-STARTPTS[main]")
ED = TOTAL - END
inputs += ["-loop", "1", "-t", f"{ED+0.1:.2f}", "-i", f"{A}/endbg.png"]
fc.append(f"[{k}:v]fps=30,scale=1296:2304,zoompan=z='1.0+0.06*in/{int(ED*30)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,"
          f"trim=0:{ED:.3f},setpts=PTS-STARTPTS[end]"); k += 1
fc.append("[main][end]concat=n=2:v=1:a=0,format=gbrp[cat]")
inputs += ["-i", f"{A}/leak.mp4"]
fc.append(f"[{k}:v]scale=1080:1920:flags=bicubic,format=gbrp[lk];[cat][lk]blend=all_mode=screen:all_opacity=0.75:shortest=1,"
          f"noise=alls=3:allf=t,format=yuv420p,ass={W}/captions.ass[sub]"); k += 1
h = plan["header"]; hd = h["b"] - h["a"]
inputs += ["-loop", "1", "-t", f"{TOTAL:.2f}", "-i", f"{A}/logo_head.png"]
fc.append(f"[{k}:v]format=rgba,trim=0:{hd:.3f},setpts=PTS-STARTPTS,fade=t=in:d=0.3:alpha=1,fade=t=out:st={hd-0.25:.3f}:d=0.25:alpha=1,"
          f"setpts=PTS+{h['a']}/TB[hl];[sub][hl]overlay=x={h['x']}:y={h['y']}:eof_action=pass:format=auto[s1]"); k += 1
inputs += ["-i", f"{A}/logo_end.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{END}/TB[el];[s1][el]overlay=eof_action=pass:format=auto,format=yuv420p[v]"); k += 1
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{TOTAL:.3f}", "-r", "30",
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", OUT]
open(f"{W}/cmd.txt", "w").write(" ".join(cmd))
subprocess.run(cmd, check=True)
print("video ok", OUT)
