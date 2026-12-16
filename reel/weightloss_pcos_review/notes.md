# Weight loss + PCOS patient review reel (with the husband's message)

**File:** `reel/misbahnoor_weightloss_pcos_review_reel.mp4`
- 1080×1920, 30 fps, 69.2 s, H.264 at 10 Mbps (kept under GitHub's 100 MB file limit).
- AAC 48 kHz, −14 LUFS, −1.5 dBTP.

**Source:** iPhone portrait clip, 107.9 s, HEVC 10-bit HLG HDR.
- Tone-mapped to SDR with zscale and mobius.
- Kept at the full 2160×3840, graded (see `scripts/grade.txt`), reframed to 1080×1920 from 4K, so every punch-in is a downscale, never an upscale.
- CAS sharpening runs after the reframe.

Same look as the patient-review reel v3:
- word-by-word captions with blue keywords;
- white chips;
- stat tiles;
- brand tag;
- the scrolling doctor ticker for the whole reel;
- light leaks and grain;
- the navy end card.

## Structure (output seconds)

| time | section | content |
|---|---|---|
| 0.0–5.3 | doctor to the husband | The reel opens on the husband's part (client request). "Aap ko baqi jo families hain jin ka weight zyada hai, un ke miyan ko kya recommend karenge?" Title pill "HUSBAND KA PAIGHAM" with a 3D speech balloon, sub-label "Doosre shohar hazraat ke liye". Warm pad and soft piano under it. |
| 5.3–12.4 | the husband, whole answer | His complete answer, from his first word to just before the doctor's "thank you". Captions for "Apni biwi ko khoobsurat dekhna chahte hain, ya apne ghar walon ko khoobsurat dekhna chahte hain". His opening words (about 2 s) and his last words (about 1 s) are kept in the audio but get no captions: they are too low to make out. Points card "HUSBAND NE KAHA": "Biwi ko khoobsurat dekhna hai?" (3D heart) and "Ghar walon ko bhi?" (3D house), each ticked on "khoobsurat". Two-shot of him (back to camera) and the doctor listening. |
| 12.4–15.7 | hook 1 | Soft flash into the grey clip, her doubt: "Main yehi soch karti, pata nahi mera weight loss hoga ya nahi". Desaturated with a vignette and a slow push; heartbeat and monitor beeps; boxed text "WEIGHT LOSS / HOGA YA NAHI?" |
| 15.7–18.6 | hook 2 | White flash and impact, punch-in. Her result: "First month mein mera 5–6 kgs weight lose hua hai". Count-up stat landing on "5–6 KG". |
| 18.6–63.7 | conversation | Doctor's question, her doubt, the injection's response, the first month, diet + injection, the sleep/hormones checklist, PCOS, family's reaction, her recommendation. |
| 63.7–69.2 | outro | MNMC logo, services row with 3D icons, address, both phone numbers. Opens with a blue pill "TO ZAROOR VISIT KAREIN!" (3D hospital icon), then "Aaj hi consult karein". |

**Her cycle is said once.** In the source she says it twice: in the sleep/hormones answer ("mera cycle irregular tha, woh regular ho gaya") and in the PCOS answer ("jis ki wajah se mera cycle irregular tha"). The sleep/hormones answer now ends at "hormones balance hona start ho gaye". Her "woh regular ho gaya" follows the PCOS answer: "...jis ki wajah se mera cycle irregular tha, woh regular ho gaya". The chip "Ab cycle regular ho gaya" appears on it. The checklist has two rows: sleep and hormones.

## Edit

- Order: the husband's part first, then the grey hook (her doubt), the flash into her result, then the conversation.
- The hook pieces are taken from inside the same conversation and repeat later in context.
- Pauses and breaths are trimmed: quiet runs ≥ 0.16 s, with 0.05 s left on each side.
- Each trim has a 24 ms crossfade on the audio and a 3-frame blend on the picture.
- Shot plan:
  - doctor close-up when he asks;
  - two-shot or patient side when she answers;
  - tighter framing in the checklist section, so his face stays clear of the card.

**Left out:**
- A diet-plan exchange (29–31.7 s), because the speech overlaps.
- From the husband's part: an earlier short exchange (88–92 s). His replies there are a word or two and cannot be made out.
- His whole answer (97.9–105.5 s) is used. Only the sentence that several transcription passes agree on is captioned. His opening and closing words were re-transcribed several ways, including with the level raised 8 dB, and every pass gave different words.
- A clipped "MashaAllah" fragment.

## Graphics

- **Urdu translation** (`urdu.py`): one line at a time in Nastaliq, on a navy bar under the Roman-Urdu captions, for the whole conversation (32 lines).
  - Font: Noto Nastaliq Urdu (OFL, `scripts/NOTO_NASTALIQ_OFL.txt`), shaped with raqm/HarfBuzz.
  - Each line starts on its first spoken word.
- **Layout:** chips sit above the captions (y 1252) so the Urdu bar (y 1525) has the bottom slot.

- **Icons:** Microsoft Fluent Emoji 3D renders (MIT licence, `scripts/FLUENT_LICENSE.txt`). They replace every emoji glyph: chips, stat tiles, checklist, end card and the ticker's phone icon.
- **B-roll:**
  - stock clips from the MNMC weight-loss reel (scale, diet plate, measuring tape), shown as rounded cards over a blurred copy of themselves;
  - the real MNMC exterior photo on "visit karein": the storefront photo supplied by the clinic (415×739), upscaled 4× with Real-ESRGAN x4plus (BSD-3 weights, Qualcomm AI Hub ONNX release, run tiled on CPU by `scripts/upscale.py`), blended 80/20 with a plain Lanczos upscale so it does not look painted, cropped from the rooftop sign to the front step and lightly sharpened (`clinic_photo_upscaled.jpg`, 1660×2048).

## Sound

**Voice:**
- `clean_voice.py` runs on the whole source before cutting: 75 Hz high-pass, then stationary spectral gating (noisereduce, prop 0.9) with a noise profile taken from the room-tone gaps.
- Result: room tone −47 → −58 dB, so SNR goes from 20 to 27 dB.
- Then, in `mix.py`: clarity EQ (cut at 180/380 Hz, lift at 2.9/5.2 kHz), de-esser, 3.5:1 compression.
- The husband section (doctor's question and his answer) was recorded about 2.5 LU hotter than the rest, so `mix.py` lowers the voice by 2.6 dB for the question and 3.6 dB for his answer; short-term loudness then stays within about 1 LU of the rest of the reel.

**Music** (`music.py`): synthesised in numpy, no samples, royalty-free.
- Intro (under the husband): warm pad and sparse felt piano on Fmaj7 – C – Am7 – G, with a clean stop before the flash into the grey hook.
- Hook: drone, ECG beeps, heartbeat, riser.
- Main: felt-piano arpeggios over C – G/B – Am7 – Fmaj7 at 92 bpm, with pad, bass, shaker and a soft kick.
- Outro: F add9 → C add9.
- Ducked under the voice, lifted in the hook and the outro.

**SFX** (`sfx.py`), also synthesised:
- whoosh: transitions and cards;
- pop: chips;
- tick: labels and checklist rows;
- ding: stat lands and ticks;
- impact: the hook flash.

## Rebuild

From a work dir holding `edl.json`:
1. `edl.py`
2. `words.py`
3. `make_ass.py`
4. `assets.py`
5. `urdu.py`
6. `ticker.py`
7. `sfx.py`
8. `music.py`
9. `aroll.py` (from the 4K working copy)
10. `clean_voice.py`
11. `voice2.py`
12. `mix.py`
13. `build.py`
14. `deliver.sh`
