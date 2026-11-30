# Production Plan v2: Zero-Cost Pipeline

**Supersedes the paid Pixara plan (v1)** after the instruction on 2026-11-30: "I need everything free … without spending anything."

## Decision

| Question | Answer |
|---|---|
| Credits spent | **0.** No Pixara credits were used, and the 200-credit balance is untouched. |
| Purchases or subscriptions | None |
| Paid APIs | None. Everything runs locally in the container. |
| What changed creatively | Visuals moved from AI-generated 3D video to **code-drawn 2D vector animation**. Story, script, cast, learning goals and runtime are unchanged. |

### Why not Pixara at zero cost

- Pixara's `useDailyQuota` option was tested with `estimate_cost`; prices were unchanged (35 credits per image, 1,300 per clip). No free generation path was found.
- 200 credits buy no video clip on any model (cheapest priced clip: 400 credits).

### Why code-drawn animation instead of free local AI video

- The container has **no GPU** (4 CPU cores). Local video diffusion models need a GPU and multi-gigabyte weights from Hugging Face, which this network blocks.
- Vector animation drawn in code is fully deterministic: Pip, Lenny and Nimbus are drawn by the **same functions in every frame**, so faces, colours and props cannot change between shots. That meets the brief's character-consistency requirement better than generative video would.
- Trade-off (stated plainly): the look is a **polished 2D/2.5D storybook cartoon**, not Pixar-style 3D. Character animation is puppet-style (squash and stretch, blinks, eye direction, arm poses, lip movement), not full-body keyframe acting.

## Pipeline

| Stage | Tool (free) | Licence | Output |
|---|---|---|---|
| Dialogue (57 lines) | Kokoro-82M v1.0 via `kokoro-onnx` + onnxruntime, CPU | kokoro-onnx: MIT (read from the package). Model weights: Apache-2.0, **from memory, not verified here** | `generated_audio/dialogue/*.wav` |
| Voice character | FFmpeg `rubberband` pitch shift (Pip +2.5 st, Lenny +3 st, Nimbus −2 st) | FFmpeg (GPL build) | distinct voices: median F0 238 / 149 / 112 Hz |
| Lip sync | Per-frame mouth opening from each take's loudness envelope | own code | `editing/timeline.json` |
| Characters, locations, effects | skia-python vector rendering | BSD-3 | `characters/references/*.png`, `scenes/*.mp4` |
| Animation | 30 block scripts, 4 shots each, eased camera moves and depth-of-field | own code | `engine/blocks.py` |
| Music | Original score composed in code (MIDI via `mido`), rendered by FluidSynth with the FluidR3_GM soundfont | mido MIT; FluidSynth LGPL-2.1; FluidR3 **MIT** (read from Debian copyright) | `music/score.wav` |
| Sound effects | 53 effects synthesized with NumPy/SciPy, plus 3 FluidSynth one-shots and 3 Kokoro vocal reactions | own code | `sound_effects/`, `generated_audio/vocal_fx/` |
| Mix | Dialogue + effects + ambience + ducked music; two-pass `loudnorm` | own code + FFmpeg | `generated_audio/master.wav` |
| Captions | SRT from the recorded timeline; burned in with libass | — | `subtitles/*.srt` |
| Fonts | Quicksand (titles, captions), Comic Neue (installed, unused) | OFL-1.1 | — |
| Assembly and QC | FFmpeg concat/mux, `blackdetect`, `silencedetect`, `ebur128`, ffprobe | — | `final_movie/`, `quality_control/` |

## How to rebuild from scratch

Run these from `children_movie/` with the project venv (`/home/user/movie-venv`):

```bash
/home/user/movie-venv/bin/python -m engine.voices
```

```bash
/home/user/movie-venv/bin/python -m engine.refsheets
```

```bash
/home/user/movie-venv/bin/python -m engine.make_video
```

```bash
/home/user/movie-venv/bin/python -m engine.music
```

```bash
/home/user/movie-venv/bin/python -m engine.mix
```

```bash
/home/user/movie-venv/bin/python -m engine.assemble
```

One-time setup in a fresh container (all free; the network allows PyPI, Ubuntu apt and GitHub releases):

```bash
python3 -m venv /home/user/movie-venv && /home/user/movie-venv/bin/pip install skia-python kokoro-onnx onnxruntime soundfile mido numpy scipy
```

```bash
apt-get install -y fluidsynth fluid-soundfont-gm libegl1 libgl1 fonts-quicksand fonts-comic-neue
```

```bash
mkdir -p /home/user/movie-models/kokoro && cd /home/user/movie-models/kokoro && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

Expected model checksums (SHA-256):
- `kokoro-v1.0.onnx`: `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5`
- `voices-v1.0.bin`: `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d`
