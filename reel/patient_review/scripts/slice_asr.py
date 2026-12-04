import sys, wave, numpy as np
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
for lang in sys.argv[2:]:
    segs, _ = m.transcribe(x, language=lang, beam_size=5, word_timestamps=True, vad_filter=False)
    for s in segs: print(lang, round(s.start, 2), round(s.end, 2), s.text)
