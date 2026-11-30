"""Mix dialogue, sound effects, ambience and music into the 300 s master soundtrack.

Run: /home/user/movie-venv/bin/python -m engine.mix
Outputs: generated_audio/stems/*.wav, generated_audio/master_premix.wav,
         generated_audio/master.wav (loudness-normalised), editing/mix_report.json
"""
from __future__ import annotations

import json
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

from .common import AUDIO_DIR, EDIT_DIR, MUSIC_DIR, ROOT, SFX_DIR, SR, Line, load_timeline

TOTAL = 300.0
N = int(TOTAL * SR)
STEMS = AUDIO_DIR / "stems"
VOCAL_DIR = AUDIO_DIR / "vocal_fx"


def mono(x):
    return x.mean(axis=1) if x.ndim == 2 else x


def add(buf, start, clip, gain=1.0):
    i = int(round(start * SR))
    if i >= len(buf) or i + len(clip) <= 0:
        return
    j0 = max(0, -i)
    i = max(i, 0)
    n = min(len(clip) - j0, len(buf) - i)
    buf[i:i + n] += clip[j0:j0 + n] * gain


def vocal_fx():
    """Pip's giggle, Lenny's laugh, droplets' cheer: Kokoro, same voice processing as dialogue."""
    from kokoro_onnx import Kokoro

    from .common import KOKORO_MODEL, KOKORO_VOICES
    from .sfx import VOCALS
    from .voices import synth
    VOCAL_DIR.mkdir(parents=True, exist_ok=True)
    k = None
    out = {}
    for name, (spk, text) in VOCALS.items():
        p = VOCAL_DIR / f"{name}.wav"
        if not p.exists():
            k = k or Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
            synth(k, Line(spk, text, "playful"), 1.0, p)
        y, _ = sf.read(p, dtype="float32")
        out[name] = mono(y)
    return out


def dialogue_stem(tl):
    buf = np.zeros(N, dtype=np.float32)
    spans = []
    for b in tl["blocks"]:
        for ln in b["lines"]:
            y, sr = sf.read(ROOT / ln["file"], dtype="float32")
            assert sr == SR
            st = b["start"] + ln["start"]
            add(buf, st, mono(y))
            spans.append((st, st + len(y) / SR, ln["speaker"], b["bid"]))
    return buf, sorted(spans)


def sfx_stem():
    from .blocks import SFX
    from .sfx import SYNTH, fade
    vocals = vocal_fx()
    fs = {}
    for name in ("drumroll", "tada", "sting"):
        y, _ = sf.read(SFX_DIR / f"fs_{name}.wav", dtype="float32")
        fs[name] = mono(y)
    buf = np.zeros(N, dtype=np.float32)
    amb = np.zeros(N, dtype=np.float32)
    used = set()
    for bid, cues in SFX.items():
        base = (int(bid[1:]) - 1) * 10.0
        for (t, name, prm) in cues:
            gain = prm.get("gain", 1.0)
            dur = prm.get("dur")
            if name in vocals:
                clip = vocals[name] * 0.9
            elif name in fs:
                clip = fs[name]
                if dur:
                    clip = clip[:int(dur * SR)]
                clip = clip / (np.max(np.abs(clip)) + 1e-9) * 0.45
            else:
                fn = SYNTH[name]
                clip = fn(dur=dur) if dur else fn()
                clip = np.asarray(clip, dtype=np.float32).copy()
                if prm.get("fade"):
                    n = min(len(clip), int(prm["fade"] * SR))
                    clip[-n:] *= np.linspace(1, 0, n)
            target = amb if name.endswith("_amb") or name in ("wind_hush",) else buf
            add(target, base + t, clip, gain)
            used.add(name)
    return buf, amb, sorted(used)


