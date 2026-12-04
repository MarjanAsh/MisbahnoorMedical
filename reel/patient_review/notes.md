# MNMC patient review reel (sugar treatment, daughter's appendix, 83-year-old father)

Final: `reel/misbahnoor_patient_review_reel.mp4`. It is 1080×1920 at 30 fps, 91.5 s long (87.0 s of conversation plus a 4.5 s end card). Video is H.264 High at 7.6 Mbps and audio is AAC 256 kb/s, normalised to −14 LUFS.

Source: the Drive video `1fEEz_oSGUlxwH1AkQN9sIg_jqE56zlRi`, 163 s, 1080×1920. It is a conversation between a doctor and a patient in the consultation room.
Style: the same pipeline as v4 (`reel/v3/*`, `reel/style-sheet.md`), recoloured to navy `#0B1F3A`, white and gold `#F2C14E`.

## What was cut (163 s → 87 s)

| Source time | Removed | Why |
|---|---|---|
| 3.5–12.6 | Mic setup, salaams and "how are you" | Not part of the review |
| 50.6–75.6 | The doctor's 25 s multi-part question about the father's admission (facilities, staff behaviour, recommend?) | Too long. The patient answers it later. The edit keeps its last clause, "…to aap kya recommend karte hain in ko?" |
| 80.8–87.7 | "Ji doctor sahab, aah, father se pehle main dekhne walon ko bataun ke…" | Lead-in only |
| 89.2–94.1 | Repeated "diagnose hua tha" and "she's six years old" | Repeat. The age stays on card 2 ("BETI • 6 SAAL") because the speaker states it |
| 103.0–108.0 | Unclear code-switched aside ("…someone told me to come over here") | Audio too unclear to caption accurately |
| 109.9–111.2 | "Doctor sahab ne" | False start |
| 133.6–139.3 | Short prayer for the father's recovery | Partly unintelligible, so it could not be captioned accurately |
| 153.2–156.0 | "Aur baqi Alhamdulillah ji, I am satisfied" | Repeats the line just before it |
| Throughout | "ji", "aah", "matlab", and pauses longer than 0.5 s (cut to 0.24 s) | Fillers and dead air |

The edited audio was re-transcribed (faster-whisper large-v3, Urdu) to check that no word was clipped at a cut. Two lines are code-switched English that the Urdu pass drops, "then I became satisfied" and "JazakAllah". Separate English passes and the energy and spectrum at each cut confirmed both are intact.

## Final transcript (output time | source time | text)

| Out (s) | Source (s) | Text |
|---|---|---|
|  0.00– 2.87 |  12.53– 15.40 | Acha, mujhe ye batayein, sab se pehle to aap apni sugar ke baare mein batayein. |
|  2.87– 7.33 |  17.17– 21.63 | Meri sugar taqreeban dhai saal pehle diagnose hui thi, to kisi |
|  7.33– 9.30 |  22.23– 24.20 | doctor se medicine li, to mujhe |
|  9.30–14.67 |  24.67– 30.03 | aaram nahi tha aa raha. To Doctor sahab se maine phir aaj se do din pehle consult kiya. |
| 14.67–19.13 |  30.03– 34.50 | Doctor sahab ne mujhe pehle din ek medicine di, us se mujhe aaram aaya. Aur |
| 19.13–29.30 |  34.77– 44.93 | second day, last night phir Doctor sahab ne medicine change kar ke di, to last night taqreeban main 8–10 mahine baad bare sukoon ki neend soya hoon. Aur |
| 29.30–34.47 |  45.50– 50.67 | I'm thankful to Doctor sahab ke aap ke paas aaya main, aap ne bari achi medicine prescribe ki hai. |
| 34.47–39.70 |  75.53– 80.77 | Ye Ali Town Station ke qareeb hai, idhar societies hain kaafi zyada, to aap kya recommend karte hain in ko? |
| 39.70–41.60 |  87.67– 89.57 | August mein meri beti ka |
| 41.60–44.23 |  94.10– 96.73 | appendix diagnose hua tha. To phir |
| 44.23–49.70 |  97.53–103.00 | kuch aas paas ke hospitals mein gaya, to mujhe udhar satisfaction nahi hui. Emergency ki situation bhi thi. |
| 49.70–51.57 | 108.03–109.90 | To maine phir idhar beti ko le ke aaya. |
| 51.57–58.17 | 111.17–117.77 | Aap ke Dr. Umar ne bara cooperate kiya, aur sara assess kar ke to bara urgently operate kiya. |
| 58.17–58.43 | 117.83–118.10 | Us |
| 58.43–63.90 | 118.40–123.87 | se pehle maine kaha ji, mujhe pehle operation theater dikhayein ge. Maine operation theater dekha, to then I became satisfied. |
| 63.90–72.77 | 124.77–133.63 | Baqi tamam sahuliyat achi hain idhar. Phir abhi paanch din pehle apne father ko le ke aaya hoon main, un ki bari tabiyat kharab thi, he is 83 years old. |
| 72.77–77.37 | 139.30–143.90 | To bara acha aap ke staff ne idhar deal kiya, aap ke doctors bare achay idhar. |
| 77.37–85.30 | 145.33–153.27 | To the core of my heart I am satisfied from the services you provided, your very well trained staff here you have. |
| 85.30–87.03 | 155.93–157.67 | Jazak Allah, thank you so much. |

