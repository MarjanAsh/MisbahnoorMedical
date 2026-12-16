"""Audio mix: voice (denoised beforehand by clean_voice.py) with clarity EQ, de-esser and compression, ducked ambient music bed, soft SFX, -14 LUFS / -1.5 dBTP."""
import json, subprocess, sys
W, A = sys.argv[1], sys.argv[2]
plan = json.load(open(f"{W}/plan.json")); END, TOTAL = plan["END"], plan["TOTAL"]
edl = json.load(open(f"{W}/edl.json"))
hus = [p for p in edl if p["lab"] in ("Q7", "H7")]          # the husband section is recorded ~2.5 LU hotter: level it
HA_ = min([p["out_in"] for p in hus] or [TOTAL]); HB_ = max([p["out_in"] + round((p["src_out"] - p["src_in"]) * 30) / 30 for p in hus] or [TOTAL])
H1A = plan.get("H1A", 0.0)
H7A = min([p["out_in"] for p in edl if p["lab"] == "H7"] or [HB_])  # his answer sits ~1 LU above the doctor's question: 1 dB more
fc = [f"[0:a]aresample=48000,highpass=f=85,equalizer=f=180:t=q:w=1.2:g=-1.5,equalizer=f=380:t=q:w=1.4:g=-2.5,equalizer=f=2900:t=q:w=1.3:g=3,"
      f"equalizer=f=5200:t=q:w=1.5:g=1.5,treble=g=1.5:f=9000,deesser=i=0.35:m=0.5:f=0.5,lowpass=f=15000,"
      f"acompressor=threshold=-24dB:ratio=3.5:attack=5:release=110:makeup=5,"
      f"volume=volume='if(between(t,{HA_:.3f},{H7A:.3f}),0.74,if(between(t,{H7A:.3f},{HB_:.3f}),0.66,1))':eval=frame,apad=whole_dur={TOTAL:.3f},asplit=2[voice][vsc]",
      f"[1:a]atrim=0:{TOTAL:.3f},afade=t=in:d=0.3,afade=t=out:st={TOTAL-2.2:.3f}:d=2.2,volume=volume='0.17*if(between(t,{H1A:.3f},{plan["HOOK"]:.3f}),1.35,if(gte(t,{END:.3f}),1.7,1))':eval=frame[mus]",
      "[mus][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=400[musd]"]
sfx = [("whoosh", 2, 0.22), ("pop", 3, 0.20), ("tick", 4, 0.16), ("ding", 5, 0.15), ("impact", 6, 0.45)]
lab = []
for name, idx, vol in sfx:
    ts = sorted(plan[name])
    if not ts: continue
    fc.append(f"[{idx}:a]asplit={len(ts)}" + "".join(f"[{name}{i}]" for i in range(len(ts))))
    for i, t in enumerate(ts):
        ms = max(0, int(t * 1000)); fc.append(f"[{name}{i}]adelay={ms}|{ms},volume={vol}[s{name}{i}]"); lab.append(f"[s{name}{i}]")
fc.append("[voice][musd]" + "".join(lab) + f"amix=inputs={2+len(lab)}:normalize=0:duration=first[mix]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/aroll_voice.wav", "-i", f"{A}/music.wav", "-i", f"{A}/whoosh.wav", "-i", f"{A}/pop.wav",
                "-i", f"{A}/tick.wav", "-i", f"{A}/ding.wav", "-i", f"{A}/impact.wav", "-filter_complex", ";".join(fc), "-map", "[mix]", "-t", f"{TOTAL:.3f}",
                "-c:a", "pcm_s24le", f"{W}/mix.wav"], check=True)
r = subprocess.run(["ffmpeg", "-i", f"{W}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
mi = f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/mix.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=9:{mi}:linear=true,aresample=48000",
                "-c:a", "aac", "-b:a", "256k", f"{W}/mix.m4a"], check=True)
print("mix ok", j["input_i"], j["input_tp"])
