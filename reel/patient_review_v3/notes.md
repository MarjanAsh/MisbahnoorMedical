# MNMC patient review reel, v3: repeats removed, doctor ticker

**Final:** `reel/misbahnoor_patient_review_reel_v3.mp4`. It is 1080×1920 at 30 fps and 83.5 s long: 79.0 s of conversation plus a 4.5 s end card. Audio is normalised to −14 LUFS.

v3 is v2 (`reel/patient_review_v2/`, which has the grade, look and breath trims) with two changes asked for in review. Both are rebuilt from the raw Drive video.

## 1. Repeated speech removed (80.8 s → 79.0 s)

| Source (s) | Removed | Now reads |
|---|---|---|
| 12.53–13.67 | "Acha, mujhe ye batayein," (the doctor started the question twice: "…batayein, sab se pehle … batayein") | "Sab se pehle to aap apni sugar ke baare mein batayein." The reel now opens on the question itself. |
| 36.33–37.00 | the first "last night" ("second day, last night phir … to last night taqreeban") | "Aur second day, phir Doctor sahab ne medicine change kar ke di, to last night taqreeban main 8–10 mahine baad bare sukoon ki neend soya hoon." |

The cut points come from 10 ms pitch, level and fricative tracks (`pr2/f0.npz`):

- **First cut.** The new start, 13.667, sits in the −36…−39 dB gap after "batayein", with a 15 ms fade-in.
- **Second cut.** It runs from the end of the vowel in "day" to the quiet frame (−35 dB) just before the aspirated "ph" of "phir".
- **Joins.** Both ends lie on the 1/30 s video grid. The join is a 24 ms equal-gain crossfade, and a punch-out lands on it, so the picture cut is hidden.

The cuts are the `EXTRA` list in `scripts/edl2.py`. Words inside them are dropped from the captions.

Every graphic was timed on the v2 edit. `M()` in `scripts/make_ass.py` carries each one onto the v3 edit through source time:

- chips;
- B-roll;
- cards;
- stats;
- light leaks;
- word-timing fixes.

## 2. Doctor ticker (whole reel, end card included)

A navy band at y 222–286 sits just under the MNMC brand tag. It has blue hairlines, and the text fades out at both edges. The text scrolls right to left:

> **Dr. Asim Iqbal** (FCPS, MRCP-UK) • Certified in Diabetes from Aga Khan Medical University • 📞 0316-8021067 • 📞 042-32460381 •

- **Style:** the name and phone numbers are Inter Bold in white, the qualifications are in blue, and the certification is Inter SemiBold. The 📞 emoji is rendered in colour (Noto Color Emoji).
- **Speed:** 120 px/s, which is exactly 4 px a frame, so the scroll is smooth with no judder. One full cycle takes 17.9 s, so the ticker runs past about 4.7 times.
- **Placement:** it is drawn over everything, B-roll and end card included. The stat graphics ("SUKOON KI NEEND", "83 SAAL") were moved 40–60 px down to clear the band.
- **Renderer:** `scripts/ticker.py` (PIL → RGBA png-mov). The overlay is the last step in `scripts/build.py`.

## Rebuild (scratch paths, in order)

```
python3 -I scripts/edl2.py                                         # v3 EDL (EXTRA repeat cuts) + words_out.json
python3 -I ../patient_review/scripts/aroll.py dl/src.mp4 pr2/work  # video pieces
python3 -I scripts/voice2.py dl/src.mp4 pr2/work 48000             # crossfaded voice
python3 -I scripts/make_ass.py pr2/work                            # needs pr2/work/edl_v2.json (= ../patient_review_v2/edl.json)
python3 -I scripts/assets.py pr2/work assets                       # chips, cards, leaks
python3 -I scripts/ticker.py pr2/work                              # doctor ticker
python3 -I ../patient_review/scripts/mix.py pr2/work assets        # mix.m4a, -14 LUFS
python3 -I scripts/build.py pr2/work pr2/work/video.mp4            # crf-16 master
bash ../patient_review/scripts/deliver.sh pr2/work/video.mp4 pr2/work/mix.m4a misbahnoor_patient_review_reel_v3.mp4
```
