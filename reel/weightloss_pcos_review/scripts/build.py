"""Video build for the 1-minute weight-loss / PCOS patient review (same look as the patient-review reel v3).
A-roll from the 4K source, graded (denoise, levels, soft S-curve, vibrance), reframed to 1080x1920 and sharpened (CAS); a shot plan per speaker (doctor close-up
when he asks, two-shot / patient side when she answers) with eased punch-ins and a 3-frame blend on every trim;
hook: desaturated + vignette with a slow push for the doubt line, a flash and punch-in for the result.
Then B-roll cards, clinic photo card, end card, light leaks, grain, chips, checklist, ASS graphics, 3D icons,
logo, doctor ticker.   Usage: python3 -I build.py WORKDIR OUT"""
import json, subprocess, sys
W, OUT = sys.argv[1], sys.argv[2]
A = f"{W}/assets"
edl = json.load(open(f"{W}/edl.json")); tl = json.load(open(f"{W}/timeline.json"))
HOOK, END, TOTAL = tl["HOOK"], tl["END"], tl["TOTAL"]
TICKER_Y = 222
GRADE = open(f"{W}/../grade.txt").read().strip()
SHARP = "cas=strength=0.55"                       # sharpened after the 4K -> 1080 reframe, where it counts
GRADE = ",".join(x for x in GRADE.split(",") if not x.startswith("cas="))
def dur(p): return round((p["src_out"] - p["src_in"]) * 30) / 30
SEC = {}
for p in edl:
    a, b = SEC.get(p["lab"], (99, 0)); SEC[p["lab"]] = (min(a, p["out_in"]), max(b, p["out_in"] + dur(p)))
H2 = SEC["H2"][0]

# shots: (zoom, horizontal focus, vertical focus); 0 = left/top edge of the frame, 1 = right/bottom
WIDE = (1.18, 0.06, 0.00); WIDE2 = (1.24, 0.06, 0.03); PAT = (1.40, 0.03, 0.10)
DOC = (1.62, 0.53, 0.185); DOC2 = (1.38, 0.54, 0.09)
HUS = (1.45, 0.95, 0.10)     # the husband (back to camera, right) with the doctor listening: his answer at the end
H1 = SEC["H1"][0]; Q1, A3, A5 = SEC["Q1"][0], SEC["A3"][0], SEC["A5"][0]
PLAN = [  # (output time, shot, ease seconds); times as offsets inside their sections, so a re-cut keeps the framing
    (0.00, DOC2, 0), (0.15, (1.50, 0.535, 0.13), 4.8),                              # the reel opens on the doctor asking the husband (slow push)
    (SEC["H7"][0], HUS, 0.13), (SEC["H7"][0] + 0.15, (1.53, 0.95, 0.10), 6.6),       # the husband answers (slow push)
    (H1, (1.10, 0.10, 0.00), 0), (H1 + 0.05, (1.28, 0.08, 0.02), 3.10),             # hook 1 (grey): slow push on the doubt
    (H2, (1.46, 0.03, 0.10), 0.08), (H2 + 0.12, (1.56, 0.03, 0.12), 2.6),           # hook 2: punch-in on the flash, slow push
    (Q1, DOC, 0.08), (Q1 + 2.797, DOC2, 0.13),
    (SEC["A1"][0], WIDE, 0.13), (SEC["A1b"][0], PAT, 0.13),
    (SEC["Q2"][0], DOC, 0.13), (SEC["A2"][0], WIDE, 0.13), (SEC["A2b"][0], PAT, 0.13),
    (A3, (1.42, 0.03, 0.0), 0.13),                                                  # face kept under the checklist
    (SEC["Q4"][0], DOC, 0.13), (SEC["A4"][0], PAT, 0.13), (SEC["Q5"][0], DOC, 0.13),
    (A5, PAT, 0.13), (A5 + 2.533, WIDE, 0.13), (A5 + 4.633, PAT, 0.13), (A5 + 6.603, WIDE2, 0.13), (A5 + 9.333, PAT, 0.13),
    (SEC["Q6"][0], DOC, 0.13), (SEC["A6"][0], WIDE, 0.13)]
assert all(x[0] < y[0] for x, y in zip(PLAN, PLAN[1:])), "shot plan out of order"
T = "(in/30)"
def expr(idx):
    e = f"{PLAN[0][1][idx]}"
    for cur, prev in zip(PLAN[1:], PLAN[:-1]):
        d = cur[1][idx] - prev[1][idx]
        if abs(d) > 1e-6: e += f"+({d:.4f})*clip(({T}-{cur[0]:.3f})/{max(cur[2], 0.034):.3f},0,1)"
    return e
