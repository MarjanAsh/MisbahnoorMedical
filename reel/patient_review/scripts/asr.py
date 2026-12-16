import sys, json, time
from faster_whisper import WhisperModel
import wave, numpy as np
wav, model_name, lang, out = sys.argv[1:5]
t=time.time()
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
wf=wave.open(wav); a=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768
segs, info = m.transcribe(a, language=lang, word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
res=[]
for s in segs:
    res.append(dict(s=s.start,e=s.end,text=s.text,words=[dict(s=w.start,e=w.end,w=w.word,p=w.probability) for w in (s.words or [])]))
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text}", flush=True)
json.dump(res, open(out,"w"), ensure_ascii=False, indent=0)
print("done", time.time()-t)
