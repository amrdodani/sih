# Production Report: "Pip and the Vanishing Puddle"

**Delivered 2026-11-30.** An original 5:00 animated film teaching the water cycle to 7-year-olds.

## Deliverables

| File | What |
|---|---|
| `final_movie/Pip_and_the_Vanishing_Puddle.mp4` | Main film, 1920×1080, 24 fps, H.264 + AAC, 300.000 s, 89 MB |
| `final_movie/Pip_and_the_Vanishing_Puddle_captioned.mp4` | Same film with burned-in English captions, 75 MB |
| `subtitles/Pip_and_the_Vanishing_Puddle.en.srt` | Sidecar captions (57 cues) |
| `quality_control/qc_report.md` | Measured QC, by-eye checks, unverified items, limitations |
| `screenplay/screenplay_v1.md` | Screenplay (30 blocks × 10 s) |
| `educational_objectives/learning_objectives.md` | What the child learns; interactive moments |
| `research/03_fact_check.md` | Every science claim with its source and status |
| `characters/references/*_sheet.png` | Character reference library |
| `storyboards/shot_plan_v1.md` | Scene-by-scene plan |
| `engine/` | The complete production code (rebuild steps in `production_plan_v2_free.md`) |

## Costs

| Item | Cost |
|---|---|
| Pixara credits | **0** used (balance still 200) |
| Purchases, subscriptions, paid APIs | **None** |
| Software | Free and open source (licences in `production_plan_v2_free.md`) |

## Tools, models and settings

| Stage | Tool / model | Key settings |
|---|---|---|
| Voices | Kokoro-82M v1.0 (`kokoro-onnx` 0.6.1, onnxruntime 1.32, CPU) | Pip `af_heart` speed 1.03, +2.5 st; Lenny `am_puck` 1.04, +3 st; Nimbus `am_michael` 0.90, −2 st; per-delivery speed ×0.92–1.08; −20 dBFS RMS per take |
| Pitch / edit | FFmpeg 6.1.1 `rubberband`, `silenceremove` | formants shift with pitch |
| Rendering | skia-python 144.1 | 1920×1080, 24 fps, parallax layers p=0.05–1.15, depth-of-field blur with zoom |
| Encoding (blocks) | libx264 | CRF 17, preset medium, yuv420p, BT.709 |
| Music | mido 1.x → FluidSynth 2.3.4 + FluidR3_GM | 96 BPM, 4 bars per block, 30 cues, gain 0.55 |
| Sound effects | NumPy/SciPy synthesis (53 generators) + FluidSynth one-shots + Kokoro vocal reactions | — |
| Mix | own code + FFmpeg `loudnorm` (two-pass, linear) | music −9 dB under speech, ducking −8.4 dB (60 ms attack, 450 ms release); −16 LUFS, −1.5 dBTP target |
| Captions | libass via FFmpeg `subtitles` | Quicksand Bold, white with dark outline |

## Production statistics

| Measure | Value |
|---|---|
| Dialogue lines | 57 (3 voices), all fitting their 10 s blocks without speed-up |
| Shots | 30 blocks, 4–5 hard cuts each (~125 shots) |
| Render time | 1,146 s for 7,200 frames on 4 CPU cores |
| Interactive moments | 4 (predict, take a side, spot it, quiz) |

## History of decisions

1. **v1 plan (Pixara):** priced at ~41,500–54,000 credits against a 200-credit balance. Not executed.
2. **User instruction:** "everything free … without spending anything."
3. **v2 (built):** a local, free pipeline. The trade-off accepted is a 2D code-drawn look instead of AI-generated 3D video (see `quality_control/qc_report.md` §4).
