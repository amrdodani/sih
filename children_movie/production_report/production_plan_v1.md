# Production Plan v1: "Pip and the Vanishing Puddle"

Status: **awaiting approval**. No credits spent; nothing installed; no configuration changed.

## 1. Conclusion

- **The plan is ready; the budget is not.** The account has **200 credits**. A finished 5-minute film on the recommended route needs about **41,500 credits minimum and about 54,000 with a re-take reserve.** On every cinematic model, 200 credits cannot buy even one 10-second clip.
- **Recommended route:** Minimax Hailuo 3 (native high resolution, image references for consistency, audio references for lip sync), run as 30 ten-second clips, with staged spending gates.
- **Possible now with 200 credits (needs your OK):** the look-development stills (style key plus Pip, Lenny and Nimbus), **180 credits**. You'd see the characters before buying anything.

## 2. Approaches considered

| Route | Video engine | Est. credits, full film | Strengths | Weaknesses |
|---|---|---|---|---|
| **A (recommended)** | Minimax Hailuo 3, reference mode, 30 × 10 s | **~41,500 min / ~54,000 planned** | Pixara's verified engine for kids' talking-character blocks; native "2K" so no upscaling; up to 9 image refs + 3 audio refs per clip | Mid-price; native sound output **unconfirmed** (see risk 4) |
| B (budget) | Minimax Hailuo 3 Max @768P + upscale | **≥ ~24,000 + upscale** (price only known after the first run) | Newer; sharper prompt adherence; native-audio and lip-sync tags | 768P must be upscaled to reach 1080p; real price unknown until a clip runs |
| C (premium) | ByteDance Seedance 2.5 @720p + upscale | **≥ ~105,000** (≈250,000 at native 1080p) | Strongest physics, native sound, audio-driven lip sync, 30 s takes | 2–5× the cost of A; 720p needs upscaling unless paying 1080p rates |

Rejected:
- **Google Veo 3.1**: ~3,200 credits per 8 s at 1080p (~120,000 for the film), no audio-reference input for our recorded voices, SynthID watermark on every output.
- **Kling 4.0**: native 1080p at ~2,350 per 10 s, but no audio-reference field, so every dialogue block would need a separate lip-sync pass.
- **One long generation**: the brief rules it out, and no model goes beyond 30 s.

**Why A:** it is the only route that hits 1080p+ without upscaling, drives lips from our own recorded dialogue, and has a verified Pixara recipe for exactly this format. It costs about half of C. B is the fallback if the budget can't stretch: approve a single test clip and we learn its real price.

## 3. Budget for Route A (credits)

| Line | Basis | Minimum | Planned |
|---|---|---|---|
| Look-development and reference stills | ~25 stills × 45 (Seedream 5 Pro) + ~8 re-rolls | 1,125 | 1,500 |
| Title and end card (exact text) | 2 × ≥150 (Nano Banana Pro) | 300 | 300 |
| Dialogue recording | 54 takes, ElevenLabs V4, ~8 avg, one retake allowance | 430 | 900 |
| **Video clips** | **30 × 1,300** | **39,000** | **39,000** |
| Re-take reserve | ~25% (about 7–8 clips) | 0 | 9,750 |
| Music bed | Minimax Music 3, 300 s instrumental | 600 | 600 |
| Sound-effects contingency | Only if clips lack usable sound | 0 | 900 |
| Lip-sync repair contingency | Only for failed blocks | 0 | 1,000 |
| Assembly, frame QC, captions, loudness | Local FFmpeg (needs the network approval in §5) | 0 | 0 |
| **Total** | | **~41,500** | **~54,000** |

If the network approval is declined, add Pixara-side assembly (from 300 per render), frame extraction (1 per frame, ~200) and ZapCap captions (from 105): about +1,000.

**Dollar cost: I cannot confirm it.** I found no published Pixara price per credit. Check your Pixara account's billing page, then multiply.

**Spending controls:** `estimate_cost` before every batch; a running ledger in `production_report/credit_ledger.md`; I stop and ask if any wave would exceed its line by more than 10%.

## 4. Staged production (each gate is a stop point)

| Gate | What happens | Credits | You check |
|---|---|---|---|
| **0 (now, existing balance)** | Style key + hero portraits of Pip, Lenny, Nimbus | **180** | The look and the three designs |
| 1 | Full roster (bodies, variants, 10 locations, props), title cards, all 54 voice takes, **2 canary clips**: B07 (vapor effect) and B15 (three characters, dialogue) | ~5,100 | Voices; lip sync; likeness in motion; whether clips carry sound |
| 2 | Remaining 28 clips in 4 waves of 7, with frame QC and re-takes between waves | ~36,400 + reserve | ~70 s of footage per wave |
| 3 | Music, sound design, assembly, colour match, captions, loudness, final QC, export | ~600 | The final film |

## 5. Approvals needed

