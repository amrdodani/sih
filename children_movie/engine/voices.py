"""Record all dialogue with Kokoro (local, free), place it on the 300 s timeline,
and derive per-frame mouth envelopes for lip sync.

Run:  /home/user/movie-venv/bin/python -m engine.voices   (from children_movie/)
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from .common import (BLOCK_SEC, CAST, DELIVERY_SPEED, DIALOGUE_DIR, EDIT_DIR, FPS,
                     KOKORO_MODEL, KOKORO_VOICES, SR, TIMELINE_JSON, Line, parse_screenplay)

LEAD_IN = 0.45          # seconds before the first line of a block
GAP_SAME = 0.28         # gap between consecutive lines of one speaker
GAP_CHANGE = 0.42       # gap when the speaker changes
MAX_END = 9.65          # last speech must end before this point in the block
TARGET_RMS_DB = -20.0


def tts_text(text: str) -> str:
    """Kokoro may spell out ALL-CAPS words as letters ("UP" -> "U P").
    Lower-case them for synthesis; captions keep the screenplay spelling."""
    return re.sub(r"\b[A-Z]{2,}\b", lambda m: m.group(0).lower(), text)


def line_speed(line: Line, extra: float = 1.0) -> float:
    base = CAST[line.speaker]["speed"]
    mult = DELIVERY_SPEED.get(line.delivery, 1.0)
    return float(np.clip(base * mult * extra, 0.8, 1.3))


def synth(kokoro, line: Line, extra_speed: float, out_path: Path) -> float:
    cast = CAST[line.speaker]
    samples, sr = kokoro.create(tts_text(line.text), voice=cast["voice"],
                                speed=line_speed(line, extra_speed), lang="en-us")
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        sf.write(raw, samples, sr)
        ratio = 2 ** (cast["semitones"] / 12.0)
        # rubberband: pitch ratio (formants shift with it); trim edge silence; resample.
        af = (f"rubberband=pitch={ratio:.5f}:transients=smooth,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
              "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,"
              f"aresample={SR}")
        proc = Path(td) / "proc.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af,
                        "-ac", "1", str(proc)], check=True)
        y, _ = sf.read(proc, dtype="float32")
    rms = np.sqrt(np.mean(y ** 2) + 1e-12)
    y = y * (10 ** (TARGET_RMS_DB / 20) / rms)
    peak = np.max(np.abs(y))
    if peak > 0.89:
        y *= 0.89 / peak
    # 8 ms fades to avoid clicks
    n = int(0.008 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    sf.write(out_path, y, SR, subtype="PCM_16")
    return len(y) / SR


def mouth_envelope(path: Path) -> list[float]:
    """Per-frame mouth openness 0..1 from RMS, with fast attack, slower release."""
    y, sr = sf.read(path, dtype="float32")
    hop = sr // FPS
    n = int(np.ceil(len(y) / hop))
    rms = np.array([np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    ref = np.percentile(rms, 90) + 1e-9
    v = np.clip((rms / ref) ** 0.7, 0, 1.15)
    v[rms < 10 ** (-42 / 20)] = 0.0
    out, cur = [], 0.0
    for x in v:
        cur = x if x > cur else cur * 0.55 + x * 0.45
        out.append(round(float(min(cur, 1.0)), 3))
    return out


def mean_f0(path: Path) -> float:
    """Rough median fundamental frequency (autocorrelation over voiced frames)."""
    y, sr = sf.read(path, dtype="float32")
    win = int(0.04 * sr)
    f0s = []
    for i in range(0, len(y) - win, win):
        x = y[i:i + win] - np.mean(y[i:i + win])
        if np.sqrt(np.mean(x ** 2)) < 0.02:
            continue
        ac = np.correlate(x, x, "full")[win - 1:]
        lo, hi = int(sr / 500), int(sr / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]:
            f0s.append(sr / k)
    return float(np.median(f0s)) if f0s else 0.0


def place(block, durations):
    """Return start times (block-relative) for each Line item and the pause spans."""
    cursor, prev, starts, pauses = LEAD_IN, None, [], []
    first = True
    di = 0
    for it in block.items:
        if isinstance(it, tuple) and it[0] == "AT":
            cursor = max(cursor, it[1])
            prev = None
            continue
        if isinstance(it, tuple) and it[0] == "PAUSE":
            pauses.append((cursor, cursor + it[1]))
            cursor += it[1]
            prev = None
            continue
        gap = 0.0 if first else (GAP_SAME if it.speaker == prev else GAP_CHANGE)
        if prev is None and not first:
            gap = 0.0
        start = cursor + gap
        starts.append(start)
        cursor = start + durations[di]
        di += 1
        prev, first = it.speaker, False
    return starts, pauses, cursor


def main():
    from kokoro_onnx import Kokoro
    DIALOGUE_DIR.mkdir(parents=True, exist_ok=True)
    EDIT_DIR.mkdir(parents=True, exist_ok=True)
    kokoro = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    blocks = parse_screenplay()
    timeline = {"fps": FPS, "sr": SR, "block_sec": BLOCK_SEC, "cast": CAST, "blocks": []}
    f0_by_speaker: dict[str, list[float]] = {}
    for b in blocks:
        lines = [it for it in b.items if isinstance(it, Line)]
        extra = 1.0
        for attempt in range(4):
            paths, durs = [], []
            for k, ln in enumerate(lines):
                p = DIALOGUE_DIR / f"{b.bid}_{k:02d}_{ln.speaker}.wav"
                durs.append(synth(kokoro, ln, extra, p))
                paths.append(p)
            starts, pauses, end = place(b, durs)
            if end <= MAX_END:
                break
            extra *= min(1.12, end / MAX_END + 0.02)
        else:
            raise SystemExit(f"{b.bid}: dialogue does not fit in the block (ends {end:.2f}s)")
        entry = {"bid": b.bid, "start": b.start, "speech_end": round(end, 3),
                 "speed_factor": round(extra, 3),
                 "pauses": [[round(a, 3), round(c, 3)] for a, c in pauses], "lines": []}
        for k, (ln, p, s, d) in enumerate(zip(lines, paths, starts, durs)):
            entry["lines"].append({
                "idx": k, "speaker": ln.speaker, "delivery": ln.delivery, "text": ln.text,
                "tts_text": tts_text(ln.text), "start": round(s, 3), "dur": round(d, 3),
                "file": str(p.relative_to(DIALOGUE_DIR.parents[1])), "env": mouth_envelope(p)})
            f0_by_speaker.setdefault(ln.speaker, []).append(mean_f0(p))
        timeline["blocks"].append(entry)
        print(f"{b.bid}: {len(lines)} lines, speech ends {end:5.2f}s, speed x{extra:.2f}, "
              f"pauses {entry['pauses']}")
    timeline["voice_f0_hz"] = {k: round(float(np.median([x for x in v if x > 0])), 1)
                               for k, v in f0_by_speaker.items()}
    TIMELINE_JSON.write_text(json.dumps(timeline, indent=1))
    print("median F0 by speaker (Hz):", timeline["voice_f0_hz"])
    print("total lines:", sum(len(b["lines"]) for b in timeline["blocks"]))


if __name__ == "__main__":
    main()
