# Character Bible and Style Contract

> **v2 update (zero-cost production):** the characters are drawn in code (`engine/characters.py`), so every frame uses the identical design. Voices are local Kokoro v1.0 voices instead of ElevenLabs: **Pip = `af_heart` +2.5 semitones, Lenny = `am_puck` +3 semitones, Nimbus = `am_michael` −2 semitones** (rubberband pitch shift). Reference sheets: `characters/references/*_sheet.png`. The 3D style contract below was the v1 (Pixara) brief; the v2 look is a 2D/2.5D storybook vector style with the same palettes, shapes and identity anchors.

All characters are original. No real person, studio, brand or franchise is referenced in any prompt.

## Style contract (repeated word for word in every image and video prompt)

> Stylised 3D animated feature-film look: chunky rounded characters with soft glossy surfaces and big expressive eyes; soft global illumination with warm sunlight and gentle rim light; rich saturated garden greens, sky blues and sunny yellows, never muted or pastel; shallow depth of field with creamy background blur; subtle film grain; cosy, wonder-filled mood. Springy squash-and-stretch character motion, smooth cinematic camera.

**Negatives (inline, every prompt):** no text, no letters, no logos, no watermark, no extra characters, no humans, no photorealism, no distorted anatomy, no extra limbs.

**Prompt hygiene:** the words "child", "kid" and "childlike" are never used in prompts (moderation); "small", "young" or "little" are used instead.

---

## PIP: the raindrop (lead)

| Field | Specification |
|---|---|
| Apparent age | "about seven" in spirit; youngest of the cast |
| Pronouns | she/her (as written in the script) |
| Body | Teardrop-shaped body of clear, glossy sky-blue water; round bottom; the top tip curls over like a little cowlick. About the size of a blueberry in the world; framed big in close-ups. |
| Face | Round soft face filling the lower two-thirds of the body; tiny rosy cheeks; small, very expressive mouth |
| Eyes | Large round eyes, **deep navy** irises with one white highlight each |
| Signature detail | **One tiny air bubble** floats inside her body (identity anchor in every shot) |
| Limbs | Two stubby water-nub arms that form when she gestures; **no legs** (she hops and bounces) |
| Clothing | None |
| Palette | Body sky blue `#6EC6FF`, highlights white, eyes navy `#1B2A6B`, cheeks `#FF9AA2` |
| Vapor form | Same silhouette at ~60% transparency with swirling mist edges; eyes and curl stay faintly visible so children can track her |
| Big-drop form (B18+) | About 3× larger, same face, curl and bubble |
| Personality | Curious, brave, impulsive, optimistic; asks "why?" constantly |
| Voice | ElevenLabs V4 **Jessica**: bright, playful, warm. American, clear diction. |
| Speaking style | Fast when excited ("Wait wait wait!", "Whoa!"); slows and softens when scared |
| Body language | Bounces when happy, squishes flat when scared, stretches tall when proud |
| Movement | Jelly-like hop with squash-and-stretch wobble; a tiny sparkle on each landing |
| Expressions | Wide-eyed wonder, giggle, worried wobble, determined squint, teary-happy |

## LENNY: the ladybug (best friend)

| Field | Specification |
|---|---|
| Apparent age | about eight; acts like the expert of the pair |
| Pronouns | he/him (as written in the script) |
| Body | Round glossy **cherry-red** shell with **exactly seven black spots** (three per side plus one at the front centre); black head with two white cheek patches |
| Eyes | Big round **honey-amber** eyes |
| Accessory | **Small round gold-rimmed glasses** (identity anchor, in every shot) |
| Antennae / limbs | Two short curly antennae with round tips; six small black legs; stands on the back four and gestures with the front two |
| Wings | Shell halves pop open to reveal thin, clear, slightly iridescent wings |
| Clothing | None |
| Palette | Shell `#E63946`, black `#1A1A1A`, white patches, eyes amber `#FFB703`, glasses gold |
| Personality | Cautious, practical, a lovable worrier; confidently wrong in funny ways; fiercely loyal |
| Catchphrase | "Technically..." (always right before a wrong guess) |
| Voice | ElevenLabs V4 **Liam**: young, energetic, warm. American. |
| Speaking style | Quick, slightly breathless; voice jumps up on "WHAT?!" |
| Body language | Pushes his glasses up when thinking; covers his eyes with his front legs when scared |
| Movement | Quick six-legged scuttle; a buzzy, slightly wobbly flight |
| Expressions | Smug "I know this", shock, panic, giggle, proud, tender |

## NIMBUS: the cloud (mentor)

| Field | Specification |
|---|---|
| Apparent age | grandfatherly, "very, very old" |
| Pronouns | he/him (as written in the script) |
| Body | Huge, soft, puffy white cumulus cloud with a **flat base** (true cumulus shape); tiny droplets glimmer inside |
| Face | Formed in the fluff: bushy cloud eyebrows, gentle half-closed **soft sky-grey** eyes, broad warm smile |
| Colour change | White → soft grey → slate grey as he fills with big drops (B18–B21) |
| Clothing / accessories | None |
| Palette | White `#FFFFFF` to slate `#8D99AE`, cool blue shadows |
| Personality | Calm, kind, a little silly (grandpa jokes); reassuring |
| Voice | ElevenLabs V4 **Bill**: old, wise, friendly, comforting. American. |
| Speaking style | Slow and warm; chuckles "Ho ho!" |
| Body language | Puffs up when laughing; sags when heavy |
| Movement | Slow billowing drift; a soft rumble when he laughs |
| Expressions | Kind smile, sleepy, strained, proud, tender |

---

## Locations (one people-free reference still each)

| ID | Location | Anchor object | Light (fixed) |
|---|---|---|---|
| L1 | Puddle Park: a puddle on a mossy cobblestone garden path, clover and dandelions | Red watering can | B01: rainy blue-grey; B02–B09: bright morning sun |
| L2 | Picnic table | Tall glass of iced lemonade covered in drops | Late-morning sun |
| L3 | Sky climb above the garden, rooftops and trees below | Sunbeams | Bright, cooling to pale blue higher up |
| L4 | Inside Nimbus: glowing white mist full of sparkling droplets | Droplet sparkles | Soft diffuse glow, greying from B18 |
| L4b | Cloud-top view of the far ocean horizon | Distant sea | Bright |
| L5 | Rain fall: grey sky, rain streaks, green hills below | Rain streaks | Overcast |
| L6 | Hillside stream winding to a pond | Mossy stepping stone | Clearing sky |
| L7 | Garden pond and refilled puddle | Lily pads + red watering can | Golden late afternoon |

## Reference images to generate (after approval)

Per the verified Pixara recipes, character sheets are **not** sent to video models (the video would copy the sheet layout). Each character gets:

1. One **style key** (a small vignette in the look).
2. A **hero portrait** (3:4) and a **clean full-body still** (2:3) per character, plus Pip's vapor and big-drop variants.
3. A **turnaround and expression sheet** per character, for human review only.
4. One people-free still per location (16:9), plus props (lemonade glass, watering can).

Every later still passes the approved hero still first (a star pattern, never a chain), so drift doesn't accumulate.