1. **Creative:** topic, story, cast and style (`screenplay/`, `characters/specifications/`). Approve or send changes.
2. **Route:** A (recommended), B or C.
3. **Gate 0 spend:** 180 of the current 200 credits.
4. **Credits (you do this; I can't and won't buy):** about 54,000 for Route A, before Gate 1.
5. **Network:** this cloud container's proxy blocks `pixara.ai`. Once the first asset shows which host serves media, I'll request that one host be allowed (an approval prompt) so assembly and QC run locally for free.
6. **Final delivery location** (at Gate 3): a 5-minute 1080p MP4 is roughly 200–400 MB, over GitHub's 100 MB file limit, so it won't go in git. It stays in your Pixara library; another destination can be chosen then.

## 6. Pipeline (Route A)

1. **Style key**, then **anchor stills** in a star pattern (every still references the approved hero, never the previous still). Character sheets are for your review only and are never sent to the video model.
2. **Voices first**: every line recorded on ElevenLabs V4 (Jessica, Liam, Bill), checked for duration and pace. Each line sits in its block's timing window, with pauses kept for the interactive gaps.
3. **Clips**: Hailuo 3 reference mode, 10 s, 16:9; refs ordered location → characters → props; the speaker's takes as audio references; prompt = style contract + four timed shots + sound notes + exclusions (no text, no extra characters, listener's mouth closed).
   - **Constraint found in the model schema:** Hailuo 3 accepts audio references of **2 to 15 s each, at most 15 s combined**. Short takes ("Oh!", "Rain!", "Bye, friends!") will be padded with silence to 2 s (FFmpeg locally, or Pixara's 1-credit audio merge), and a speaker's turns within one block are joined into one reference.
4. **Canary first**, then batches; failed or refused jobs are refunded by Pixara.
5. **Assembly in FFmpeg**: 30 clips back to back on a 300.0 s timeline; title and end card overlays; quiz icons; dialogue, ambience, SFX and ducked music on separate stems; light colour matching across blocks; `loudnorm` to −16 LUFS, −1 dBTP.
6. **Captions** authored from the script and timed to the takes: a clean master plus a captioned copy.
7. **Export**: MP4, H.264 High, AAC 48 kHz stereo, 1920×1080, 16:9, constant frame rate (24 fps; if the canary's native rate is 30, the master uses 30 to avoid frame-rate conversion).

## 7. Quality control

Per clip (frames every ~1 s, plus first and last):

| Check | Pass rule |
|---|---|
| Identity | Pip: curl tip + inner bubble + navy eyes. Lenny: seven spots + gold glasses + amber eyes. Nimbus: flat base, white/grey as scripted. |
| Anatomy | Lenny has six legs; Pip has two nub arms and no legs; no extra limbs |
| Cuts | Four shots, none over ~3 s; first frame already moving |
| Lip sync | Only the scripted speaker's mouth moves; the listener's stays closed |
| Text | No stray letters or logos anywhere |
| Style | Matches the style key; no photoreal drift |

Defect policy: re-take only for a **named** defect; at most 2 re-takes per clip, then a reworded prompt, then a reframed beat. Localized defects go to an edit model instead of a full re-take.

Whole master (FFmpeg measurements, not impressions): duration 300.0 ± 0.1 s (`ffprobe`); 1920×1080 and constant fps; `blackdetect` finds no black frames outside the end; `silencedetect` finds no gap over 1.5 s outside the scripted pauses; `ebur128` integrated −16 ± 1 LUFS; dialogue never overlaps (from the edit decision list).

**My limits, stated plainly:** I can inspect stills and read transcripts and measurements. **I cannot watch motion or hear audio.** Lip-sync smoothness, voice warmth and music feel need your eyes and ears: about 70 s per wave, with a checklist of exactly what to look for in each block. The final QC report will say which checks were measured and which were human-reviewed.

## 8. Risks

| # | Risk | Likelihood | Mitigation |
|---|---|---|---|
| 1 | Budget shortfall (200 vs ~54,000) | Certain | Gates; Route B fallback; nothing generated without approval |
| 2 | Character drift between clips | Medium | References on every clip; canary; named-defect re-takes |
| 3 | Lip sync imperfect on cartoon mouths | Medium | Tested in canary B15; lip-sync repair models as a fallback |
| 4 | Hailuo 3 may return clips without usable sound (its catalog tags list no native audio) | Unknown | Canary reveals it; sound-effects models are budgeted |
| 5 | Moderation refusals | Low–medium | Retry policy (same ×2, reworded ×2, reframed); no "child/kid" words in prompts |
| 6 | Science wording drift in generated speech | Low | Lines are recorded from the locked script; transcript checks |
| 7 | AI-video ceiling vs "feature-film" polish | Medium | Strict QC and re-takes; the QC report is honest about any compromised shot instead of hiding it |

## 9. What this affects, and rollback

- **Repository:** this repo is an unrelated static website. All work sits in `children_movie/` on branch `claude/beautiful-mendel-ifqo6a`. The default branch and any GitHub Pages site are untouched unless merged. Rollback: delete the folder or the branch.
- **Credits:** spent credits are not refundable except for failed jobs, which Pixara refunds. Each gate is a stop point, so the most at risk at once is one gate's budget.
- **Environment:** the only planned change is allowing one Pixara media host, made through an approval prompt and reversible in the environment settings.