def music_stem():
    y, sr = sf.read(MUSIC_DIR / "score.wav", dtype="float32")
    assert sr == SR
    y = y[:N]
    if len(y) < N:
        y = np.pad(y, ((0, N - len(y)), (0, 0)))
    n = int(2.5 * SR)
    y[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    return y


def duck_curve(dlg, depth=0.62):
    env = np.abs(dlg)
    env = signal.sosfilt(signal.butter(2, 8, "lowpass", fs=SR, output="sos"), env)
    act = np.clip(env / 0.015, 0, 1)
    # attack 60 ms, release 450 ms (one-pole follower at 1 kHz control rate)
    hop = SR // 1000
    ctrl = act[::hop]
    out = np.zeros_like(ctrl)
    a_up, a_dn = np.exp(-1 / 60), np.exp(-1 / 450)
    cur = 0.0
    for i, v in enumerate(ctrl):
        a = a_up if v > cur else a_dn
        cur = a * cur + (1 - a) * v
        out[i] = cur
    g = 1 - depth * np.interp(np.arange(len(dlg)), np.arange(len(out)) * hop, out)
    return g.astype(np.float32)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


def main():
    STEMS.mkdir(parents=True, exist_ok=True)
    tl = load_timeline()
    dlg, spans = dialogue_stem(tl)
    fx, amb, used = sfx_stem()
    mus = music_stem()

    # overlap check: no two dialogue lines may overlap
    overlaps = [(a, b) for a, b in zip(spans, spans[1:]) if b[0] < a[1] - 1e-3]

    # level balance
    speech_mask = np.zeros(N, bool)
    for s, e, *_ in spans:
        speech_mask[int(s * SR):int(e * SR)] = True
    dlg_rms = rms_db(dlg[speech_mask])
    mus_target = dlg_rms - 9.0           # music bed ~9 dB under speech before ducking
    mus_gain = 10 ** ((mus_target - rms_db(mus)) / 20)
    amb_gain = 10 ** ((dlg_rms - 20.0 - rms_db(amb[amb != 0])) / 20) if np.any(amb) else 1.0
    fx_gain = 0.85
    duck = duck_curve(dlg)

    music = mus * mus_gain * duck[:, None]
    center = dlg + fx * fx_gain + amb * amb_gain
    mix = music + center[:, None]
    peak = np.max(np.abs(mix))
    if peak > 0.98:
        mix *= 0.98 / peak

    for name, data in (("dialogue", dlg), ("sfx", fx * fx_gain), ("ambience", amb * amb_gain),
                       ("music_ducked", music)):
        sf.write(STEMS / f"{name}.wav", data, SR, subtype="FLOAT")
    pre = AUDIO_DIR / "master_premix.wav"
    sf.write(pre, mix, SR, subtype="FLOAT")

    # two-pass loudness normalisation to -16 LUFS integrated, -1 dBTP
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af",
                         "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True)
    meas = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S).group(0))
    out = AUDIO_DIR / "master.wav"
    af = ("loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:"
          "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true,"
          "aresample=48000").format(**meas)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", af, "-ar", "48000",
                    "-c:a", "pcm_s24le", str(out)], check=True)

    # per-block report
    y, _ = sf.read(out, dtype="float32")
    per_block = []
    for b in range(30):
        segm = y[b * 10 * SR:(b + 1) * 10 * SR]
        per_block.append(round(float(rms_db(segm)), 1))
    report = {"dialogue_rms_db": round(float(dlg_rms), 1), "music_gain": round(float(mus_gain), 3),
              "ambience_gain": round(float(amb_gain), 3), "duck_depth_db": round(20 * np.log10(1 - 0.62), 1),
              "loudnorm_first_pass": meas, "dialogue_overlaps": overlaps, "lines": len(spans),
              "sfx_used": used, "block_rms_db": per_block, "duration_s": round(len(y) / SR, 3)}
    (EDIT_DIR / "mix_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "loudnorm_first_pass"}, indent=1))


if __name__ == "__main__":
    main()
