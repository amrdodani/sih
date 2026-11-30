# Quality-Control Report: "Pip and the Vanishing Puddle"

Checked 2026-11-30 on the rendered files, not on generation logs. Raw numbers: `qc_measurements.json`. Frame review: `contact_sheet_final.jpg` (the middle frame of each of the 30 blocks).

## 1. Measured (FFmpeg / ffprobe)

| Requirement | Target | Main film | Captioned copy | Result |
|---|---|---|---|---|
| Runtime | 5:00 exactly | 300.000 s | 300.000 s | Pass |
| Frames | 24 fps constant | 7,200 frames, 24/1 | 24/1 | Pass |
| Resolution / aspect | ≥1920×1080, 16:9 | 1920×1080 | 1920×1080 | Pass |
| Video codec | H.264 | H.264 High, yuv420p | H.264 High | Pass |
| Audio codec | AAC | AAC-LC 48 kHz stereo, 192 kb/s | same | Pass |
| Loudness | −16 LUFS integrated | −16.0 LUFS | −16.0 LUFS | Pass |
| True peak | ≤ −1 dBTP | −1.3 dBTP | −1.3 dBTP | Pass |
| Black frames | none | none (`blackdetect` d≥0.08 s) | none | Pass |
| Accidental silence | none | no gap >1.5 s below −45 dB | none | Pass |
| Overlapping dialogue | none | 0 overlaps across 57 lines (`editing/mix_report.json`) | — | Pass |
| Even level across blocks | no dips or spikes | block RMS −16.9 to −21.6 dB | — | Pass |
| File size | GitHub-friendly | 89.0 MB | 75.1 MB | Both < 100 MB |
| Captions | all dialogue | 57 cues, from the script text | burned in | Pass |

## 2. Inspected by eye (still frames)

| Check | How | Result |
|---|---|---|
| Character consistency | Mid-block frame of all 30 blocks, plus 6 frames per block during review | Pass. The same code draws every frame: Pip's curl tip, bubble and navy eyes; Lenny's 7 spots, gold glasses and amber eyes; Nimbus's flat base. |
| Colour | Encoded frames | Pass, after fixing an RGB/BGR channel swap found on the first render |
| Anatomy | Review sheets | Pass, after fixes: Lenny's arms were too long; his shell crossed itself in flight |
| Stray text | All frames reviewed | Pass. Only the title, the end card and the captions contain text. |
| Lip sync (spot check) | 0:41.2 (Pip speaking) vs 0:43.3 (thinking pause) | Pass. Mouth open on the line, closed in the pause. |
| Framing | Review sheets | Pass, after fixes: title covering Lenny (B02), vapor Pip invisible (B07), characters too small in the crane shot (B09), hands not meeting (B20), Pip leaving the frame (B22), characters overlapping (B26) |
| Photosensitivity | B19 thunder flash | One soft white flash (50% opacity, ~0.17 s) at 3:07. Well under 3 flashes per second. |

## 3. Not verifiable here: needs a human watch-through

I cannot hear audio or watch motion. These are unverified, not passed:

| Item | Where to check | What to judge |
|---|---|---|
| Voice naturalness and age | 0:10 Pip, 0:30 Lenny, 2:20 Nimbus | Do the pitch-shifted voices sound natural, not robotic or "chipmunk"? Do Pip and Lenny read as young? |
| Pronunciation | 1:50 "condensation", 3:30 "precipitation" | Correct American pronunciation |
| Music under dialogue | whole film | Music audible but never covering words (designed ~9 dB under speech, ducked a further ~8 dB) |
| Sound-effect volume | 0:02 splash, 1:10 boing, 3:07 thunder | Not startling for a 7-year-old |
| Motion smoothness | 1:20 crane, 3:30 fall | No judder in camera moves |
| Lip-sync feel | any dialogue | Mouths follow loudness, not exact word shapes (see §4) |

## 4. Known limitations (stated, not hidden)

1. **Look:** a 2D/2.5D storybook cartoon drawn in code, **not** Pixar-style 3D. This is a consequence of the zero-cost requirement (no GPU, no paid video models).
2. **Animation:** puppet-style (squash and stretch, blinks, eye direction, arm poses, hops, flight). There is no full-body keyframe acting, and no walk cycles beyond a simple leg shuffle.
3. **Lip sync:** the mouth opens with the loudness of the recorded line. It is accurate in timing (the same timeline drives the audio and the mouth), but it is not phoneme-accurate.
4. **Voices:** Kokoro text-to-speech, adult voices pitch-shifted to sound younger. There is no emotion control beyond punctuation and speed.
5. **Music:** an original score using a General MIDI soundfont. Functional and licence-safe; not orchestral-recording quality.
6. **Science:** claims 6 (droplets merge until heavy) and 7 (precipitation definition) are marked "Supported" in `research/03_fact_check.md`; their source text was not fetched. They are standard textbook statements, but confirm them before formal classroom use.

## 5. Defects found and fixed during production

| Defect | Fix |
|---|---|
| Lenny's arms reached the ground (looked like 8 legs) | Shorter arms, shoulder moved up, inverse-kinematics poses |
| Shell halves crossed when flying | Rotation reversed; dark abdomen added |
| Red and blue swapped in video | FFmpeg input set to BGRA (Skia's native format) |
| Film grain made the film ~600 MB | Grain removed; film is now 89 MB |
| Title covered Lenny's face | Title moved to the opening wide shot |
| Orange "juice" puddle at golden hour | Reflection blended toward water-blue |
| Hand-hold didn't connect, characters overlapped, Pip left frame | Re-staged B20, B26, B22 |
| Captions left orphan words ("go?") | Balanced two-line split |
| Lip movement overridden on two speaking shots | Manual mouth values removed so the voice drives the mouth |
