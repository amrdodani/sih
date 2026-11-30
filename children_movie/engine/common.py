"""Shared constants, paths, easing helpers and the screenplay parser.

The screenplay markdown is the single source of truth for dialogue. This module
parses it into blocks of spoken items; a small override table adds timed pauses
for the interactive moments (the child's thinking and answering gaps).
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # children_movie/
SCREENPLAY = ROOT / "screenplay" / "screenplay_v1.md"
AUDIO_DIR = ROOT / "generated_audio"
DIALOGUE_DIR = AUDIO_DIR / "dialogue"
SFX_DIR = ROOT / "sound_effects"
MUSIC_DIR = ROOT / "music"
SCENES_DIR = ROOT / "scenes"
EDIT_DIR = ROOT / "editing"
SUBS_DIR = ROOT / "subtitles"
QC_DIR = ROOT / "quality_control"
FINAL_DIR = ROOT / "final_movie"
REFS_DIR = ROOT / "characters" / "references"
TIMELINE_JSON = EDIT_DIR / "timeline.json"

KOKORO_MODEL = Path("/home/user/movie-models/kokoro/kokoro-v1.0.onnx")
KOKORO_VOICES = Path("/home/user/movie-models/kokoro/voices-v1.0.bin")
SOUNDFONT = Path("/usr/share/sounds/sf2/FluidR3_GM.sf2")

FPS = 24
W, H = 1920, 1080
BLOCK_SEC = 10.0
N_BLOCKS = 30
FRAMES_PER_BLOCK = int(FPS * BLOCK_SEC)
SR = 48000                                           # master audio sample rate

# Voice cast (Kokoro v1.0 voices). Pitch in semitones via rubberband (formants
# shift with pitch, giving smaller/bigger-sounding characters).
CAST = {
    "PIP":    {"voice": "af_heart",   "speed": 1.03, "semitones": 2.5},
    "LENNY":  {"voice": "am_puck",    "speed": 1.04, "semitones": 3.0},
    "NIMBUS": {"voice": "am_michael", "speed": 0.90, "semitones": -2.0},
}

# Delivery words from the screenplay mapped to a speed multiplier.
DELIVERY_SPEED = {
    "gleeful": 1.06, "excited": 1.06, "thrilled": 1.06, "joyful": 1.05,
    "cheering": 1.05, "frantic": 1.08, "panicked": 1.08, "yelping": 1.08,
    "alarmed": 1.05, "game-show bright": 1.04, "playful": 1.02,
    "scared, quiet": 0.92, "tender": 0.93, "dreamy": 0.94, "doubtful": 0.96,
    "whispering, excited": 1.0, "strained, funny": 0.97,
}

# Interactive pauses and split lines. Each item: (speaker, text) or ("PAUSE", seconds).
# Items may carry a minimum start time inside the block via ("AT", seconds).
OVERRIDES: dict[str, list] = {
    "B01": [("PIP", "Wheeeee! Cannonball!"), ("AT", 5.6),
            ("LENNY", "Hey! I just dried my spots!")],
    "B05": [("PIP", "What do YOU think happened to our puddle? Think hard!"), ("PAUSE", 4.0)],
    "B11": [("LENNY", "Technically, it's leaking."),
            ("PIP", "Nope! Those drops came from the air!"),
            ("PIP", "Who's right? You decide!"), ("PAUSE", 3.0)],
    "B17": [("PIP", "When droplets bump, we join together and get bigger!"),
            ("PIP", "Can you spot the biggest droplet?"), ("PAUSE", 3.0)],
    "B23": [("AT", 1.4), ("PIP", "Boing! Wheee! A leaf slide!")],
    "B28": [("PIP", "Quiz time! When the sun warms water, where does it go?"), ("PAUSE", 2.2),
            ("LENNY", "UP! Evaporation!")],
    "B29": [("LENNY", "When vapor cools, it makes..."), ("PAUSE", 1.8),
            ("LENNY", "clouds!"), ("LENNY", "And heavy drops fall as...?"), ("PAUSE", 1.8),
            ("PIP", "Rain!")],
}


@dataclass
class Line:
    speaker: str
    text: str
    delivery: str = ""


@dataclass
class Block:
    bid: str
    index: int            # 0-based
    start: float          # global seconds
    heading: str
    items: list = field(default_factory=list)   # Line | ("PAUSE", s) | ("AT", s)


def parse_screenplay(path: Path = SCREENPLAY) -> list[Block]:
    text = path.read_text()
    chunks = [c for c in re.split(r"^### ", text, flags=re.M)[1:] if c.startswith("B")]
    blocks = []
    for i, chunk in enumerate(chunks):
        head = chunk.splitlines()[0]
        bid = head.split(" ")[0]
        lines = []
        for sp, deliv, txt in re.findall(
                r'^- (PIP|LENNY|NIMBUS)(?: \(([^)]*)\))?: "(.+)"$', chunk, flags=re.M):
            lines.append(Line(sp, txt, deliv or ""))
        items: list = lines
        if bid in OVERRIDES:
            # keep delivery words from the screenplay for the same speaker order
            deliv_by_speaker = {}
            for ln in lines:
                deliv_by_speaker.setdefault(ln.speaker, ln.delivery)
            items = []
            for it in OVERRIDES[bid]:
                if it[0] in ("PAUSE", "AT"):
                    items.append(it)
                else:
                    items.append(Line(it[0], it[1], deliv_by_speaker.get(it[0], "")))
        blocks.append(Block(bid, i, i * BLOCK_SEC, head, items))
    assert len(blocks) == N_BLOCKS, f"expected {N_BLOCKS} blocks, got {len(blocks)}"
    return blocks


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_in_out(t):
    t = clamp(t)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def seg(t, a, b):
    """Normalised progress of t through [a, b]."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def load_timeline() -> dict:
    return json.loads(TIMELINE_JSON.read_text())