## Graphics, by output time

All graphics are drawn in ASS by `make_ass.py`, except the logo and photo cards, which are overlaid in `build.py`.

- **Throughout:** header pill (navy, gold outline) with the official MNMC logo, "MISBAH NOOR / MEDICAL COMPLEX" and "PATIENT REVIEW". Captions in white show 4 words at most, with keywords in gold.
- **7.3 s:** glucometer B-roll.
- **16.9 s:** card 1, "SUGAR KA ILAAJ" (pehla din: aaram aaya, doosra din: medicine change).
- **25.2 s:** "sukoon ki neend" sleep B-roll.
- **32.8 s:** MNMC prescription pad (a real frame from the source).
- **34.6 s:** hospital exterior photo card, plus the location chip "Ali Town Station, Raiwind Road · Thokar Niaz Baig".
- **40.7 s:** card 2, "BETI • 6 SAAL".
- **52.1 s:** lower third "DR. UMAR – Beti ka operation kiya".
- **59.9 s:** operation-theatre B-roll.
- **63.4 s:** "satisfied" check badge.
- **71.7 s:** 83 SAAL ring.
- **77.4 s:** card 3, "EK FAMILY • 3 MAREEZ".
- **87.0 s:** end card with the animated logo, services, address, both phone numbers and "Aaj hi contact karein".

## Asset provenance

- **Logo:** the official MNMC logo, exported transparent from the Canva design `DAG6eYOONRw` (page 1). It matches the hospital's Facebook page avatar.
- **Address and phones:** taken from the Canva "Misbah Noor SMM" design: 176-A Main Ali Town Station, Raiwind Road, Thokar Niaz Baig, Lahore | 0316-8021067 | 042-32460381.
- **Real images:**
  - `A.png`: the hospital exterior, carried over from v3.
  - `rx_card.png`: the MNMC prescription pad, a frame from the source at 162.55 s.
- **AI-generated illustrative B-roll:**
  - `gluco.png` and `sleep.png` were made for this reel.
  - `ot.png` was carried over from v4.
- **Music and SFX:** procedurally synthesised by `sfx.py` (royalty-free). The voice chain is high-pass, light denoise, EQ and compression. Music is ducked under speech.
- **Taken from the audio:**
  - "Dr. Umar": Urdu ASR confidence 0.85, the same in two passes.
  - "83 years old": spoken in English.
  - "do din pehle", "paanch din pehle" and "8–10 mahine".
  - "Societies": the doctor's line, confirmed by Urdu, English and Hindi passes.

## Rebuild (scratch paths, in order)

```
python3 scripts/asr.py work/audio16k.wav large-v3 ur work/asr_ur_large.json     # word timestamps
python3 scripts/edl.py work                                                      # pieces -> edl.json, words_out.json
python3 scripts/aroll.py dl/src.mp4 work && python3 scripts/voice.py dl/src.mp4 work
python3 scripts/make_ass.py work                                                 # captions.ass + plan.json
(cd assets && python3 ../scripts/sfx.py 100)                                     # music bed + SFX (writes to cwd)
python3 scripts/assets.py assets dl/src.mp4 91.583 "[7.34, 25.167, 34.466, 39.7, 59.893, 87.033]"
python3 scripts/mix.py work assets                                               # mix.m4a, -14 LUFS
python3 scripts/build.py work assets work/video.mp4                              # crf-16 master
bash scripts/deliver.sh work/video.mp4 work/mix.m4a misbahnoor_patient_review_reel.mp4
```

The `.mov`, `leak.mp4` and `.wav` intermediates are regenerated by the scripts and are not committed.
