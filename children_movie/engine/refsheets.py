"""Render the character reference library (turnaround-style pose and expression sheets).

Run: /home/user/movie-venv/bin/python -m engine.refsheets
"""
from __future__ import annotations

import skia

from .characters import lenny, nimbus, pip
from .common import REFS_DIR
from .gfx import linear, paint, rrect, text_center


def sheet(name, size, cells, draw, title, label_size=30):
    w, h = size
    surf = skia.Surface(w, h)
    cv = surf.getCanvas()
    cv.drawRect(skia.Rect(0, 0, w, h), skia.Paint(Shader=linear(0, 0, 0, h, ["#F6FAFF", "#E3EEF8"])))
    text_center(cv, title, w / 2, 70, 48, "#24324F", family="Quicksand")
    n = len(cells)
    cw = w / n
    for i, (label, st, t) in enumerate(cells):
        x = cw * i + cw / 2
        rrect(cv, cw * i + 14, 110, cw - 28, h - 150, 26, paint("#FFFFFF", 0.85))
        draw(cv, {**st, "x": x + st.get("x", 0), "y": st.get("y", 0) + h - 150}, t)
        text_center(cv, label, x, h - 60, label_size, "#3A4A6A", family="Quicksand")
    path = REFS_DIR / f"{name}.png"
    surf.makeImageSnapshot().save(str(path), skia.kPNG)
    return path


def main():
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    out.append(sheet("pip_sheet", (2400, 900), [
        ("neutral", dict(s=520), 0.0),
        ("talking", dict(s=520, mouth=0.8, smile=0.7, arms=(40, 120), brow_raise=0.4), 0.5),
        ("giggle", dict(s=520, happy=1, mouth=0.6, smile=1.0, sq=0.92), 1.0),
        ("worried", dict(s=520, brow_tilt=1.0, smile=-0.6, look=(0.3, 0.4), tear=0.8), 1.5),
        ("vapor", dict(s=520, vapor=1.0, smile=0.8, mouth=0.4, shadow=0), 2.0),
        ("big drop", dict(s=640, smile=0.6, arms=(70, 70), sq=0.95), 2.5),
    ], pip, "PIP  —  raindrop  (curl tip · inner bubble · navy eyes)"))
    out.append(sheet("lenny_sheet", (2400, 900), [
        ("neutral", dict(s=560), 0.0),
        ("talking", dict(s=560, mouth=0.8, smile=0.6, arms=("point", "relaxed")), 0.4),
        ("smug theory", dict(s=560, lid=0.45, smile=0.9, arms=("hips", "glasses")), 0.8),
        ("scared", dict(s=560, mouth=0.9, mouth_o=1.0, arms=("cover", "cover"), sq=0.9), 1.2),
        ("flying", dict(s=560, fly=1.0, smile=0.7, shadow=0, y=-60), 1.6),
        ("wet + fogged", dict(s=560, wet=1.0, fog=0.9, smile=-0.4), 2.0),
    ], lenny, "LENNY  —  ladybug  (seven spots · gold glasses · amber eyes)"))
    out.append(sheet("nimbus_sheet", (2400, 900), [
        ("white, kind", dict(s=700, y=-40), 0.0),
        ("chuckling", dict(s=700, y=-40, mouth=0.7, happy=1, smile=1.0), 0.6),
        ("heavy, grey", dict(s=700, y=-40, grey=0.85, sag=1.0, strain=1.0, mouth=0.5,
                             smile=-0.3), 1.2),
    ], nimbus, "NIMBUS  —  cumulus cloud  (flat base · sleepy eyes · puff brows)"))
    for p in out:
        print(p)


if __name__ == "__main__":
    main()
