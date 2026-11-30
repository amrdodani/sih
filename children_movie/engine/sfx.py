"""Procedural sound effects and ambiences (NumPy/SciPy), plus a few Kokoro vocal reactions.

Every generator returns a mono float32 array at SR. Everything here is synthesized in
this project, so there are no third-party sample licences to track.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

from .common import CAST, SR

RNG = np.random.default_rng(1234)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_ad(n, attack=0.005, decay=0.2):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / max(decay, 1e-4))


def fade(x, fi=0.01, fo=0.05):
    n_in, n_out = int(fi * SR), int(fo * SR)
    if n_in:
        x[:n_in] *= np.linspace(0, 1, n_in)
    if n_out:
        x[-n_out:] *= np.linspace(1, 0, n_out)
    return x


def noise(dur, color="white", seed=None):
    r = np.random.default_rng(seed) if seed is not None else RNG
    n = int(dur * SR)
    w = r.standard_normal(n)
    if color == "pink":
        b, a = [0.049922035, -0.095993537, 0.050612699, -0.004408786], [1, -2.494956002, 2.017265875, -0.522189400]
        w = signal.lfilter(b, a, w) * 4
    elif color == "brown":
        w = np.cumsum(w)
        w = signal.sosfilt(signal.butter(1, 20, "hp", fs=SR, output="sos"), w) * 0.02
    return w.astype(np.float32)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "highpass", fs=SR, output="sos"), x)


def sweep(f0, f1, dur, curve="exp", wave="sine"):
    t = t_axis(dur)
    if curve == "exp":
        f = f0 * (f1 / f0) ** (t / dur)
    else:
        f = f0 + (f1 - f0) * t / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    if wave == "saw":
        return signal.sawtooth(ph)
    if wave == "square":
        return np.sign(np.sin(ph)) * 0.6
    return np.sin(ph)


def bell(freq, dur=1.0, partials=((1, 1), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)), decay=0.5):
    t = t_axis(dur)
    x = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t / (decay / m ** 0.5)) for m, a in partials)
    return x * env_ad(len(t), 0.002, dur)


def mixs(*xs):
    """Sum arrays of different lengths (zero-padded)."""
    n = max(len(x) for x in xs)
    out = np.zeros(n, dtype=np.float32)
    for x in xs:
        out[:len(x)] += x
    return out


def norm(x, peak=0.5):
    m = np.max(np.abs(x)) + 1e-9
    return (x / m * peak).astype(np.float32)


def place(dur, events):
    """Mix (start_sec, clip) events into a buffer of length dur."""
    out = np.zeros(int(dur * SR), dtype=np.float32)
    for st, clip in events:
        i = int(st * SR)
        if i >= len(out):
            continue
        n = min(len(clip), len(out) - i)
        out[i:i + n] += clip[:n]
    return out


# ---------------------------------------------------------------- one-shots
def plunk(**_):
    x = sweep(320, 110, 0.35) * env_ad(int(0.35 * SR), 0.002, 0.12)
    x += bp(noise(0.35), 400, 3000) * env_ad(int(0.35 * SR), 0.001, 0.05) * 0.6
    return norm(x, 0.7)


def splash(**_):
    n = noise(0.8)
    x = bp(n, 500, 7000) * env_ad(len(n), 0.003, 0.18)
    drops = [(RNG.uniform(0.05, 0.6), drip_raw(RNG.uniform(900, 2200)) * RNG.uniform(0.2, 0.5)) for _ in range(10)]
    x = x + place(0.8, drops)
    return norm(x, 0.6)


def drip_raw(f=1000):
    d = 0.09
    return sweep(f, f * 1.9, d) * env_ad(int(d * SR), 0.001, 0.03)


def drip(**_):
    return norm(drip_raw(900), 0.45)


def plip(**_):
    """A raindrop landing in a stream."""
    return norm(mixs(drip_raw(700), 0.4 * bp(noise(0.15), 600, 3000) * env_ad(int(0.15 * SR), 0.001, 0.04)), 0.45)


def plink(**_):
    return norm(mixs(drip_raw(RNG.uniform(1500, 2100)), 0.3 * bell(3400, 0.25, decay=0.08)), 0.35)


def ripple(**_):
    n = noise(0.9)
    return norm(lp(n, 900) * np.sin(np.linspace(0, np.pi, len(n))) ** 2, 0.25)


def pop(**_):
    d = 0.08
    x = sweep(900, 260, d) * env_ad(int(d * SR), 0.001, 0.03)
    x[:60] += np.linspace(0.8, 0, 60)
    return norm(x, 0.45)


def pops(dur=3.0, **_):
    ev = [(RNG.uniform(0, dur - 0.1), pop() * RNG.uniform(0.3, 0.8)) for _ in range(int(dur * 4))]
    return place(dur, ev)


def boing(**_):
    d = 0.55
    t = t_axis(d)
    f = 180 + 260 * (1 - np.exp(-t * 9)) + 40 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.003, 0.25)
    return norm(x, 0.45)


def fwip(**_):
    d = 0.3
    n = noise(d)
    out = np.zeros_like(n)
    for k, (lo, hi) in enumerate(((800, 1600), (1600, 3200), (3200, 6400))):
        seg_ = bp(n, lo, hi) * np.clip(np.sin(np.linspace(0, np.pi, len(n)) * 1.0 + k * 0.0), 0, 1)
        w = np.exp(-((np.linspace(0, 1, len(n)) - (0.2 + k * 0.3)) ** 2) / 0.02)
        out += seg_ * w
    return norm(out + 0.2 * sweep(1200, 4000, d) * env_ad(len(n), 0.01, 0.1), 0.3)


def sparkle(**_):
    d = 0.9
    ev = [(RNG.uniform(0, 0.5), bell(RNG.uniform(3000, 7000), 0.4, decay=0.15) * RNG.uniform(0.3, 1)) for _ in range(8)]
    return norm(place(d, ev), 0.25)


def twinkles(dur=2.0, **_):
    ev = [(RNG.uniform(0, dur - 0.4), bell(RNG.uniform(3000, 7000), 0.4, decay=0.12) * RNG.uniform(0.2, 0.7))
          for _ in range(int(dur * 6))]
    return norm(place(dur, ev), 0.2)


def shimmer_up(dur=2.0, **_):
    t = t_axis(dur)
    ev = []
    for k in range(int(dur * 10)):
        st = k / 10
        f = 1500 * 2 ** (2.2 * st / dur) * RNG.uniform(0.95, 1.05)
        ev.append((st, bell(f, 0.35, decay=0.1) * 0.5))
    air = hp(noise(dur), 3000) * 0.05 * np.sin(np.pi * t / dur)
    return norm(place(dur, ev) + air, 0.22)


def whoosh(d=0.8, f0=300, f1=3000, peak=0.35):
    n = noise(d)
    out = np.zeros_like(n)
    steps = 12
    L = len(n) // steps
    for k in range(steps):
        fc = f0 * (f1 / f0) ** (k / steps)
        seg_ = bp(n, fc * 0.7, min(fc * 1.4, SR / 2 - 100))
        out[k * L:(k + 1) * L] = seg_[k * L:(k + 1) * L]
    out *= np.sin(np.linspace(0, np.pi, len(n))) ** 1.5
    return norm(lp(out, 8000), peak)


def whoosh_up(**_):
    return whoosh(0.9, 300, 3500, 0.32)


def whoosh_soft(**_):
    return whoosh(1.4, 150, 900, 0.25)


def swish(**_):
    return whoosh(0.28, 900, 4000, 0.3)


def fall_whistle(dur=2.2, **_):
    t = t_axis(dur)
    f = 1700 * (0.55 ** (t / max(dur, 0.1))) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    x += lp(noise(dur), 1200) * 0.4
    return fade(norm(x, 0.18), 0.3, 0.3)


def warm_hum(dur=4.0, **_):
    t = t_axis(dur)
    x = sum(np.sin(2 * np.pi * f * t) for f in (261.6, 329.6, 392.0, 523.3)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t))
    return fade(norm(lp(x, 2000), 0.12), 0.8, 1.0)


def fizz(**_):
    d = 0.7
    n = noise(d)
    crackle = (RNG.random(len(n)) > 0.996).astype(np.float32) * RNG.uniform(-1, 1, len(n))
    return norm(hp(crackle + 0.05 * n, 2500) * env_ad(len(n), 0.05, 0.4), 0.25)


def shake(**_):
    d = 0.55
    t = t_axis(d)
    x = signal.sawtooth(2 * np.pi * 34 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t))
    x = lp(x, 900) + bp(noise(d), 300, 1500) * 0.3
    return norm(x * np.sin(np.pi * t / d), 0.35)


def tap_raw(f=2200):
    d = 0.05
    return bp(noise(d), f * 0.7, f * 1.4) * env_ad(int(d * SR), 0.0005, 0.01)


def tap(**_):
    return norm(tap_raw(1800), 0.4)


def steps(dur=1.3, **_):
    ev = [(k * 0.17, tap_raw(2400 + 300 * (k % 2)) * 0.6) for k in range(int(dur / 0.17))]
    return norm(place(dur, ev), 0.3)


def click(**_):
    return norm(tap_raw(3000) + tap_raw(1200), 0.4)


def glint(**_):
    return norm(mixs(bell(4200, 0.6, decay=0.25), 0.5 * bell(6300, 0.5, decay=0.15)), 0.25)


def slurp(**_):
    d = 1.1
    t = t_axis(d)
    n = noise(d)
    out = np.zeros_like(n)
    for k in range(10):
        fc = 700 + 1800 * k / 10
        sl = slice(k * len(n) // 10, (k + 1) * len(n) // 10)
        out[sl] = bp(n, fc * 0.8, fc * 1.3)[sl]
    gate = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t))
    return norm(out * gate * np.sin(np.pi * t / d), 0.35)


def cricket(dur=2.0, **_):
    t = t_axis(dur)
    chirp = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 30 * t) > 0) * ((t % 0.9) < 0.25)
    return norm(chirp, 0.1)


def woodblock(f):
    d = 0.12
    t = t_axis(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.6 * t)) * env_ad(len(t), 0.0005, 0.03)


def ticktock(dur=4.0, **_):
    ev = [(k * 0.5, woodblock(1300 if k % 2 == 0 else 950)) for k in range(int(dur / 0.5))]
    return norm(place(dur, ev), 0.35)


def hmm(**_):
    return norm(place(1.2, [(0, bell(659, 0.8, decay=0.4)), (0.35, bell(784, 0.8, decay=0.4))]), 0.25)


def buzz(dur=3.0, **_):
    t = t_axis(dur)
    x = signal.sawtooth(2 * np.pi * 190 * t + 0.3 * np.sin(2 * np.pi * 3 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 32 * t))
    return fade(norm(bp(x, 150, 1800), 0.08), 0.2, 0.3)


def clink(**_):
    d = 0.7
    t = t_axis(d)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dd) for f, a, dd in
            ((2630, 1, 0.25), (4110, 0.6, 0.18), (5320, 0.4, 0.12), (7400, 0.2, 0.08)))
    return norm(x * env_ad(len(t), 0.0005, 0.7), 0.3)


def drip_roll(**_):
    d = 1.6
    x = sweep(1400, 700, d) * 0.15 * np.sin(np.linspace(0, np.pi, int(d * SR)))
    return norm(place(d, [(0, x), (1.45, drip_raw(800))]), 0.3)


def ding(**_):
    return norm(bell(1760, 1.2, decay=0.5), 0.35)


def chime(**_):
    return norm(place(1.6, [(0, bell(1047, 1.0)), (0.15, bell(1319, 1.0)), (0.3, bell(1568, 1.2))]), 0.35)


def rumble(**_):
    d = 1.3
    t = t_axis(d)
    x = np.sin(2 * np.pi * (62 + 6 * np.sin(2 * np.pi * 0.7 * t)) * t) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 2.4 * t)))
    x += lp(noise(d, "brown"), 200) * 0.5
    return norm(x * np.sin(np.pi * t / d), 0.5)


def thunder(**_):
    d = 3.5
    t = t_axis(d)
    x = lp(noise(d, "brown"), 300) * (np.exp(-t / 1.2) * (1 - np.exp(-t * 20)))
    x += lp(noise(d), 600) * np.exp(-t / 0.3) * 0.3
    return norm(x, 0.55)


def gulp(**_):
    d = 0.18
    return norm(sweep(520, 170, d) * env_ad(int(d * SR), 0.005, 0.07), 0.4)


def bloop(**_):
    d = 0.22
    return norm(sweep(380, 950, d) * env_ad(int(d * SR), 0.004, 0.08), 0.4)


def bloop_big(**_):
    d = 0.4
    return norm(sweep(180, 520, d) * env_ad(int(d * SR), 0.006, 0.15), 0.5)


def wobble(dur=1.6, **_):
    t = t_axis(dur)
    x = np.sin(2 * np.pi * 110 * t + 2 * np.sin(2 * np.pi * 6 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t))
    return fade(norm(lp(x, 600), 0.3), 0.05, 0.3)


def heartbeat(**_):
    def thump(f=55):
        d = 0.18
        return np.sin(2 * np.pi * f * t_axis(d)) * env_ad(int(d * SR), 0.004, 0.06)
    return norm(place(0.6, [(0, thump(55)), (0.24, thump(48) * 0.7)]), 0.55)


def squish(**_):
    d = 0.35
    x = bp(noise(d), 250, 900) * env_ad(int(d * SR), 0.01, 0.12) + 0.4 * sweep(300, 180, d) * env_ad(int(d * SR), 0.01, 0.1)
    return norm(x, 0.35)


def squeak(dur=1.4, **_):
    t = t_axis(dur)
    f = 950 + 250 * np.sin(2 * np.pi * 1.3 * t) + 30 * np.sin(2 * np.pi * 25 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return fade(norm(x, 0.08), 0.1, 0.2)


def swirl(dur=2.6, **_):
    t = t_axis(dur)
    n = noise(dur)
    out = np.zeros_like(n)
    L = int(0.05 * SR)
    for k in range(0, len(n), L):
        fc = 900 + 600 * np.sin(2 * np.pi * 1.2 * k / SR)
        out[k:k + L] = bp(n[k:k + 2 * L], fc * 0.7, fc * 1.4)[:len(out[k:k + L])]
    return fade(norm(out * np.sin(np.pi * t / dur), 0.18), 0.1, 0.3)


def roar(**_):
    d = 1.3
    t = t_axis(d)
    f = 95 + 25 * np.sin(2 * np.pi * 1.1 * t) + 6 * np.sin(2 * np.pi * 7 * t)
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR)
    x = bp(x, 200, 1400) + 0.3 * bp(noise(d), 400, 1200)
    return norm(x * np.sin(np.pi * t / d) ** 0.7, 0.35)


def gasp(**_):
    d = 0.35
    t = t_axis(d)
    x = bp(noise(d), 900, 2600) * np.sin(np.pi * t / d) ** 2
    return norm(x, 0.25)


# ---------------------------------------------------------------- ambiences
def rain_amb(dur=10, **_):
    x = lp(noise(dur, "pink"), 7000) * 0.5
    ev = [(RNG.uniform(0, dur), drip_raw(RNG.uniform(1500, 4500)) * RNG.uniform(0.05, 0.25)) for _ in range(int(dur * 25))]
    return fade(norm(x + place(dur, ev), 0.22), 0.3, 0.3)


def birds_amb(dur=10, **_):
    air = lp(noise(dur, "pink"), 3000) * 0.04
    ev = []
    st = RNG.uniform(0.1, 0.8)
    while st < dur - 0.5:
        f0 = RNG.uniform(2800, 4600)
        syll = [(st + k * 0.11, sweep(f0, f0 * RNG.uniform(1.2, 1.6), 0.07) * env_ad(int(0.07 * SR), 0.005, 0.03))
                for k in range(RNG.integers(2, 6))]
        ev += syll
        st += RNG.uniform(0.9, 2.2)
    return fade(norm(place(dur, ev) * 0.3 + air, 0.12), 0.3, 0.3)


def wind_amb(dur=10, **_):
    t = t_axis(dur)
    x = bp(noise(dur, "pink"), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 1))
    return fade(norm(x, 0.14), 0.5, 0.5)


def wind_hush(dur=10, **_):
    return wind_amb(dur) * 0.6


def cloud_amb(dur=10, **_):
    t = t_axis(dur)
    x = lp(noise(dur, "pink"), 1200) * 0.5 + hp(noise(dur), 6000) * 0.05
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)
    return fade(norm(x, 0.09), 0.5, 0.5)


def ocean_amb(dur=10, **_):
    t = t_axis(dur)
    sw = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 4.5)) ** 2
    x = lp(noise(dur, "pink"), 2500) * sw
    return fade(norm(x, 0.16), 0.5, 0.5)


def stream_amb(dur=10, **_):
    t = t_axis(dur)
    x = bp(noise(dur), 900, 5000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * t + np.sin(2 * np.pi * 1.3 * t))))
    ev = [(RNG.uniform(0, dur), sweep(RNG.uniform(500, 1400), RNG.uniform(900, 2200), 0.05) *
           env_ad(int(0.05 * SR), 0.003, 0.02) * RNG.uniform(0.1, 0.4)) for _ in range(int(dur * 14))]
    return fade(norm(x * 0.4 + place(dur, ev), 0.15), 0.4, 0.4)


def trickle(dur=5.0, **_):
    return stream_amb(dur) * 0.8


SYNTH = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_") and k not in (
    "t_axis", "env_ad", "fade", "noise", "mixs", "bp", "lp", "hp", "sweep", "bell", "norm", "place", "drip_raw",
    "tap_raw", "woodblock", "whoosh", "signal")}

# ---------------------------------------------------------------- musical one-shots via FluidSynth
FS_SFX = {
    "drumroll": "drumroll", "tada": "tada", "sting": "sting",
}

# ---------------------------------------------------------------- vocal reactions via Kokoro
VOCALS = {
    "pip_giggle": ("PIP", "Hee hee hee!"),
    "lenny_laugh": ("LENNY", "Ha ha ha!"),
    "cheer": ("PIP", "Yay! Wheee!"),
}
