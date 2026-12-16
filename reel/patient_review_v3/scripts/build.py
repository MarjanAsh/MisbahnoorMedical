"""Video build for the MNMC patient-review reel v2 (weight-loss-reel look).
A-roll graded (levels, gentle S-curve, vibrance, denoise + CAS sharpening), eased punch-ins on the conversation
beats, a 3-frame blend on every breath / stretch trim so the jump is not seen, full-screen B-roll stills,
photo cards, emoji chips, end card, warm light leaks, grain, ASS graphics, official logo, doctor ticker (v3).
Usage: python3 -I build.py WORKDIR OUT"""
import json, subprocess, sys
W, OUT = sys.argv[1], sys.argv[2]
A = f"{W}/assets"
edl = json.load(open(f"{W}/edl.json")); tl = json.load(open(f"{W}/timeline.json"))
END, TOTAL = tl["END"], tl["TOTAL"]
TICKER_Y = 222
GRADE = ("hqdn3d=1.2:1.0:3:3,colorlevels=rimin=0.075:gimin=0.075:bimin=0.075:rimax=0.885:gimax=0.895:bimax=0.885,"
         "curves=master='0/0 0.25/0.235 0.5/0.52 0.75/0.785 1/0.99',vibrance=intensity=0.12,huesaturation=colors=c+b:saturation=-0.10,"
         "cas=strength=0.6")

def o(t):
    best = None
    for p in edl:
        d = round((p["src_out"] - p["src_in"]) * 30) / 30
        if p["src_in"] - 1e-3 <= t <= p["src_in"] + d + 1e-3: return p["out_in"] + t - p["src_in"]
        dd = min(abs(t - p["src_in"]), abs(t - p["src_out"]))
        if best is None or dd < best[0]: best = (dd, p["out_in"] if t < p["src_in"] else p["out_in"] + d)
    return best[1]

# punch-in plan on conversation beats, anchored to SOURCE times: (src, zoom, horizontal focus 0=left..1=right)
LV_SRC = [
    (12.53, 1.14, 0.45), (17.17, 1.16, 0.80), (20.30, 1.04, 0.65), (22.23, 1.00, 0.50), (25.78, 1.12, 0.45),
    (27.86, 1.00, 0.50), (30.03, 1.10, 0.50), (32.20, 1.00, 0.50), (34.77, 1.12, 0.72), (36.90, 1.00, 0.50),
    (45.50, 1.14, 0.72), (48.72, 1.00, 0.50), (75.53, 1.14, 0.32), (77.12, 1.00, 0.45), (79.20, 1.10, 0.35),
    (87.67, 1.16, 0.74), (94.10, 1.00, 0.55), (97.53, 1.14, 0.72), (101.26, 1.00, 0.55), (108.03, 1.10, 0.70),
    (111.17, 1.00, 0.50), (114.20, 1.10, 0.76), (117.83, 1.00, 0.50), (122.46, 1.12, 0.76), (124.77, 1.00, 0.50),
    (127.24, 1.10, 0.78), (129.84, 1.00, 0.55), (132.20, 1.12, 0.78), (139.30, 1.00, 0.50), (142.20, 1.12, 0.78),
    (145.33, 1.00, 0.50), (150.30, 1.08, 0.70), (155.93, 1.14, 0.78),
]
LV = sorted({round(o(t), 3): (z, f) for t, z, f in LV_SRC}.items())
LV = [(t, z, f) for t, (z, f) in LV]
T = "(in/30)"; R = 0.13
def steps(idx):
    e = f"{LV[0][idx]}"
    for cur, prev in zip(LV[1:], LV[:-1]):
        d = cur[idx] - prev[idx]
        if abs(d) > 1e-6: e += f"+({d:.3f})*clip(({T}-{cur[0]})/{R},0,1)"
    return e
Z, FX = steps(1), steps(2)
zoom_t = [t for t, _, _ in LV[1:]]
cuts = [p["out_in"] for p in edl[1:]]
micro = [c for c in cuts if min(abs(c - z) for z in zoom_t) > 0.10]          # trims with no zoom change to hide them
mb = "+".join([f"between(t,{t-0.03:.3f},{t+0.17:.3f})" for t in zoom_t] + [f"between(t,{c-0.04:.3f},{c+0.04:.3f})" for c in micro])
print(f"{len(LV)} zoom beats, {len(cuts)} cuts, {len(micro)} blended trims")

