# MNMC patient review reel, v2 (smoother speech, new grade, weight-loss-reel look)

**Final:** `reel/misbahnoor_patient_review_reel_v2.mp4`. It is 1080×1920 at 30 fps and 85.3 s long: 80.8 s of conversation plus a 4.5 s end card. Audio is normalised to −14 LUFS.

**What it is:** a re-edit of v1 (`reel/misbahnoor_patient_review_reel.mp4`, notes in `notes.md`). It was rebuilt from the original raw Drive video, so no generation loss. It keeps v1's content cut and meaning, with three changes requested in review:

1. Breaths and halting speech removed, so the conversation plays in one go.
2. A better colour grade and sharper picture (the footage is from a mobile phone).
3. The look of the MNMC weight-loss reel (supplied as a style reference), with more B-roll.

## 1. Breaths and halting (87.0 s → 80.8 s of speech)

v1 only shortened pauses longer than 0.5 s. v2 also removes:

- **Pauses and breaths (20 runs, about 5 s in total).** They were found from 10 ms energy, voicing and spectral-centroid features (`scripts/feat.py`, `scripts/pauses.py`):
  - a pause is any unvoiced run quieter than −27 dB (breath) or −42 dB (silence) lasting ≥ 0.12 s;
  - each is cut down to 0.08 s of air, so the speech still breathes naturally.
- **Strongly held, stretched vowels (6 spots).** These were found as steady pitch and level for ≥ 0.45 s (`scripts/held.py`):
  - "to kiiiiisi doctor"
  - "phir aaaaj se"
  - "aaaaur second day"
  - "aur I'm thankful"
  - "aur saara assess"
  - "83 years olllld"

  The middle of each held vowel is cut at points where the pitch matches, keeping about 0.26 s of it.

Two candidate stretches were left untouched: "taqreeban main | aath" and "aaya hoon | main". In each, the steady pitch ran across a word boundary, and the trim changed the words.

**Joins:** every audio join is a 24 ms equal-gain crossfade (`scripts/voice2.py`), so there are no clicks or dips inside a vowel. Every video join that has no punch-in gets a 3-frame blend, so the small trims don't show as jumps.

**QA:** the edited audio was re-transcribed in context with faster-whisper large-v3, in Urdu and English passes. The English pass reads the whole conversation in order with nothing missing. Both risky spots were checked again after the fix.

## 2. Grade and sharpness

The raw phone footage is flat: blacks at about 27/255, whites at about 210/255, and slightly green walls. The A-roll grade (`scripts/build.py`, `GRADE`) applies, in order:

1. `hqdn3d` light denoise, so the sharpening does not lift noise.
2. `colorlevels` to set true black and white points (the wall goes to clean white). The green input white point is set a little higher, which neutralises the green tint.
3. A gentle S-curve, with shadows kept open for skin and beards.
4. Vibrance +12 % and cyan/blue saturation −10 %.
5. `cas` contrast-adaptive sharpening at 0.6.

B-roll stills get `cas` 0.3. A 3 % grain over everything ties the shots together.

## 3. Look (from the weight-loss reel)

- **Captions:** at most 4 words, popping in word by word. Words are white Inter Black with a navy outline; keywords are sky blue `#31C0F3` with a navy `#051933` outline.
- **Hook (0–2.8 s):** "EK FAMILY / 3 MAREEZ" in a selected-text-box frame with corner handles, and the line "Sugar • Beti ka appendix • 83 saal ke father". These three patients are the ones the speaker describes.
- **Emoji chips (14):** white pills with a colour emoji, navy text and a blue check. For example:
  - "🩸 Sugar: dhai saal pehle diagnose"
  - "💊 Doosra din: medicine change"
  - "📍 Ali Town Station, Raiwind Road"
  - "🩺 Dr. Umar ne urgently operate kiya"
  - "🏅 Very well trained staff"

  Every chip restates what is said at that moment.
- **Stat counters:** each has an icon tile, a label and a big blue value:
  - "8–10 MAHINE BAAD / SUKOON KI NEEND", over the sleep B-roll;
  - "FATHER KI UMAR / 83 SAAL", counting up onto the spoken "83".
- **Brand:** the official logo and "MISBAH NOOR / MEDICAL COMPLEX" top-left throughout.
- **End card:**
  - the animated logo;
  - "Sugar Treatment • Surgery • Emergency 24/7";
  - "MISBAH NOOR" and "MEDICAL COMPLEX" (in blue);
  - the address and both phone numbers;
  - "Aaj hi consult karein".
- **Transitions:** warm light leaks at the B-roll transitions.

## B-roll, by output time

| Out (s) | Shot | Line |
|---|---|---|
| 6.2–9.7 | Glucometer (illustrative, from v1) | "kisi doctor se medicine li, to mujhe aaram nahi tha aa raha" |
| 21.4–26.4 | Sleep (illustrative, from v1), with the 8–10 MAHINE stat | "…8–10 mahine baad bare sukoon ki neend soya hoon" |
| 29.6–31.3 | Real MNMC prescription pad (card) | "aap ne bari achi medicine prescribe ki hai" |
| 31.3–34.1 | Real MNMC exterior (card), with the location chip | "Ye Ali Town Station ke qareeb hai" |
| 45.4–47.3 | **New:** real MNMC entrance at night, EMERGENCY 24/7 sign (card) | "To maine phir idhar beti ko le ke aaya" |
| 54.8–57.4 | Operation theatre (illustrative, from v4) | "operation theater dikhayein ge … dekha" |
| 58.9–61.0 | **New:** real MNMC entrance and reception (card) | "Baqi tamam sahuliyat achi hain idhar" |

New AI B-roll could not be generated this session: the Hugging Face ZeroGPU quota was used up and the Gemini image quota is 0. The two new shots are real MNMC photos (`reel/v3/B.png`, `reel/v3/D.png`).

## Rebuild (scratch paths, in order)

```
python3 -I scripts/feat.py && python3 -I scripts/pauses.py && python3 -I scripts/held.py   # needs work/ from v1
python3 -I scripts/edl2.py                                         # -> pr2/work/edl.json, words_out.json
python3 -I ../patient_review/scripts/aroll.py dl/src.mp4 pr2/work  # video pieces
python3 -I scripts/voice2.py dl/src.mp4 pr2/work 48000             # crossfaded voice
python3 -I scripts/make_ass.py pr2/work                            # captions.ass + timeline.json
python3 -I scripts/assets.py pr2/work assets                       # chips, cards, leaks
python3 -I ../patient_review/scripts/mix.py pr2/work assets        # mix.m4a, -14 LUFS
python3 -I scripts/build.py pr2/work pr2/work/video.mp4            # crf-16 master
bash ../patient_review/scripts/deliver.sh pr2/work/video.mp4 pr2/work/mix.m4a misbahnoor_patient_review_reel_v2.mp4
```
