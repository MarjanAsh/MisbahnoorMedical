# Weight loss + PCOS patient review: 1-minute reel

**File:** `reel/misbahnoor_weightloss_pcos_review_reel.mp4`
- 1080×1920, 30 fps, 58.6 s, H.264 at 11.5 Mbps.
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
| 0.0–3.3 | hook 1 | Her doubt: "Main yehi soch karti, pata nahi mera weight loss hoga ya nahi". Desaturated with a vignette and a slow push; heartbeat and monitor beeps; boxed text "WEIGHT LOSS / HOGA YA NAHI?" |
| 3.3–6.1 | hook 2 | White flash and impact, punch-in. Her result: "First month mein mera 5–6 kgs weight lose hua hai". Count-up stat landing on "5–6 KG". |
| 6.1–53.1 | conversation | Doctor's question, her doubt, the injection's response, the first month, diet + injection, sleep/hormones/cycle checklist, PCOS, family's reaction, her recommendation. |
| 53.1–58.6 | outro | MNMC logo, services row with 3D icons, address, both phone numbers, "Aaj hi consult karein". |

## Edit

- The hook pieces are taken from inside the same conversation and repeat later in context.
- Pauses and breaths are trimmed: quiet runs ≥ 0.16 s, with 0.05 s left on each side.
- Each trim has a 24 ms crossfade on the audio and a 3-frame blend on the picture.
- Shot plan:
  - doctor close-up when he asks;
  - two-shot or patient side when she answers;
  - tighter framing in the checklist section, so his face stays clear of the card.

**Left out:**
- A diet-plan exchange (29–31.7 s), because the speech overlaps.
- The husband's part (87–107 s), because the words could not be confirmed.
- A clipped "MashaAllah" fragment.

## Graphics

- **Urdu translation** (`urdu.py`): one line at a time in Nastaliq, on a navy bar under the Roman-Urdu captions, for the whole conversation (29 lines).
  - Font: Noto Nastaliq Urdu (OFL, `scripts/NOTO_NASTALIQ_OFL.txt`), shaped with raqm/HarfBuzz.
  - Each line starts on its first spoken word.
- **Layout:** chips sit above the captions (y 1252) so the Urdu bar (y 1525) has the bottom slot.

- **Icons:** Microsoft Fluent Emoji 3D renders (MIT licence, `scripts/FLUENT_LICENSE.txt`). They replace every emoji glyph: chips, stat tiles, checklist, end card and the ticker's phone icon.
- **B-roll:**
  - stock clips from the MNMC weight-loss reel (scale, diet plate, measuring tape), shown as rounded cards over a blurred copy of themselves;
  - the real MNMC exterior photo on "visit karein".

## Sound

**Voice:**
- `clean_voice.py` runs on the whole source before cutting: 75 Hz high-pass, then stationary spectral gating (noisereduce, prop 0.9) with a noise profile taken from the room-tone gaps.
- Result: room tone −47 → −58 dB, so SNR goes from 20 to 27 dB.
- Then, in `mix.py`: clarity EQ (cut at 180/380 Hz, lift at 2.9/5.2 kHz), de-esser, 3.5:1 compression.

**Music** (`music.py`): synthesised in numpy, no samples, royalty-free.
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
