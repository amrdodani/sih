"""Original score, composed procedurally: 96 BPM, 4 bars per 10 s block, 120 bars = 300 s.

Rendered with FluidSynth + FluidR3_GM (MIT). Run: python -m engine.music
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import mido

from .common import MUSIC_DIR, SFX_DIR, SOUNDFONT, SR

BPM = 96
TPB = 480
BEATS_PER_BLOCK = 16

# GM programs (0-based)
PIANO, CELESTA, GLOCK, VIBES, MARIMBA, XYLO, NYLON, PIZZ, TREM, STRINGS, HARP = 0, 8, 9, 11, 12, 13, 24, 45, 44, 48, 46
TUBA, BRASS, HORN, CLARINET, BASSOON, FLUTE, OBOE, ABASS, WARMPAD = 58, 61, 60, 71, 70, 73, 68, 32, 89

CHORDS = {
    "C": (48, (0, 4, 7)), "F": (53, (0, 4, 7)), "G": (55, (0, 4, 7)), "Am": (57, (0, 3, 7)),
    "Dm": (50, (0, 3, 7)), "Em": (52, (0, 3, 7)), "E": (52, (0, 4, 7)), "Bb": (46, (0, 4, 7)),
    "Fmaj7": (53, (0, 4, 7, 11)), "Em7": (52, (0, 3, 7, 10)), "Dm7": (50, (0, 3, 7, 10)),
    "G7": (55, (0, 4, 7, 10)),
}

THEME = [(67, 0, .5), (72, .5, .5), (76, 1, 1), (74, 2, .5), (76, 2.5, .5), (79, 3, 1),
         (81, 4, 1), (79, 5, .5), (77, 5.5, .5), (76, 6, 1), (72, 7, 1),
         (76, 8, .5), (77, 8.5, .5), (76, 9, .5), (72, 9.5, .5), (69, 10, 1), (72, 11, 1),
         (74, 12, 1.5), (76, 13.5, .5), (74, 14, 1), (67, 15, 1)]
THEME_END = [(72, 0, .5), (74, .5, .5), (76, 1, 1), (77, 2, 1), (74, 3, 1),
             (74, 4, .5), (76, 4.5, .5), (77, 5, 1), (79, 6, 1), (71, 7, 1),
             (72, 8, 2), (76, 10, 1), (79, 11, 1), (84, 12, 4)]

# block -> (cue name, progression)
CUES = {
    "B01": ("intro", ["C", "C", "F", "G"]), "B02": ("theme_soft", ["C", "F", "Am", "G"]),
    "B03": ("mystery", ["Am", "F", "Dm", "E"]), "B04": ("mystery", ["Am", "F", "Dm", "E"]),
    "B05": ("thinking", ["Am", "Am", "Dm", "E"]), "B06": ("wonder", ["C", "Em", "F", "G"]),
    "B07": ("wonder_swell", ["C", "Em", "F", "G"]), "B08": ("comic", ["C", "C", "G", "C"]),
    "B09": ("adventure", ["C", "G", "Am", "F"]), "B10": ("playful_mystery", ["Am", "F", "Dm", "E"]),
    "B11": ("suspense", ["Dm", "Dm", "E", "E"]), "B12": ("answer", ["F", "G", "C", "C"]),
    "B13": ("airy", ["F", "C", "G", "Am"]), "B14": ("cloud", ["Fmaj7", "Em7", "Dm7", "G7"]),
    "B15": ("cloud", ["Fmaj7", "Em7", "Dm7", "G7"]), "B16": ("cloud_curious", ["Fmaj7", "Em7", "Dm7", "G7"]),
    "B17": ("counting", ["C", "F", "G", "C"]), "B18": ("comic_tuba", ["C", "G", "C", "G"]),
    "B19": ("comic_low", ["Am", "Am", "E", "E"]), "B20": ("emotional", ["F", "C", "Dm", "Bb"]),
    "B21": ("emotional_strings", ["F", "Dm", "Bb", "C"]), "B22": ("joyful", ["C", "G", "F", "G"]),
    "B23": ("joyful", ["C", "G", "F", "G"]), "B24": ("theme_build", ["C", "F", "Am", "G"]),
    "B25": ("swell", ["F", "G", "Am", "G"]), "B26": ("triumphant", ["C", "F", "G", "C"]),
    "B27": ("comic_light", ["C", "F", "C", "G"]), "B28": ("quiz", ["C", "Am", "F", "G"]),
    "B29": ("quiz", ["C", "Am", "F", "G"]), "B30": ("finale", ["F", "G", "C", "C"]),
}

CH_MEL, CH_ARP, CH_BASS, CH_PAD, CH_DRUM = 0, 1, 2, 3, 9


class Score:
    def __init__(self):
        self.notes = []      # (beat, ch, note, vel, dur)
        self.progs = []      # (beat, ch, program)

    def n(self, beat, ch, note, vel, dur):
        self.notes.append((beat, ch, int(note), int(max(1, min(127, vel))), dur))

    def prog(self, beat, ch, p):
        self.progs.append((beat, ch, p))

    def to_midi(self) -> mido.MidiFile:
        mid = mido.MidiFile(ticks_per_beat=TPB)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        ev = [(0, 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))]
        for b, ch, p in self.progs:
            ev.append((int(b * TPB), 1, mido.Message("program_change", channel=ch, program=p)))
        for b, ch, note, vel, dur in self.notes:
            on, off = int(b * TPB), int((b + dur) * TPB) - 1
            ev.append((on, 3, mido.Message("note_on", channel=ch, note=note, velocity=vel)))
            ev.append((max(off, on + 1), 2, mido.Message("note_off", channel=ch, note=note, velocity=0)))
        ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for tick, _, msg in ev:
            msg.time = tick - last
            tr.append(msg)
            last = tick
        return mid


def tones(chord, octave=0):
    root, iv = CHORDS[chord]
    return [root + i + 12 * octave for i in iv]


def block_cue(sc: Score, bi: int, cue: str, prog: list[str]):
    b0 = bi * BEATS_PER_BLOCK
    P = lambda ch, p: sc.prog(b0, ch, p)

    def pad(program=STRINGS, vel=46, octave=1):
        P(CH_PAD, program)
        for k, c in enumerate(prog):
            for nn in tones(c, octave):
                sc.n(b0 + 4 * k, CH_PAD, nn, vel, 4)

    def bass(program=ABASS, vel=64, pattern="half"):
        P(CH_BASS, program)
        for k, c in enumerate(prog):
            r = CHORDS[c][0] - 12
            if pattern == "half":
                sc.n(b0 + 4 * k, CH_BASS, r, vel, 1.9)
                sc.n(b0 + 4 * k + 2, CH_BASS, r + (7 if k % 2 else 0), vel - 8, 1.9)
            elif pattern == "walk":
                for j, off in enumerate((0, 7, 12, 7)):
                    sc.n(b0 + 4 * k + j, CH_BASS, r + off, vel - 4 * (j % 2), 0.9)
            elif pattern == "whole":
                sc.n(b0 + 4 * k, CH_BASS, r, vel, 3.9)
            elif pattern == "oompah":
                sc.n(b0 + 4 * k, CH_BASS, r, vel, 0.8)
                sc.n(b0 + 4 * k + 2, CH_BASS, r + 7 - 12, vel - 6, 0.8)

    def arp(program=HARP, vel=52, step=0.5, octave=1, pattern=(0, 1, 2, 3, 2, 1, 0, 1), gate=0.9):
        P(CH_ARP, program)
        for k, c in enumerate(prog):
            tt = tones(c, octave)
            tt = tt + [tt[0] + 12]
            n_steps = int(4 / step)
            for j in range(n_steps):
                nn = tt[pattern[j % len(pattern)] % len(tt)]
                sc.n(b0 + 4 * k + j * step, CH_ARP, nn, vel - 6 * (j % 2), step * gate)

    def stabs(program=PIZZ, vel=58, beats=(1, 3), octave=1, dur=0.3):
        P(CH_ARP, program)
        for k, c in enumerate(prog):
            for bt in beats:
                for nn in tones(c, octave):
                    sc.n(b0 + 4 * k + bt, CH_ARP, nn, vel, dur)

    def melody(notes, program=MARIMBA, vel=72, transpose=0, bars=None):
        P(CH_MEL, program)
        for (nn, st, du) in notes:
            if bars is not None and int(st // 4) not in bars:
                continue
            sc.n(b0 + st, CH_MEL, nn + transpose, vel, du * 0.95)

    def motif(program=CLARINET, vel=60, rhythm=((0, 1), (1.5, .5), (2, 1.5)), octave=1, degrees=(0, 1, 2)):
        P(CH_MEL, program)
        for k, c in enumerate(prog):
            tt = tones(c, octave)
            for (st, du), dg in zip(rhythm, degrees):
                sc.n(b0 + 4 * k + st, CH_MEL, tt[dg % len(tt)], vel, du * 0.9)

    def drums(shaker=0, tamb=0, kick=0, ticks=0, triangle=0, vel=40):
        for k in range(4):
            bb = b0 + 4 * k
            if shaker:
                for j in range(8):
                    sc.n(bb + j * 0.5, CH_DRUM, 82, vel - 8 * (j % 2), 0.2)
            if tamb:
                for j in (1, 3):
                    sc.n(bb + j, CH_DRUM, 54, vel, 0.2)
            if kick:
                sc.n(bb, CH_DRUM, 35, vel + 10, 0.3)
            if ticks:
                for j in range(4):
                    sc.n(bb + j, CH_DRUM, 76 if j % 2 == 0 else 77, vel - 10, 0.1)
        if triangle:
            sc.n(b0, CH_DRUM, 81, vel, 1)

    if cue == "intro":
        pad(WARMPAD, 40)
        # theme enters on bar 2, right on the splash
        for (nn, st, du) in THEME:
            bar = int(st // 4)
            if bar in (0, 1, 3):
                tgt = {0: 1, 1: 2, 3: 3}[bar]
                sc.n(b0 + tgt * 4 + (st % 4), CH_MEL, nn, 74, du * 0.95)
        P(CH_MEL, MARIMBA)
        P(CH_ARP, PIZZ)
        for k, c in enumerate(prog[1:], start=1):
            for j in range(8):
                tt = tones(c, 1) + [tones(c, 1)[0] + 12]
                sc.n(b0 + 4 * k + j * 0.5, CH_ARP, tt[(0, 2, 1, 3)[j % 4]], 50, 0.3)
        P(CH_BASS, ABASS)
        for k, c in enumerate(prog[1:], start=1):
            sc.n(b0 + 4 * k, CH_BASS, CHORDS[c][0] - 12, 66, 1.9)
            sc.n(b0 + 4 * k + 2, CH_BASS, CHORDS[c][0] - 12, 58, 1.9)
        sc.n(b0 + 4, CH_DRUM, 49, 50, 2)
        for k in (1, 2, 3):
            for j in range(8):
                sc.n(b0 + 4 * k + j * 0.5, CH_DRUM, 82, 34 - 6 * (j % 2), 0.2)
    elif cue == "theme_soft":
        pad(STRINGS, 40)
        melody(THEME, GLOCK, 58)
        arp(HARP, 46)
        bass(ABASS, 56)
    elif cue == "mystery":
        stabs(PIZZ, 56, beats=(0, 0.5, 1.5, 2, 3), octave=1, dur=0.25)
        bass(PIZZ, 62)
        motif(CLARINET, 58, rhythm=((0, 1), (1.5, .5), (2.5, 1.5)), octave=1, degrees=(2, 1, 0))
    elif cue == "thinking":
        pad(WARMPAD, 34)
        P(CH_MEL, CELESTA)
        for k, c in enumerate(prog):
            tt = tones(c, 2)
            sc.n(b0 + 4 * k + 1, CH_MEL, tt[2], 46, 0.8)
            sc.n(b0 + 4 * k + 3, CH_MEL, tt[1], 40, 0.8)
        bass(ABASS, 44, "whole")
    elif cue in ("wonder", "wonder_swell"):
        pad(STRINGS, 44 if cue == "wonder" else 50)
        arp(CELESTA, 50, step=0.5, octave=2)
        motif(FLUTE, 54 if cue == "wonder" else 62, rhythm=((0, 2), (2, 2)), octave=2, degrees=(2, 1))
        bass(ABASS, 50, "whole")
        if cue == "wonder_swell":
            drums(triangle=1, vel=44)
    elif cue == "comic":
        bass(BASSOON, 66, "oompah")
        stabs(PIZZ, 54, beats=(1, 3))
        P(CH_MEL, XYLO)
        for k, c in enumerate(prog):
            tt = tones(c, 2)
            for j, nn in enumerate(tt + [tt[0] + 12]):
                sc.n(b0 + 4 * k + 2.5 + j * 0.25, CH_MEL, nn, 58, 0.2)
        drums(tamb=1, vel=36)
    elif cue == "adventure":
        pad(STRINGS, 46)
        arp(PIZZ, 50)
        melody(THEME, HORN, 60, bars=(0, 1))
        melody([(n_, s_ + 8, d_) for (n_, s_, d_) in THEME[:11]], FLUTE, 58)
        bass(ABASS, 62)
        drums(shaker=1, kick=1, vel=36)
    elif cue == "playful_mystery":
        stabs(MARIMBA, 52, beats=(0, 1.5, 2, 3.5), octave=1, dur=0.25)
        bass(PIZZ, 58)
        motif(OBOE, 52, rhythm=((0, 1), (1, .5), (1.5, .5), (2, 2)), octave=1, degrees=(0, 1, 2, 1))
    elif cue == "suspense":
        P(CH_PAD, TREM)
        for k, c in enumerate(prog):
            for nn in tones(c, 1):
                sc.n(b0 + 4 * k, CH_PAD, nn, 44 + 4 * k, 4)
        P(CH_BASS, PIZZ)
        for j in range(16):
            sc.n(b0 + j, CH_BASS, CHORDS[prog[j // 4]][0] - 12, 54, 0.4)
    elif cue == "answer":
        pad(STRINGS, 46)
        melody(THEME_END, GLOCK, 62)
        arp(HARP, 48)
        bass(ABASS, 56)
        drums(triangle=1, vel=48)
    elif cue == "airy":
        pad(WARMPAD, 40)
        arp(HARP, 44, step=0.5, octave=1)
        motif(FLUTE, 54, rhythm=((0, 1.5), (1.5, .5), (2, 2)), octave=2, degrees=(0, 1, 2))
    elif cue in ("cloud", "cloud_curious"):
        pad(STRINGS, 40)
        arp(VIBES, 44, step=0.5, octave=1, pattern=(0, 2, 1, 3, 2, 4, 3, 1))
        bass(ABASS, 48, "whole")
        if cue == "cloud_curious":
            motif(CELESTA, 46, rhythm=((0.5, .5), (1, .5), (3, 1)), octave=2, degrees=(1, 2, 0))
    elif cue == "counting":
        P(CH_MEL, MARIMBA)
        for k, c in enumerate(prog):
            tt = tones(c, 1) + [tones(c, 1)[0] + 12]
            for j in range(4):
                sc.n(b0 + 4 * k + j, CH_MEL, tt[j], 56 + j * 4, 0.5)
        bass(PIZZ, 56)
        drums(shaker=1, vel=32)
    elif cue == "comic_tuba":
        bass(TUBA, 70, "oompah")
        stabs(CLARINET, 46, beats=(1, 3), dur=0.25)
        sc.n(b0 + 4, CH_DRUM, 57, 46, 1)
    elif cue == "comic_low":
        bass(TUBA, 62, "half")
        motif(BASSOON, 52, rhythm=((0, .5), (1, .5), (2, 1)), octave=0, degrees=(0, 2, 1))
        pad(TREM, 34, octave=0)
    elif cue == "emotional":
        P(CH_ARP, PIANO)
        for k, c in enumerate(prog):
            tt = tones(c, 0)
            for j, nn in enumerate((tt[0], tt[1] + 12, tt[2], tt[1] + 12, tt[0] + 12, tt[2], tt[1] + 12, tt[2])):
                sc.n(b0 + 4 * k + j * 0.5, CH_ARP, nn, 44 - 4 * (j % 2), 0.9)
        P(CH_MEL, PIANO)
        for (nn, st, du) in ((72, 0, 2), (74, 2, 2), (72, 4, 3), (67, 7, 1), (69, 8, 2), (65, 10, 2),
                             (65, 12, 2), (62, 14, 2)):
            sc.n(b0 + st, CH_MEL, nn, 56, du * 0.95)
    elif cue == "emotional_strings":
        P(CH_ARP, PIANO)
        for k, c in enumerate(prog):
            tt = tones(c, 0)
            for j, nn in enumerate((tt[0], tt[1] + 12, tt[2], tt[1] + 12)):
                sc.n(b0 + 4 * k + j, CH_ARP, nn, 42, 1.8)
        pad(STRINGS, 38)
        P(CH_MEL, PIANO)
        for (nn, st, du) in ((69, 0, 2), (72, 2, 2), (74, 4, 2), (77, 6, 2), (74, 8, 3), (72, 11, 1),
                             (72, 12, 4)):
            sc.n(b0 + st, CH_MEL, nn, 54, du * 0.95)
    elif cue == "joyful":
        arp(MARIMBA, 56, step=0.5, octave=1, pattern=(0, 2, 1, 3, 0, 2, 1, 3))
        bass(ABASS, 64, "walk")
        melody(THEME, FLUTE, 64)
        drums(shaker=1, tamb=1, vel=38)
    elif cue == "theme_build":
        pad(STRINGS, 44)
        arp(MARIMBA, 52)
        melody(THEME, FLUTE, 62)
        bass(ABASS, 60)
        drums(shaker=1, vel=34)
    elif cue == "swell":
        pad(STRINGS, 48)
        arp(HARP, 50)
        melody([(n_, s_, d_) for (n_, s_, d_) in THEME if s_ < 8], GLOCK, 58, transpose=5)
        bass(ABASS, 58)
        drums(triangle=1, vel=46)
    elif cue == "triumphant":
        pad(STRINGS, 54)
        arp(MARIMBA, 56)
        melody(THEME_END, BRASS, 66)
        melody(THEME_END, GLOCK, 52)
        bass(ABASS, 68)
        drums(shaker=1, tamb=1, kick=1, vel=40)
        sc.n(b0, CH_DRUM, 49, 56, 2)
    elif cue == "comic_light":
        stabs(PIZZ, 50, beats=(1, 3))
        melody(THEME, GLOCK, 52, bars=(0, 1, 3))
        bass(ABASS, 54)
    elif cue == "quiz":
        stabs(MARIMBA, 54, beats=(0.5, 1.5, 2.5, 3.5), dur=0.2)
        bass(PIZZ, 60)
        drums(shaker=1, vel=30)
        P(CH_MEL, GLOCK)
        for k, c in enumerate(prog):
            tt = tones(c, 2)
            sc.n(b0 + 4 * k, CH_MEL, tt[2], 44, 0.4)
    elif cue == "finale":
        pad(STRINGS, 50)
        melody(THEME_END, GLOCK, 64)
        melody(THEME_END, FLUTE, 54)
        arp(HARP, 48)
        P(CH_BASS, ABASS)
        for k, c in enumerate(prog):
            sc.n(b0 + 4 * k, CH_BASS, CHORDS[c][0] - 12, 62, 3.9 if k < 3 else 4)
        sc.n(b0 + 12, CH_DRUM, 49, 50, 4)
        sc.notes = [x for x in sc.notes if not (x[1] == CH_ARP and x[0] >= b0 + 12)]
        for nn in tones("C", 1) + [72, 76, 79]:
            sc.n(b0 + 12, CH_ARP, nn, 52, 4)
    else:
        raise ValueError(cue)


def compose() -> Score:
    sc = Score()
    for i in range(30):
        bid = f"B{i + 1:02d}"
        cue, prog = CUES[bid]
        block_cue(sc, i, cue, prog)
    return sc


def render(mid: mido.MidiFile, out: Path, gain=0.55):
    with open(out.with_suffix(".mid"), "wb") as f:
        mid.save(file=f)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-r", str(SR), "-F", str(out),
                    str(SOUNDFONT), str(out.with_suffix(".mid"))], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def oneshots():
    """Musical SFX rendered through the same soundfont: drumroll, tada, sting."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    defs = {}
    s = Score()
    for j in range(40):
        s.n(j * 0.125, CH_DRUM, 38, 30 + j * 2, 0.1)
    defs["drumroll"] = s
    s = Score()
    s.prog(0, 0, BRASS)
    for nn in (60, 64, 67, 72):
        s.n(0, 0, nn, 90, 0.2)
        s.n(0.33, 0, nn, 90, 0.2)
        s.n(0.66, 0, nn, 100, 1.4)
    s.n(0.66, CH_DRUM, 49, 90, 1.5)
    defs["tada"] = s
    s = Score()
    s.prog(0, 0, PIZZ)
    for nn in (45, 57):
        s.n(0, 0, nn, 100, 0.3)
        s.n(0.75, 0, nn - 1, 100, 0.5)
    defs["sting"] = s
    for name, sc in defs.items():
        render(sc.to_midi(), SFX_DIR / f"fs_{name}.wav", gain=0.7)


def main():
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    sc = compose()
    out = render(sc.to_midi(), MUSIC_DIR / "score.wav")
    oneshots()
    print("score:", out, "notes:", len(sc.notes))


if __name__ == "__main__":
    main()