inputs = ["-i", f"{W}/aroll.mp4"]
fc = [f"[0:v]fps=30,setsar=1,{GRADE},scale=1296:2304:flags=lanczos,zoompan=z='{Z}':x='(iw-iw/zoom)*({FX})':y='(ih-ih/zoom)*0.30':d=1:s=1080x1920:fps=30,"
      f"tmix=frames=3:weights='1 2 1':enable='{mb}'[b0]"]
cur = "b0"; k = 1
for b in tl["broll"]:
    a, e = b["a"], b["b"]; d = e - a; nfr = int(d * 30) + 2
    inputs += ["-loop", "1", "-t", f"{d+0.1:.2f}", "-i", f"{A}/{b['img']}"]
    fc.append(f"[{k}:v]fps=30,scale=1296:2304:force_original_aspect_ratio=increase:flags=lanczos,crop=1296:2304,"
              f"zoompan=z='1.0+{b['push']}*in/{nfr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,cas=strength=0.3,"
              f"trim=0:{d:.3f},setpts=PTS-STARTPTS,format=yuva420p,fade=t=in:d=0.12:alpha=1,fade=t=out:st={d-0.12:.3f}:d=0.12:alpha=1,"
              f"setpts=PTS+{a}/TB[o{k}];[{cur}][o{k}]overlay=eof_action=pass[b{k}]")
    cur = f"b{k}"; k += 1
for c in tl["cards"]:
    inputs += ["-i", f"{A}/{c['file']}"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{c['a']}/TB[o{k}];[{cur}][o{k}]overlay=eof_action=pass:format=auto[b{k}]")
    cur = f"b{k}"; k += 1
fc.append(f"[{cur}]trim=0:{END:.4f},setpts=PTS-STARTPTS[main]")
ED = TOTAL - END
inputs += ["-loop", "1", "-t", f"{ED+0.1:.2f}", "-i", f"{A}/endbg.png"]
fc.append(f"[{k}:v]fps=30,scale=1296:2304,zoompan=z='1.0+0.06*in/{int(ED*30)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,"
          f"trim=0:{ED:.3f},setpts=PTS-STARTPTS[end]"); k += 1
fc.append("[main][end]concat=n=2:v=1:a=0,format=gbrp[cat]")
inputs += ["-i", f"{A}/leak.mp4"]
fc.append(f"[{k}:v]scale=1080:1920:flags=bicubic,format=gbrp[lk];[cat][lk]blend=all_mode=screen:all_opacity=0.7:shortest=1,"
          f"noise=alls=3:allf=t,format=yuv420p[g0]"); k += 1
cur = "g0"
for i, ch in enumerate(tl["chips"]):           # chips under the captions (ASS draws last)
    inputs += ["-i", f"{A}/chip{i:02d}.mov"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{ch['a']}/TB[c{k}];[{cur}][c{k}]overlay=x=0:y={ch['y']-110}:eof_action=pass:format=auto[g{k}]")
    cur = f"g{k}"; k += 1
fc.append(f"[{cur}]ass={W}/captions.ass[sub]")
br = tl["brand"]; bd = br["b"] - br["a"]
inputs += ["-loop", "1", "-t", f"{TOTAL:.2f}", "-i", f"{A}/logo_head.png"]
fc.append(f"[{k}:v]format=rgba,scale={br['w']}:-1:flags=lanczos,trim=0:{bd:.3f},setpts=PTS-STARTPTS,fade=t=in:d=0.3:alpha=1,fade=t=out:st={bd-0.25:.3f}:d=0.25:alpha=1,"
          f"setpts=PTS+{br['a']}/TB[hl];[sub][hl]overlay=x={br['x']}:y={br['y']}:eof_action=pass:format=auto[s1]"); k += 1
inputs += ["-i", f"{A}/logo_end.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{END}/TB[el];[s1][el]overlay=eof_action=pass:format=auto[s2]"); k += 1
inputs += ["-i", f"{A}/ticker.mov"]          # doctor ticker on top of everything, whole reel (ticker.py)
fc.append(f"[{k}:v]setpts=PTS-STARTPTS[tk];[s2][tk]overlay=x=0:y={TICKER_Y}:eof_action=pass:format=auto,format=yuv420p[v]"); k += 1
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{TOTAL:.4f}", "-r", "30",
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", OUT]
open(f"{W}/cmd.txt", "w").write(" ".join(cmd))
subprocess.run(cmd, check=True)
print("video ok", OUT)
