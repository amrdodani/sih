# Environment and Tool Inspection

Inspected 2026-11-30. Everything below was observed in this session unless marked **Assumption** or **Uncertain**.

## 1. Local environment (Facts)

| Item | Observed |
|---|---|
| OS | Ubuntu 24.04.5 LTS, Linux 6.18 x86_64 (ephemeral cloud container) |
| CPU / RAM | 4 cores / 15 GiB |
| Disk | 60 GB available |
| GPU | None (`nvidia-smi` absent, no `/dev/dri`). Does not matter here: all generation runs on Pixara's servers. Local work is FFmpeg on the CPU only. |
| FFmpeg / ffprobe | 6.1.1, with `libx264`, `aac`, `loudnorm`, `xfade`, `subtitles`/`ass` filters |
| Python | 3.13.18 with NumPy and Pillow |
| Node / npm | 22.23.5 / 10.9.9 |
| ImageMagick | 6.9.12 (`convert`) |
| SoX | Not installed. **Not needed**: FFmpeg covers trimming, mixing, loudness and fades. |
| Blender | Not installed. Not needed. |

**Nothing was installed.** No dependency is missing for the planned pipeline.

## 2. Claude Code configuration (Facts)

- No `.mcp.json` and no `.claude/` folder in this repository. `~/.claude.json` lists no local MCP servers.
- **Pixara MCP is already connected** as an account-level connector, so the `https://mcp.pixara.ai/mcp` endpoint needed no manual configuration. All 50+ Pixara tools loaded and answered. **No configuration was changed.**
- Authentication works: `get_credits` returned the balance.

## 3. Network restriction (Fact, with production impact)

- The container's outbound proxy **blocks `pixara.ai`** (`CONNECT tunnel failed, response 403`).
- Effect: generated media cannot be downloaded into this container yet, so local FFmpeg assembly, frame QC and caption burn-in are blocked until the Pixara media host is allowed.
- **Uncertain:** the exact media CDN hostname. It will be known from the first generated asset's URL. An allowlist change for that one host goes through an approval prompt.
- Fallback without the network change: Pixara's own assembler (from 300 credits per render) and frame extraction (1 credit per frame).

## 4. Pixara account (Facts)

- **Credit balance: 200 credits.**
- Asset library: empty (no prior generations).
- **Dollar price per credit: I cannot confirm it.** A web search found no Pixara pricing page. To verify, open your Pixara account's billing or pricing page.

## 5. Pixara tools discovered (Facts: names from the live tool list)

| Capability | Pixara tool(s) |
|---|---|
| Image generation, character stills | `generate_image`, `character_sheet_from_photo` (real people only, not for us), `caricature_influencer` |
| Text-to-video, image-to-video, reference-to-video | `generate_video`, `generate_batch`, `wait_for_job(s)` |
| Motion control | `motion_control` (Kling 3.0 Motion Control) |
| Re-performance / recast | `reperform_clip`, `recast_video` |
| Voice | `generate_voiceover`, `list_voices`, `clone_voice` |
| Lip sync | `lip_sync` (Sync Lip Sync 3 / 2 Pro / 2, Kling Lip Sync, VEED Lipsync V2, HeyGen, Pixverse), `avatar` |
| Sound effects | `add_sound_effects` (Sonilo Sound Effects, Mirelo SFX 1.6) |
| Music | `generate_music` |
| Editing / extend | Seedance 2.5 Edit, Kling 4.0 Edit, Hailuo 3 Max Extend, Runway Aleph 2, and others |
| Upscale | `upscale` (Topaz Video, Flux Video Upscaler, Crystal) |
| Subtitles | `subtitles` (ZapCap, VEED), `list_caption_styles` |
| Colour, relight, reframe | `colorgrade_media`, `relight_media`, `reframe`, `change_camera_angle` |
| Assembly and utilities | `assemble_video`, `media_utility` (FFmpeg trim, merge, extract frame) |
| Cost control | `estimate_cost`, `get_credits` |
| Recipes | `list_skills`, `get_skill` (verified production recipes) |

Recipes read: `cinematic-trailer`, `faceless-explainer` (includes the Kids talking-characters mode), `character-sheet`.

## 6. Video model evaluation (estimates from `estimate_cost`, 10 s clip, 16:9)

| Model (display name) | Released | Max length | Output | Audio-driven lip sync input | Est. credits / 10 s | 300 s of footage |
|---|---|---|---|---|---|---|
| ByteDance Seedance 2.5 @1080p | 2026-07 | 30 s | 1080p | Yes (audio refs) | **6,540** | 196,200 |
| ByteDance Seedance 2.5 @720p | 2026-07 | 30 s | 720p | Yes | **2,658** | 79,740 |
| ByteDance Seedance 2.5 Flash @720p | 2026-11 | 30 s | 720p | Yes | **1,739** | 52,170 |
| Kling 4.0 @1080p | 2026-10 | 30 s | 1080p | No audio-ref field | **2,350** | 70,500 |
| Google Veo 3.1 @1080p (8 s) | 2025-10 | 8 s | 1080p, SynthID watermark | No | **3,200 / 8 s** | ~120,000 |
| Minimax Hailuo 3 (reference mode) | 2026-07 | 15 s | "2K" per Pixara | Yes (`referenceAudioUrls`) | **1,300** | 39,000 |
| Minimax Hailuo 3 Max @768P | 2026-08 | 15 s | 768P | Yes | Not priceable ahead; floor 50/s, so **≥500** | ≥15,000 |
| ByteDance Seedance 2 Mini | 2026-06 | — | — | — | **750** | 22,500 |
| Pixverse V6 Max | 2026-10 | — | — | — | **400** | 12,000 |

Other costs:

| Item | Model | Estimate |
|---|---|---|
| One image | ByteDance Seedream 5.5 | 35 credits |
| One image | ByteDance Seedream 5 Pro (recipe-verified) | 45 credits (list price) |
| One image with exact on-screen text | Google Nano Banana Pro | from 150 credits |
| One ~30-word voice line | ElevenLabs V4 | 16 credits |
| 300 s instrumental music bed | Minimax Music 3 | 600 credits |
| Subtitles | ZapCap | from 105 credits |
| Assembly | Pixara Video Assembler | from 300 credits |

**Conclusion:** at 200 credits, no video clip on any cinematic model can be generated (the cheapest priced 10 s clip is 400 credits). The balance covers only look-development stills and voice tests.

## 7. Voice catalog (ElevenLabs V4, English presets, Facts)

The candidates that fit the cast, all with American accents:

| Voice | Listed traits | Proposed role |
|---|---|---|
| Jessica | young, playful, bright, warm | **Pip** |
| Liam | young, energetic, warm | **Lenny** |
| Bill | old, wise, mature, friendly | **Nimbus** |
| Laura (backup for Pip) | young, sunny enthusiasm, quirky | — |
| Will (backup for Lenny) | young, relaxed optimist | — |

These are adult voices performing young characters, which is standard practice in animation. **Uncertain** until heard: whether Jessica and Liam read young enough. Pixara's voice cards include sample players; listen before the cast is locked.
