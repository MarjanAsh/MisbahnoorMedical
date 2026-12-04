"""Audio mix (v4 chain): cleaned + compressed voice, ducked ambient music bed, soft SFX, -14 LUFS / -1.5 dBTP."""
import json, subprocess, sys
W, A = sys.argv[1], sys.argv[2]
plan = json.load(open(f"{W}/plan.json")); END, TOTAL = plan["END"], plan["TOTAL"]
fc = [f"[0:a]aresample=48000,highpass=f=80,afftdn=nr=8:nf=-48:tn=1,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,"
      f"lowpass=f=14500,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4,apad=whole_dur={TOTAL:.3f},asplit=2[voice][vsc]",
      f"[1:a]atrim=0:{TOTAL:.3f},afade=t=in:d=1.5,afade=t=out:st={TOTAL-2.2:.3f}:d=2.2,volume=0.16[mus]",
      "[mus][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=400[musd]"]
sfx = [("whoosh", 2, 0.14), ("pop", 3, 0.15), ("tick", 4, 0.20), ("ding", 5, 0.16)]
lab = []
for name, idx, vol in sfx:
    ts = sorted(plan[name])
    if not ts: continue
    fc.append(f"[{idx}:a]asplit={len(ts)}" + "".join(f"[{name}{i}]" for i in range(len(ts))))
    for i, t in enumerate(ts):
        ms = max(0, int(t * 1000)); fc.append(f"[{name}{i}]adelay={ms}|{ms},volume={vol}[s{name}{i}]"); lab.append(f"[s{name}{i}]")
fc.append("[voice][musd]" + "".join(lab) + f"amix=inputs={2+len(lab)}:normalize=0:duration=first[mix]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/aroll_voice.wav", "-i", f"{A}/music.wav", "-i", f"{A}/whoosh.wav", "-i", f"{A}/pop.wav",
                "-i", f"{A}/tick.wav", "-i", f"{A}/ding.wav", "-filter_complex", ";".join(fc), "-map", "[mix]", "-t", f"{TOTAL:.3f}",
                "-c:a", "pcm_s24le", f"{W}/mix.wav"], check=True)
r = subprocess.run(["ffmpeg", "-i", f"{W}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
mi = f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/mix.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=9:{mi}:linear=true,aresample=48000",
                "-c:a", "aac", "-b:a", "256k", f"{W}/mix.m4a"], check=True)
print("mix ok", j["input_i"], j["input_tp"])