Z, FX, FY = expr(0), expr(1), expr(2)
zoom_t = [t for t, _, r in PLAN[1:] if 0 < r < 0.5 and abs(t - H2) > 0.2]
cuts = [p["out_in"] for p in edl[1:]]
micro = [c for c in cuts if min(abs(c - z) for z in zoom_t) > 0.10 and abs(c - H2) > 0.05 and abs(c - HOOK) > 0.05 and abs(c - H1) > 0.05]
mb = "+".join(f"between(t,{c-0.04:.3f},{c+0.04:.3f})" for c in micro)    # blend only trims with no shot change: no ghosting on punch-ins
print(f"{len(PLAN)} shot changes, {len(cuts)} cuts, {len(micro)} blended trims")

inputs = ["-i", f"{W}/aroll.mp4"]
fc = [f"[0:v]fps=30,setsar=1,{GRADE},zoompan=z='{Z}':x='(iw-iw/zoom)*({FX})':y='(ih-ih/zoom)*({FY})':d=1:s=1080x1920:fps=30,{SHARP},"
      f"tmix=frames=3:weights='1 2 1':enable='{mb}',"
      f"eq=saturation=0.30:contrast=1.06:brightness=-0.025:enable='between(t,{H1:.3f},{H2-0.001:.3f})',vignette=angle=PI/4.2:enable='between(t,{H1:.3f},{H2-0.001:.3f})'[b0]"]
cur = "b0"; k = 1
for b in tl["broll"]:
    a, e = b["a"], b["b"]; d = e - a
    inputs += ["-i", f"{A}/{b['out']}"]
    fc.append(f"[{k}:v]fps=30,trim=0:{d:.3f},setpts=PTS-STARTPTS,format=yuva420p,fade=t=in:d=0.12:alpha=1,fade=t=out:st={d-0.12:.3f}:d=0.12:alpha=1,"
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
          f"noise=alls=2:allf=t,format=yuv420p[g0]"); k += 1
cur = "g0"
for i, ch in enumerate(tl["chips"]):
    inputs += ["-i", f"{A}/chip{i:02d}.mov"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{ch['a']}/TB[c{k}];[{cur}][c{k}]overlay=x=0:y={ch['y']-110}:eof_action=pass:format=auto[g{k}]")
    cur = f"g{k}"; k += 1
cl = tl["checklist"]
inputs += ["-i", f"{A}/checklist.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{cl['a']}/TB[c{k}];[{cur}][c{k}]overlay=x=0:y={cl['y']-20}:eof_action=pass:format=auto[g{k}]")
cur = f"g{k}"; k += 1
if "points" in tl:                           # the husband's points card (H7), same style as the checklist
    po = tl["points"]; inputs += ["-i", f"{A}/points.mov"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{po['a']}/TB[c{k}];[{cur}][c{k}]overlay=x=0:y={po['y']-20}:eof_action=pass:format=auto[g{k}]")
    cur = f"g{k}"; k += 1
fc.append(f"[{cur}]ass={W}/captions.ass[s0]"); cur = "s0"
ur = tl["urdu"]                              # Urdu (Nastaliq) translation bar under the captions (urdu.py)
inputs += ["-i", f"{A}/urdu.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS[u{k}];[{cur}][u{k}]overlay=x=0:y={ur['y'] - ur['h'] // 2}:eof_action=pass:format=auto[su]"); cur = "su"; k += 1
for i, it in enumerate(tl["icons"]):
    inputs += ["-i", f"{A}/ico{i:02d}.mov"]; B = it["box"] // 2 * 1
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{it['a']}/TB[i{k}];[{cur}][i{k}]overlay=x={it['x'] - it['box'] // 2}:y={it['y'] - it['box'] // 2}:eof_action=pass:format=auto[s{k}]")
    cur = f"s{k}"; k += 1
br = tl["brand"]; bd = br["b"] - br["a"]
inputs += ["-loop", "1", "-t", f"{TOTAL:.2f}", "-i", f"{A}/logo_head.png"]
fc.append(f"[{k}:v]format=rgba,scale={br['w']}:-1:flags=lanczos,trim=0:{bd:.3f},setpts=PTS-STARTPTS,fade=t=in:d=0.3:alpha=1,fade=t=out:st={bd-0.25:.3f}:d=0.25:alpha=1,"
          f"setpts=PTS+{br['a']}/TB[hl];[{cur}][hl]overlay=x={br['x']}:y={br['y']}:eof_action=pass:format=auto[t1]"); k += 1
inputs += ["-i", f"{A}/logo_end.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{END}/TB[el];[t1][el]overlay=eof_action=repeat:format=auto[t2]"); k += 1
inputs += ["-i", f"{A}/ticker.mov"]
fc.append(f"[{k}:v]setpts=PTS-STARTPTS[tk];[t2][tk]overlay=x=0:y={TICKER_Y}:eof_action=pass:format=auto,format=yuv420p[v]"); k += 1
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{TOTAL:.4f}", "-r", "30",
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", OUT]
open(f"{W}/cmd.txt", "w").write(" ".join(cmd))
subprocess.run(cmd, check=True)
print("video ok", OUT)
