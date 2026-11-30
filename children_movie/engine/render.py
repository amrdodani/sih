"""Scene model, frame renderer and block video encoder.

A block function returns a Scene for block-time t (0..10 s). The renderer adds
automatic blinking and voice-driven mouth movement from the dialogue timeline.
"""
from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import skia

from .characters import DRAW
from .common import FPS, FRAMES_PER_BLOCK, H, W, clamp, load_timeline
from .gfx import Cam, finish, world
from .world import FOREGROUNDS, LOCATIONS

SPEAKER_OF = {"pip": "PIP", "lenny": "LENNY", "nimbus": "NIMBUS"}


@dataclass
class Scene:
    loc: str
    P: dict
    cam: Cam
    actors: list = field(default_factory=list)      # (kind, state) ; state may hold 'p' parallax
    fx_back: list = field(default_factory=list)     # fn(cv, t) in world space, behind actors
    fx_front: list = field(default_factory=list)    # fn(cv, t) in world space, in front
    screen: list = field(default_factory=list)      # fn(cv, t) in screen space
    grade: dict = field(default_factory=dict)


class Voices:
    """Mouth values from the recorded dialogue timeline."""

    def __init__(self, timeline=None):
        self.tl = timeline or load_timeline()
        self.by_block = {b["bid"]: b for b in self.tl["blocks"]}

    def mouth(self, bid: str, speaker: str, tb: float) -> float:
        b = self.by_block[bid]
        for ln in b["lines"]:
            if ln["speaker"] == speaker and ln["start"] <= tb < ln["start"] + ln["dur"]:
                i = int((tb - ln["start"]) * FPS)
                env = ln["env"]
                return env[min(i, len(env) - 1)]
        return 0.0

    def speaking(self, bid: str, speaker: str, tb: float, pad=0.15) -> bool:
        for ln in self.by_block[bid]["lines"]:
            if ln["speaker"] == speaker and ln["start"] - pad <= tb < ln["start"] + ln["dur"] + pad:
                return True
        return False

    def lines(self, bid):
        return self.by_block[bid]["lines"]


def auto_blink(name: str, tg: float) -> float:
    """Deterministic blinks every ~2.5-4.5 s, 0.16 s long."""
    seed = {"pip": 0.37, "lenny": 0.71, "nimbus": 0.13}.get(name, 0.5)
    period = 3.3 + seed
    ph = (tg + seed * 10) % period
    if ph < 0.16:
        return math.sin(math.pi * ph / 0.16)
    return 0.0


def draw_scene(cv, sc: Scene, bid: str, tb: float, tg: float, frame: int, voices: Voices | None):
    LOCATIONS[sc.loc](cv, sc.cam, tg, sc.P, frame)
    for fn in sc.fx_back:
        with world(cv, sc.cam, 1.0, dof=False):
            fn(cv, tg)
    for kind, st in sc.actors:
        st = dict(st)
        spk = SPEAKER_OF.get(kind)
        if voices is not None and spk and "mouth" not in st:
            m = voices.mouth(bid, spk, tb)
            st["mouth"] = m
            if m > 0.05:
                st["mouth_o"] = st.get("mouth_o", 0.0) + 0.35 * (0.5 + 0.5 * math.sin(tg * 13)) * m
                st["sq"] = st.get("sq", 1.0) * (1 + 0.025 * m)
        if "blink" not in st:
            st["blink"] = auto_blink(kind, tg)
        p = st.pop("p", 1.0)
        blur = st.pop("blur", 0.0)
        nodof = st.pop("nodof", False)
        with world(cv, sc.cam, p, dof=(p < 1.0 and not nodof), extra_blur=blur):
            DRAW[kind](cv, st, tg)
    for fn in sc.fx_front:
        with world(cv, sc.cam, 1.0, dof=False):
            fn(cv, tg)
    if sc.loc in FOREGROUNDS:
        FOREGROUNDS[sc.loc](cv, sc.cam, tg, sc.P, frame)
    for fn in sc.screen:
        fn(cv, tg)
    g = sc.grade
    finish(cv, frame, tint=g.get("tint"), tint_a=g.get("tint_a", 0.0), vignette=g.get("vignette", 0.32),
           grain=g.get("grain", False))
    fade = g.get("fade", 0.0)
    if fade > 0:
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=skia.ColorSetARGB(int(255 * clamp(fade)), 0, 0, 0)))


def render_still(scene_fn, bid, tb, path, voices=None):
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    idx = int(bid[1:]) - 1
    tg = idx * 10 + tb
    draw_scene(cv, scene_fn(tb), bid, tb, tg, int(tg * FPS), voices)
    surf.makeImageSnapshot().save(str(path), skia.kPNG)


def render_block(bid: str, scene_fn, out: Path, voices: Voices, frames=None, crf=17):
    """Render all frames of one block to an H.264 MP4 (no audio)."""
    idx = int(bid[1:]) - 1
    n = frames or FRAMES_PER_BLOCK
    surf = skia.Surface(W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-colorspace", "bt709", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        tb = f / FPS
        tg = idx * 10 + tb
        cv = surf.getCanvas()
        cv.clear(skia.ColorBLACK)
        draw_scene(cv, scene_fn(tb), bid, tb, tg, idx * FRAMES_PER_BLOCK + f, voices)
        proc.stdin.write(surf.makeImageSnapshot().tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {bid}")
    return out
