"""Locations (parallax backgrounds + foregrounds) and visual effects.

World stage per location: 1920x1080 at zoom 1. Parallax factor p: 1 = character plane.
"""
from __future__ import annotations

import math
import random

import skia

from .common import H, W, clamp, ease_out, lerp, seg
from .gfx import (at, circle, col, ellipse, layer, linear, mix, paint, path_from, radial,
                  rrect, saved, star4, text_center, world)

BIG = skia.Rect(-3000, -3000, 5000, 5000)

PALETTES = {
    "rain":   dict(sky=("#6B7E95", "#B3BFCD"), trees="#4C6B66", fence="#C9CCD0", bush="#3F6B4A",
                   ground="#9C927F", stone="#A9A08E", moss="#5E7C55", light=0.0),
    "sun":    dict(sky=("#3FA9FF", "#D6F0FF"), trees="#4E9A62", fence="#F6F2EA", bush="#3E8A4E",
                   ground="#BFAE90", stone="#CDBE9F", moss="#78A257", light=1.0),
    "golden": dict(sky=("#FF8E5E", "#FFE2B0"), trees="#6E8A4A", fence="#FBE6CC", bush="#5C7F3A",
                   ground="#C9A57E", stone="#D9B68C", moss="#8A9A4C", light=1.0),
}


def rng_for(seed):
    return random.Random(seed)


# ======================================================================== shared pieces
def sky(cv, top, bottom, sun=None, sun_a=1.0):
    cv.drawRect(BIG, skia.Paint(Shader=linear(0, -200, 0, 760, [top, bottom])))
    if sun:
        x, y, r = sun
        circle(cv, x, y, r * 4.5, paint("#FFF6D8", 0.35 * sun_a, blur=r * 1.8))
        circle(cv, x, y, r * 1.6, paint("#FFF6D8", 0.55 * sun_a, blur=r * 0.5))
        circle(cv, x, y, r, paint("#FFFBEA", 0.95 * sun_a))


def soft_cloud(cv, x, y, s, c="#FFFFFF", a=0.9):
    for (dx, dy, r) in ((-0.5, 0.05, 0.32), (-0.15, -0.15, 0.42), (0.25, -0.08, 0.36),
                        (0.55, 0.07, 0.26), (0.0, 0.12, 0.35)):
        circle(cv, x + dx * s, y + dy * s, r * s, paint(c, a, blur=s * 0.04))


def tree_line(cv, y, color, seed=3, x0=-900, x1=2900, h=160):
    r = rng_for(seed)
    x = x0
    top = mix(color, "#FFFFFF", 0.18)
    while x < x1:
        rad = r.uniform(70, 130)
        hh = h * r.uniform(0.7, 1.25)
        circle(cv, x, y - hh * 0.5, rad, paint(color))
        circle(cv, x - rad * 0.25, y - hh * 0.5 - rad * 0.3, rad * 0.55, paint(top, 0.5, blur=rad * 0.2))
        cv.drawRect(skia.Rect(x - rad, y - hh * 0.5, x + rad, y + 200), paint(color))
        x += rad * 1.3
    cv.drawRect(skia.Rect(x0 - 200, y, x1 + 200, y + 400), paint(color))


def fence(cv, y_top, y_bot, color, x0=-900, x1=2900):
    shade = mix(color, "#000000", 0.18)
    for yy in (y_top + 35, y_bot - 40):
        cv.drawRect(skia.Rect(x0, yy, x1, yy + 16), paint(shade))
    x = x0
    while x < x1:
        pth = path_from([("M", x, y_top + 18), ("L", x + 18, y_top), ("L", x + 36, y_top + 18),
                         ("L", x + 36, y_bot), ("L", x, y_bot)])
        cv.drawPath(pth, paint(color))
        cv.drawRect(skia.Rect(x + 28, y_top + 14, x + 36, y_bot), paint(shade, 0.6))
        x += 70


def flower(cv, x, y, c, s=1.0, t=0.0):
    sway = math.sin(t * 1.4 + x * 0.01) * 3 * s
    cv.drawLine(x, y, x + sway, y - 60 * s, paint("#3F7F3A", 1, stroke=5 * s))
    cx, cy = x + sway, y - 64 * s
    for k in range(5):
        a = k * 2 * math.pi / 5
        circle(cv, cx + math.cos(a) * 11 * s, cy + math.sin(a) * 11 * s, 9 * s, paint(c))
    circle(cv, cx, cy, 7 * s, paint("#FFD54A"))


def dandelion(cv, x, y, s=1.0, t=0.0):
    sway = math.sin(t * 1.1 + x) * 4 * s
    cv.drawLine(x, y, x + sway, y - 120 * s, paint("#5C8F3E", 1, stroke=4 * s))
    cx, cy = x + sway, y - 128 * s
    circle(cv, cx, cy, 30 * s, paint("#FFFFFF", 0.45, blur=4 * s))
    for k in range(22):
        a = k * 2 * math.pi / 22
        cv.drawLine(cx, cy, cx + math.cos(a) * 28 * s, cy + math.sin(a) * 28 * s,
                    paint("#FFFFFF", 0.8, stroke=1.6 * s))
        circle(cv, cx + math.cos(a) * 29 * s, cy + math.sin(a) * 29 * s, 2.6 * s, paint("#FFFFFF", 0.9))
    circle(cv, cx, cy, 5 * s, paint("#B9B08A"))


def grass_tuft(cv, x, y, s, color, t, n=9, seed=0):
    r = rng_for(seed)
    for k in range(n):
        bx = x + (k - n / 2) * 9 * s
        h = r.uniform(50, 110) * s
        lean = r.uniform(-25, 25) * s + math.sin(t * 1.3 + k + seed) * 5 * s
        pth = path_from([("M", bx - 5 * s, y), ("Q", bx + lean * 0.4, y - h * 0.6, bx + lean, y - h),
                         ("Q", bx + lean * 0.3 + 4 * s, y - h * 0.5, bx + 5 * s, y)])
        cv.drawPath(pth, paint(mix(color, "#1E3D1E", r.uniform(0, 0.35))))


def watering_can(cv, x, y, s=1.0):
    with at(cv, x, y, sx=s, sy=s):
        ellipse(cv, 0, 4, 120, 18, paint("#000000", 0.2, blur=8))
        body = path_from([("M", -80, 0), ("L", -70, -150), ("L", 70, -150), ("L", 80, 0)])
        cv.drawPath(body, skia.Paint(AntiAlias=True, Shader=linear(-80, 0, 80, 0,
                                                                   ["#F25C54", "#D62828", "#9D0208"])))
        cv.drawPath(path_from([("M", 70, -110), ("L", 175, -205), ("L", 188, -190), ("L", 80, -70)]),
                    paint("#C1121F"))
        ellipse(cv, 186, -200, 20, 12, paint("#9D0208"))
        cv.drawPath(path_from([("M", -55, -150), ("Q", 0, -250, 55, -150)], closed=False),
                    paint("#9D0208", 1, stroke=16))
        rrect(cv, -50, -130, 22, 110, 10, paint("#FFFFFF", 0.35))


def clover(cv, x, y, s=1.0, t=0.0):
    sway = math.sin(t * 1.2) * 4 * s
    cv.drawPath(path_from([("M", x, y), ("Q", x + 10 * s, y - 120 * s, x + sway, y - 230 * s)],
                          closed=False), paint("#4F8F3A", 1, stroke=7 * s))
    cx, cy = x + sway, y - 232 * s
    for k, a in enumerate((-150, -30, 90)):
        with at(cv, cx, cy, rot=a + 90):
            leaf = path_from([("M", 0, 0), ("C", -70 * s, -40 * s, -60 * s, -120 * s, 0, -95 * s),
                              ("C", 60 * s, -120 * s, 70 * s, -40 * s, 0, 0)])
            cv.drawPath(leaf, paint("#58A84A"))
            cv.drawPath(leaf, paint("#3C7A33", 1, stroke=3 * s))
            cv.drawLine(0, 0, 0, -80 * s, paint("#8FD07E", 0.7, stroke=3 * s))


# ======================================================================== L1 garden
_STONES = None


def _stones():
    global _STONES
    if _STONES is None:
        r = rng_for(11)
        rows = []
        y = 668.0
        while y < 1500:
            h = 16 + (y - 660) * 0.11
            w = h * 2.3
            off = r.uniform(0, w)
            x = -900 - off
            row = []
            while x < 2900:
                ww = w * r.uniform(0.8, 1.2)
                row.append((x, y, ww - 4, h - 3, r.uniform(-0.08, 0.08)))
                x += ww
            rows.append(row)
            y += h
        _STONES = rows
    return _STONES


def garden(cv, cam, t, P, frame):
    v = P.get("variant", "sun")
    pal = PALETTES[v]
    with world(cv, cam, 0.06):
        sun = (1560, 150, 70) if v != "rain" else None
        sky(cv, *pal["sky"], sun=sun if v == "sun" else ((1500, 330, 95) if v == "golden" else None))
        cc = "#E9EEF4" if v == "rain" else "#FFFFFF"
        for i, (x, y, s_) in enumerate(((300, 170, 260), (980, 110, 200), (1800, 260, 220))):
            soft_cloud(cv, x + (t * 6 * (i + 1)) % 300 - 150, y, s_, cc, 0.85 if v != "rain" else 0.6)
        if v == "rain":
            cv.drawRect(BIG, paint("#8C99A8", 0.35))
    with world(cv, cam, 0.25):
        tree_line(cv, 600, pal["trees"], seed=4)
    with world(cv, cam, 0.45):
        fence(cv, 470, 640, pal["fence"])
    with world(cv, cam, 0.7):
        cv.drawRect(skia.Rect(-900, 640, 2900, 760), paint(pal["bush"]))
        r = rng_for(5)
        for k in range(26):
            bx = -800 + k * 140 + r.uniform(-30, 30)
            circle(cv, bx, 650 + r.uniform(-10, 10), r.uniform(50, 85), paint(mix(pal["bush"], "#FFFFFF", r.uniform(0, 0.12))))
        for k in range(18):
            fx_ = -700 + k * 210 + r.uniform(-40, 40)
            flower(cv, fx_, 700, r.choice(["#FF6B6B", "#FFD166", "#F78FB3", "#FFFFFF", "#B39DDB"]),
                   r.uniform(0.9, 1.3), t)
    with world(cv, cam, 1.0, dof=False):
        cv.drawRect(skia.Rect(-900, 655, 2900, 2200), paint(pal["ground"]))
        cv.drawRect(skia.Rect(-900, 655, 2900, 700), paint(pal["moss"], 0.7))
        r = rng_for(9)
        stone_c = pal["stone"]
        for row in _stones():
            for (x, y, w, h, tone) in row:
                c = mix(stone_c, "#000000" if tone < 0 else "#FFFFFF", abs(tone) * 2.2)
                rrect(cv, x, y, w, h, h * 0.45, paint(c))
                rrect(cv, x + w * 0.1, y + 2, w * 0.6, h * 0.25, h * 0.12, paint("#FFFFFF", 0.18))
        if v == "rain":
            cv.drawRect(skia.Rect(-900, 655, 2900, 2200), paint("#5D6C80", 0.28))
        watering_can(cv, 250, 800, 1.0)
        dandelion(cv, 1720, 760, 1.2, t)
        dandelion(cv, 120, 960, 1.0, t + 1)
        clover(cv, 1430, 880, 1.0, t)
        _puddle(cv, P, t, pal, v)


def _puddle(cv, P, t, pal, v):
    level = P.get("puddle", 1.0)
    cx, cy, RX, RY = 960, 862, 430, 108
    if level < 0.98:
        ellipse(cv, cx, cy, RX, RY, paint("#5B4E3E", 0.28))
        ellipse(cv, cx, cy, RX, RY, paint("#4A3F33", 0.25, stroke=6))
    rx, ry = RX * level, RY * level
    if level <= 0.01:
        return
    top, bot = pal["sky"]
    if v == "golden":
        top, bot = mix(top, "#4FA3E0", 0.85), mix(bot, "#BFE3FF", 0.8)
    sh = linear(0, cy - ry, 0, cy + ry, [mix(bot, "#FFFFFF", 0.3), top, mix(top, "#1B3A5C", 0.35)])
    ellipse(cv, cx, cy, rx + 8, ry + 5, paint(mix(pal["ground"], "#000000", 0.35), 0.6))
    ellipse(cv, cx, cy, rx, ry, skia.Paint(AntiAlias=True, Shader=sh))
    with saved(cv):
        clip = skia.Path()
        clip.addOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry))
        cv.clipPath(clip, doAntiAlias=True)
        if v != "rain":
            soft_cloud(cv, cx - 120, cy + 20, 160, "#FFFFFF", 0.35)
        ellipse(cv, cx - rx * 0.35, cy - ry * 0.45, rx * 0.4, ry * 0.12, paint("#FFFFFF", 0.35))
        for (t0, x, y, rmax) in P.get("ripples", []):
            ripples(cv, x, y, t0, t, rmax)
        if v == "rain":
            for k in range(14):
                ph = (t * 1.7 + k * 0.37) % 1.0
                xk = cx + math.sin(k * 7.3) * rx * 0.8
                yk = cy + math.cos(k * 3.1) * ry * 0.7
                ellipse(cv, xk, yk, 10 + 50 * ph, (10 + 50 * ph) * 0.28,
                        paint("#FFFFFF", 0.5 * (1 - ph), stroke=2.5))
    ellipse(cv, cx, cy, rx, ry, paint("#FFFFFF", 0.35, stroke=3))


def garden_fg(cv, cam, t, P, frame):
    v = P.get("variant", "sun")
    pal = PALETTES[v]
    with world(cv, cam, 1.12, dof=False):
        grass_tuft(cv, -60, 1120, 2.0, pal["moss"], t, 12, seed=1)
        grass_tuft(cv, 1990, 1130, 2.2, pal["moss"], t, 12, seed=2)


# ======================================================================== L2 picnic table
_DR = random.Random(21)
_DROPS = [(_DR.uniform(-0.46, 0.46), _DR.uniform(0.08, 0.92), _DR.uniform(4, 10)) for _ in range(70)]


def table(cv, cam, t, P, frame):
    with world(cv, cam, 0.15, extra_blur=9):
        sky(cv, "#3FA9FF", "#D6F0FF", sun=(1600, 120, 70))
        tree_line(cv, 520, "#4E9A62", seed=8)
        fence(cv, 430, 560, "#F6F2EA")
        cv.drawRect(skia.Rect(-900, 560, 2900, 2000), paint("#3E8A4E"))
    with world(cv, cam, 1.0, dof=False):
        y = 600.0
        k = 0
        while y < 1700:
            h = 60 + (y - 600) * 0.22
            c = "#C48A55" if k % 2 == 0 else "#B97E4B"
            cv.drawRect(skia.Rect(-900, y, 2900, y + h), paint(c))
            cv.drawRect(skia.Rect(-900, y, 2900, y + 4), paint("#7A4A26", 0.8))
            r = rng_for(30 + k)
            for g in range(6):
                gx = r.uniform(-800, 2800)
                cv.drawPath(path_from([("M", gx, y + h * 0.3), ("Q", gx + 200, y + h * r.uniform(0.1, 0.9),
                                                                gx + 420, y + h * 0.5)], closed=False),
                            paint("#8A5530", 0.35, stroke=2.5))
            y += h
            k += 1
        cv.drawRect(skia.Rect(-900, 596, 2900, 606), paint("#E0B07A"))
        glass(cv, 1180, 1000, t, P)


def glass(cv, x, base_y, t, P):
    gw_top, gw_bot, gh = 230, 200, 520
    top_y = base_y - gh
    ellipse(cv, x + 40, base_y + 6, gw_bot * 0.75, 26, paint("#000000", 0.22, blur=14))
    ellipse(cv, x + 60, base_y + 18, gw_bot * 0.6, 22, paint("#FFE066", 0.25, blur=16))
    body = path_from([("M", x - gw_top / 2, top_y), ("L", x + gw_top / 2, top_y),
                      ("L", x + gw_bot / 2, base_y - 10), ("Q", x, base_y + 14, x - gw_bot / 2, base_y - 10)])
    liquid_top = top_y + gh * 0.22
    with saved(cv):
        cv.clipPath(body, doAntiAlias=True)
        cv.drawRect(skia.Rect(x - 200, liquid_top, x + 200, base_y + 20), skia.Paint(
            AntiAlias=True, Shader=linear(0, liquid_top, 0, base_y, ["#FFF0A0", "#FFD84A", "#F5B82E"])))
        for (dx, dy, r) in ((-50, 40, 46), (35, 70, 42), (-10, 120, 40)):
            with at(cv, x + dx, liquid_top + dy, rot=dx * 0.4):
                rrect(cv, -r, -r, 2 * r, 2 * r, 12, paint("#FFFFFF", 0.42))
                rrect(cv, -r + 8, -r + 6, r * 0.8, r * 0.4, 8, paint("#FFFFFF", 0.5))
        for k in range(10):
            bx = x - 70 + (k * 37) % 140
            by = base_y - ((t * 60 + k * 47) % (gh * 0.7))
            circle(cv, bx, by, 4, paint("#FFFFFF", 0.55))
        cv.drawRect(skia.Rect(x - 200, top_y, x + 200, base_y + 20), paint("#FFFFFF", 0.1))
        cv.drawRect(skia.Rect(x - gw_top / 2 + 14, top_y, x - gw_top / 2 + 36, base_y), paint("#FFFFFF", 0.45))
    cv.drawPath(body, paint("#FFFFFF", 0.7, stroke=5))
    ellipse(cv, x, top_y, gw_top / 2, 18, paint("#FFFFFF", 0.65, stroke=4))
    # straw
    with at(cv, x + 40, top_y + 60, rot=14):
        rrect(cv, -11, -330, 22, 380, 10, paint("#FFFFFF"))
        with saved(cv):
            clip = skia.Path()
            clip.addRRect(skia.RRect.MakeRectXY(skia.Rect(-11, -330, 11, 50), 10, 10))
            cv.clipPath(clip, doAntiAlias=True)
            for k in range(14):
                cv.drawLine(-20, -330 + k * 30, 20, -310 + k * 30, paint("#E63946", 1, stroke=10))
    # lemon slice
    with at(cv, x - gw_top / 2 + 10, top_y + 4, rot=-20):
        circle(cv, 0, 0, 62, paint("#FFE45C"))
        circle(cv, 0, 0, 62, paint("#E6B800", 1, stroke=8))
        for k in range(8):
            a = k * math.pi / 4
            cv.drawLine(0, 0, math.cos(a) * 52, math.sin(a) * 52, paint("#FFF6B0", 1, stroke=4))
    # condensation drops on the outside
    amount = P.get("condense", 1.0)
    for i, (fx_, fy, r) in enumerate(_DROPS):
        if i / len(_DROPS) > amount:
            break
        gw = lerp(gw_top, gw_bot, fy)
        dx_ = x + fx_ * gw
        dy_ = top_y + fy * gh
        ellipse(cv, dx_, dy_, r, r * 1.25, paint("#E8F8FF", 0.7))
        circle(cv, dx_ - r * 0.3, dy_ - r * 0.4, r * 0.35, paint("#FFFFFF", 0.95))
    roll = P.get("roll")
    if roll is not None:
        k = clamp(roll)
        ry = lerp(top_y + gh * 0.25, base_y - 30, ease_out(k))
        rx = x + gw_top * 0.32
        cv.drawLine(rx, top_y + gh * 0.25, rx, ry, paint("#E8F8FF", 0.45, stroke=6))
        ellipse(cv, rx, ry, 11, 14, paint("#E8F8FF", 0.9))
        circle(cv, rx - 3, ry - 5, 4, paint("#FFFFFF"))


# ======================================================================== L3 sky climb
def skyclimb(cv, cam, t, P, frame):
    cool = P.get("cool", 0.0)
    alt = P.get("alt", 0.0)
    dark = P.get("dark", 0.0)
    top = mix(mix("#3FA9FF", "#86C3EE", cool), "#5E6C80", dark)
    bot = mix(mix("#D6F0FF", "#EEF6FC", cool), "#A7B2C0", dark)
    with world(cv, cam, 0.05):
        sky(cv, top, bot, sun=(1580, 140, 70) if dark < 0.5 else None, sun_a=1 - dark)
    if alt < 0.98:
        with world(cv, cam, 0.3):
            with at(cv, 0, alt * 1100):
                gy = 760
                cv.drawRect(skia.Rect(-1200, gy, 3200, 3000), paint("#7DBA6A"))
                r = rng_for(41)
                for k in range(40):
                    hx = -1100 + k * 110 + r.uniform(-20, 20)
                    hy = gy + 60 + r.uniform(0, 300)
                    if r.random() < 0.55:
                        c = r.choice(["#F4A261", "#E9C46A", "#F6BD60", "#E5989B", "#A8DADC"])
                        cv.drawRect(skia.Rect(hx - 34, hy - 30, hx + 34, hy + 20), paint("#F1FAEE"))
                        cv.drawPath(path_from([("M", hx - 44, hy - 28), ("L", hx, hy - 70), ("L", hx + 44, hy - 28)]),
                                    paint(c))
                    else:
                        circle(cv, hx, hy, r.uniform(26, 44), paint("#3E8A4E"))
                cv.drawRect(skia.Rect(-1200, gy - 40, 3200, 3000), paint("#FFFFFF", 0.3 + 0.3 * cool))
    with world(cv, cam, 0.5):
        for k in range(3):
            bx = (200 + k * 500 + t * 40) % 2400 - 200
            by = 300 + k * 90 + math.sin(t + k) * 10
            wing = math.sin(t * 6 + k) * 10
            cv.drawPath(path_from([("M", bx - 22, by - wing), ("Q", bx - 10, by - 10, bx, by),
                                   ("Q", bx + 10, by - 10, bx + 22, by - wing)], closed=False),
                        paint("#3A4A5A", 0.6, stroke=4))
    with world(cv, cam, 0.65):
        for i in range(4):
            x = (i * 700 + t * 25) % 2800 - 400
            soft_cloud(cv, x, 200 + i * 230, 260, mix("#FFFFFF", "#AEB8C6", dark), 0.55)


# ======================================================================== L4 cloud interior
def cloud_inside(cv, cam, t, P, frame):
    g = P.get("grey", 0.0)
    center = mix("#FFFFFF", "#C2CAD4", g)
    edge = mix("#DCE8F4", "#7F8B9A", g)
    with world(cv, cam, 0.05):
        cv.drawRect(BIG, skia.Paint(Shader=radial(960, 480, 1400, [center, edge])))
    for li, p in enumerate((0.3, 0.6, 0.9)):
        with world(cv, cam, p, dof=False):
            r = rng_for(60 + li)
            for k in range(10):
                x = r.uniform(-600, 2500) + math.sin(t * 0.2 + k) * 40 + t * 8 * p
                y = r.uniform(-200, 1300)
                rad = r.uniform(160, 330)
                circle(cv, x, y, rad, paint(mix("#FFFFFF", "#9AA6B6", g), 0.45, blur=rad * 0.35))
    dens = P.get("droplets", 1.0)
    if dens > 0:
        for li, p in enumerate((0.5, 0.8, 1.15)):
            with world(cv, cam, p, dof=False):
                r = rng_for(80 + li)
                n = int(40 * dens)
                for k in range(n):
                    x = r.uniform(-500, 2400) + math.sin(t * 0.7 + k) * 20
                    y = r.uniform(-300, 1400) + math.cos(t * 0.5 + k * 1.3) * 15
                    s = r.uniform(5, 11) * (0.7 + p * 0.6)
                    tw = 0.5 + 0.5 * math.sin(t * 2.5 + k)
                    mini_drop(cv, x, y, s * 2.4, t + k, alpha=0.55 + 0.35 * tw, face=False)
                    if k % 5 == 0:
                        star4(cv, x + s, y - s * 1.5, s * 0.9 * tw, "#FFFFFF", 0.8 * tw)


# ======================================================================== L4b ocean view
def ocean(cv, cam, t, P, frame):
    with world(cv, cam, 0.05):
        sky(cv, "#4FB3FF", "#E2F3FF", sun=(380, 150, 60))
    with world(cv, cam, 0.25):
        hy = 600
        cv.drawRect(skia.Rect(-1500, hy, 3500, 3000), skia.Paint(
            Shader=linear(0, hy, 0, hy + 500, ["#7CC3E8", "#2E86C1", "#1B4F72"])))
        r = rng_for(71)
        for k in range(90):
            x = r.uniform(-1400, 3400)
            y = hy + 8 + (r.random() ** 1.8) * 480
            tw = 0.5 + 0.5 * math.sin(t * 3 + k * 1.7)
            w_ = 8 + (y - hy) * 0.08
            cv.drawLine(x - w_, y, x + w_, y, paint("#FFFFFF", 0.25 + 0.5 * tw, stroke=2 + (y - hy) * 0.006))
        cv.drawRect(skia.Rect(-1500, hy - 6, 3500, hy + 6), paint("#FFFFFF", 0.35, blur=4))
    with world(cv, cam, 1.0, dof=False):
        for k in range(12):
            x = -300 + k * 220
            soft_cloud(cv, x, 1020 + math.sin(k * 1.3) * 25, 330, "#FFFFFF", 0.97)


# ======================================================================== L5 rain fall
def rainfall(cv, cam, t, P, frame):
    with world(cv, cam, 0.05):
        sky(cv, "#6E7B8B", "#B1BBC6")
        for i in range(5):
            soft_cloud(cv, i * 450 - 100, 120 + (i % 2) * 60, 380, "#8E99A8", 0.7)
    with world(cv, cam, 0.35):
        hy = 780 - P.get("near", 0.0) * 260
        for k, (c, dy, amp) in enumerate((("#6FA36A", 0, 60), ("#5C9157", 90, 80), ("#4E7F4A", 190, 70))):
            pth = skia.Path()
            pth.moveTo(-1500, 3000)
            for x in range(-1500, 3600, 100):
                pth.lineTo(x, hy + dy + math.sin(x * 0.004 + k) * amp)
            pth.lineTo(3600, 3000)
            pth.close()
            cv.drawPath(pth, paint(c))
        r = rng_for(51)
        for k in range(22):
            hx = r.uniform(-600, 2600)
            hyy = hy + 120 + r.uniform(0, 200)
            cv.drawRect(skia.Rect(hx - 14, hyy - 12, hx + 14, hyy + 10), paint("#F1FAEE"))
            cv.drawPath(path_from([("M", hx - 18, hyy - 11), ("L", hx, hyy - 30), ("L", hx + 18, hyy - 11)]),
                        paint(r.choice(["#E76F51", "#F4A261", "#E9C46A"])))
        cv.drawRect(skia.Rect(-1500, hy - 80, 3600, 3000), paint("#C8D0DA", 0.35))


# ======================================================================== L6 hillside stream
def stream_point(s):
    """Centre of the stream at s in [0,1] (cubic Bezier), and its width."""
    p0, p1, p2, p3 = (260, 470), (900, 520), (500, 900), (1500, 1120)
    u = 1 - s
    x = u ** 3 * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s ** 3 * p3[0]
    y = u ** 3 * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s ** 3 * p3[1]
    return x, y, 40 + 190 * s


def hillside(cv, cam, t, P, frame):
    clear = P.get("clear", 0.6)
    with world(cv, cam, 0.05):
        sky(cv, mix("#7E97AE", "#3FA9FF", clear), mix("#C9D3DD", "#D6F0FF", clear),
            sun=(1650, 130, 65), sun_a=clear)
    with world(cv, cam, 0.25):
        for k, (c, base, amp) in enumerate((("#8DB6A0", 440, 70), ("#76A884", 520, 90))):
            pth = skia.Path()
            pth.moveTo(-1500, 3000)
            for x in range(-1500, 3600, 80):
                pth.lineTo(x, base + math.sin(x * 0.003 + k * 2) * amp)
            pth.lineTo(3600, 3000)
            pth.close()
            cv.drawPath(pth, paint(c))
    with world(cv, cam, 1.0, dof=False):
        slope = path_from([("M", -900, 380), ("Q", 700, 360, 2900, 700), ("L", 2900, 2500), ("L", -900, 2500)])
        cv.drawPath(slope, skia.Paint(AntiAlias=True, Shader=linear(0, 380, 0, 1100,
                                                                    ["#8BC34A", "#6AA84F", "#4F8A3C"])))
        r = rng_for(91)
        for k in range(60):
            gx, gy = r.uniform(-800, 2800), r.uniform(420, 1300)
            cv.drawLine(gx, gy, gx + r.uniform(-6, 6), gy - r.uniform(14, 30), paint("#3F7A2E", 0.6, stroke=3))
        # stream ribbon
        left, right = [], []
        N = 60
        for i in range(N + 1):
            s = i / N
            x, y, w = stream_point(s)
            x2, y2, _ = stream_point(min(1, s + 0.01))
            dx, dy = x2 - x, y2 - y
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln, dx / ln
            left.append((x + nx * w / 2, y + ny * w / 2))
            right.append((x - nx * w / 2, y - ny * w / 2))
        pth = skia.Path()
        pth.moveTo(*left[0])
        for p_ in left[1:]:
            pth.lineTo(*p_)
        for p_ in reversed(right):
            pth.lineTo(*p_)
        pth.close()
        cv.drawPath(pth, paint("#6B5A45", 1, stroke=22))
        cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=linear(260, 470, 1500, 1120,
                                                                  ["#9ED8F5", "#4FA8DA", "#2F7FB8"])))
        for k in range(26):
            s = ((k / 26) + t * 0.08) % 1.0
            x, y, w = stream_point(s)
            off = math.sin(k * 2.3) * w * 0.3
            cv.drawLine(x + off - w * 0.12, y, x + off + w * 0.12, y + 4, paint("#FFFFFF", 0.55, stroke=3 + w * 0.02))
        for k, s in enumerate((0.15, 0.32, 0.5, 0.68, 0.86)):
            x, y, w = stream_point(s)
            for side in (-1, 1):
                ellipse(cv, x + side * (w * 0.55 + 18), y + 6, 26 + w * 0.08, 16 + w * 0.05, paint("#8E8E86"))
                ellipse(cv, x + side * (w * 0.55 + 14), y + 2, 14 + w * 0.05, 7, paint("#7FA65A", 0.8))
        x, y, w = stream_point(0.6)
        ellipse(cv, x + 30, y + 10, 70, 34, paint("#7D7D76"))
        ellipse(cv, x + 25, y + 0, 52, 18, paint("#6FA34E"))
        # leaf plant (for the leaf slide)
        if P.get("leaf", True):
            big_leaf(cv, 330, 640, P.get("leaf_bend", 0.0), t)


def big_leaf(cv, x, y, bend, t):
    cv.drawLine(x, y + 220, x + 20, y, paint("#3F7A2E", 1, stroke=12))
    with at(cv, x + 20, y, rot=-8 + bend * 18):
        leaf = path_from([("M", 0, 0), ("C", 80, -110, 300, -90, 380, 10),
                          ("C", 290, 70, 90, 80, 0, 0)])
        cv.drawPath(leaf, skia.Paint(AntiAlias=True, Shader=linear(0, -60, 0, 60, ["#9BD66B", "#5FA83E"])))
        cv.drawPath(path_from([("M", 0, 0), ("Q", 200, -20, 380, 10)], closed=False),
                    paint("#D8F5B8", 0.8, stroke=4))
        cv.drawPath(leaf, paint("#3F7A2E", 1, stroke=4))


# ======================================================================== effects
def ripples(cv, x, y, t0, t, rmax=160, n=3):
    for k in range(n):
        ph = (t - t0 - k * 0.25) / 1.6
        if 0 < ph < 1:
            r = rmax * ease_out(ph)
            ellipse(cv, x, y, r, r * 0.26, paint("#FFFFFF", 0.8 * (1 - ph), stroke=4 * (1 - ph) + 1))


def splash(cv, x, y, t0, t, size=1.0):
    ph = (t - t0) / 0.9
    if not 0 <= ph <= 1:
        return
    r = rng_for(int(t0 * 100))
    for k in range(14):
        a = math.radians(r.uniform(200, 340))
        sp = r.uniform(180, 380) * size
        dx = math.cos(a) * sp * ph
        dy = math.sin(a) * sp * ph + 520 * size * ph * ph
        s = r.uniform(7, 14) * size * (1 - ph * 0.5)
        ellipse(cv, x + dx, y + dy, s, s * 1.2, paint("#CDEFFF", 0.9 * (1 - ph)))
    crown_h = 90 * size * math.sin(math.pi * min(1, ph * 1.6))
    if crown_h > 1:
        pth = path_from([("M", x - 80 * size, y), ("Q", x - 60 * size, y - crown_h, x - 30 * size, y - crown_h * 0.7),
                         ("Q", x, y - crown_h * 1.1, x + 30 * size, y - crown_h * 0.7),
                         ("Q", x + 60 * size, y - crown_h, x + 80 * size, y)])
        cv.drawPath(pth, paint("#BFE9FF", 0.75 * (1 - ph)))


def rain(cv, t, density=1.0, angle=0.18, alpha=0.5, seed=1, speed=1.0):
    r = rng_for(seed)
    n = int(160 * density)
    for k in range(n):
        x0 = r.uniform(-200, W + 300)
        y0 = r.uniform(0, H + 300)
        sp = r.uniform(1100, 1700) * speed
        ln = r.uniform(30, 70)
        y = (y0 + t * sp) % (H + 300) - 150
        x = x0 - (y + 150) * angle
        cv.drawLine(x, y, x - ln * angle, y + ln, paint("#E3ECF5", alpha * r.uniform(0.5, 1), stroke=2.2))


def god_rays(cv, t, a=0.18, origin=(1650, -120)):
    ox, oy = origin
    for k in range(6):
        ang = math.radians(110 + k * 9 + math.sin(t * 0.3 + k) * 1.5)
        L = 2600
        w = 80 + k * 25
        x2, y2 = ox + math.cos(ang) * L, oy + math.sin(ang) * L
        nx, ny = -math.sin(ang), math.cos(ang)
        pth = path_from([("M", ox, oy), ("L", x2 + nx * w, y2 + ny * w), ("L", x2 - nx * w, y2 - ny * w)])
        p = paint("#FFF8DC", a * (0.6 + 0.4 * math.sin(t * 0.5 + k)), blur=30)
        p.setBlendMode(skia.BlendMode.kScreen)
        cv.drawPath(pth, p)


def wisps(cv, x, y, t, n=8, spread=120, rise=260, a=0.5, seed=3, size=40):
    r = rng_for(seed)
    for k in range(n):
        ph = ((t * 0.45 + r.random()) % 1.0)
        wx = x + r.uniform(-spread, spread) + math.sin(t * 2 + k) * 18
        wy = y - ph * rise
        circle(cv, wx, wy, size * (0.6 + ph), paint("#FFFFFF", a * math.sin(math.pi * ph), blur=size * 0.45))


def sparkles(cv, x, y, t, n=10, radius=120, size=16, a=1.0, seed=5, c="#FFFFFF"):
    r = rng_for(seed)
    for k in range(n):
        ang = r.uniform(0, 2 * math.pi)
        d = r.uniform(0.2, 1) * radius
        tw = max(0.0, math.sin(t * r.uniform(3, 6) + k * 1.7))
        star4(cv, x + math.cos(ang) * d, y + math.sin(ang) * d, size * (0.4 + 0.6 * tw), c, a * tw,
              rot=t * 0.5)


def speed_lines(cv, t, a=0.35, seed=9):
    r = rng_for(seed)
    for k in range(26):
        x = r.uniform(0, W)
        ln = r.uniform(120, 320)
        y = (r.uniform(0, H) - t * 2600) % (H + 400) - 200
        cv.drawLine(x, y, x, y + ln, paint("#FFFFFF", a * r.uniform(0.4, 1), stroke=r.uniform(2, 5)))


def mini_drop(cv, x, y, s, t, alpha=1.0, face=True, happy=False, look=0.0):
    """Little supporting droplet (puddle friends, cloud droplets, stream riders)."""
    R = s / 2.6
    body = path_from([("M", x, y - 2.5 * R), ("C", x + 0.35 * R, y - 2.0 * R, x + R, y - 1.6 * R, x + R, y - R),
                      ("C", x + R, y - 0.4 * R, x + 0.55 * R, y, x, y),
                      ("C", x - 0.55 * R, y, x - R, y - 0.4 * R, x - R, y - R),
                      ("C", x - R, y - 1.6 * R, x - 0.35 * R, y - 2.0 * R, x, y - 2.5 * R)])
    p = skia.Paint(AntiAlias=True, Shader=radial(x - 0.3 * R, y - 1.4 * R, 1.8 * R,
                                                 ["#E3F6FF", "#8ED3FF", "#4AA3E6"]))
    p.setAlphaf(clamp(alpha))
    cv.drawPath(body, p)
    circle(cv, x - 0.42 * R, y - 1.45 * R, 0.16 * R, paint("#FFFFFF", 0.9 * alpha))
    if face and R > 4:
        for side in (-1, 1):
            ex, ey = x + side * 0.33 * R, y - 0.95 * R
            if happy:
                cv.drawPath(path_from([("M", ex - 0.13 * R, ey + 0.04 * R), ("Q", ex, ey - 0.16 * R, ex + 0.13 * R, ey + 0.04 * R)],
                                      closed=False), paint("#1E3F7A", alpha, stroke=0.07 * R))
            else:
                circle(cv, ex + look * 0.06 * R, ey, 0.12 * R, paint("#1E3F7A", alpha))
        cv.drawPath(path_from([("M", x - 0.15 * R, y - 0.6 * R), ("Q", x, y - 0.45 * R, x + 0.15 * R, y - 0.6 * R)],
                              closed=False), paint("#1E3F7A", alpha, stroke=0.06 * R))


def think_dots(cv, x, y, t, a=1.0):
    for k in range(3):
        ph = max(0.0, math.sin(t * 4 - k * 0.8))
        circle(cv, x + k * 34, y - k * 26 - ph * 8, 10 + k * 5, paint("#FFFFFF", a * (0.6 + 0.4 * ph)))
        circle(cv, x + k * 34, y - k * 26 - ph * 8, 10 + k * 5, paint("#5B6B82", a * 0.5, stroke=2))


# ======================================================================== icons / cards
def icon_sun(cv, x, y, s, t):
    for k in range(10):
        a = k * math.pi / 5 + t * 0.4
        cv.drawLine(x + math.cos(a) * s * 0.62, y + math.sin(a) * s * 0.62, x + math.cos(a) * s * 0.9,
                    y + math.sin(a) * s * 0.9, paint("#FFB703", 1, stroke=s * 0.09))
    circle(cv, x, y, s * 0.5, skia.Paint(AntiAlias=True, Shader=radial(x - s * 0.15, y - s * 0.15, s * 0.6,
                                                                         ["#FFF3B0", "#FFD166", "#F4A300"])))


def icon_arrow_up(cv, x, y, s, c="#2A9D8F"):
    pth = path_from([("M", x, y - s * 0.5), ("L", x + s * 0.4, y - s * 0.05), ("L", x + s * 0.16, y - s * 0.05),
                     ("L", x + s * 0.16, y + s * 0.5), ("L", x - s * 0.16, y + s * 0.5),
                     ("L", x - s * 0.16, y - s * 0.05), ("L", x - s * 0.4, y - s * 0.05)])
    cv.drawPath(pth, paint(c))


def icon_cloud(cv, x, y, s):
    for (dx, dy, r) in ((-0.3, 0.08, 0.26), (0.0, -0.12, 0.34), (0.3, 0.06, 0.26), (0, 0.15, 0.25)):
        circle(cv, x + dx * s, y + dy * s, r * s, paint("#FFFFFF"))
    cv.drawRect(skia.Rect(x - 0.55 * s, y + 0.1 * s, x + 0.55 * s, y + 0.32 * s), paint("#FFFFFF"))


def icon_rain(cv, x, y, s, t):
    icon_cloud(cv, x, y - 0.25 * s, s * 0.85)
    for k in range(3):
        ph = (t * 1.5 + k * 0.33) % 1.0
        mini_drop(cv, x + (k - 1) * 0.3 * s, y + 0.25 * s + ph * 0.3 * s, s * 0.28, t, alpha=1 - ph * 0.5, face=False)


def icon_river(cv, x, y, s, t):
    for k in range(3):
        yy = y + (k - 1) * 0.22 * s
        pth = skia.Path()
        for i in range(21):
            xx = x - 0.5 * s + i * s / 20
            yv = yy + math.sin(i * 0.6 + t * 3 + k) * 0.06 * s
            (pth.moveTo if i == 0 else pth.lineTo)(xx, yv)
        cv.drawPath(pth, paint("#3A86FF", 1, stroke=0.08 * s))


def cycle_panel(cv, x, y, t, reveal):
    """Text-free water-cycle diagram. reveal: dict name->0..1 (sun, up, cloud, rain, river, ring)."""
    R = 170
    a = reveal.get("panel", 1.0)
    if a <= 0:
        return
    with layer(cv, alpha=a):
        circle(cv, x, y, R + 110, paint("#FFFFFF", 0.97))
        circle(cv, x, y, R + 110, paint("#7FB3D5", 0.9, stroke=6))
        ring = reveal.get("ring", 0.0)
        if ring > 0:
            p = paint("#7FB3D5", 1, stroke=10)
            cv.drawArc(skia.Rect(x - R, y - R, x + R, y + R), -90, 360 * ring, False, p)
        slots = [("sun", -150), ("cloud", -30), ("rain", 90 - 20), ("river", 150 + 20)]
        for name, ang in slots:
            k = reveal.get(name, 0.0)
            if k <= 0:
                continue
            sc = ease_out(k) * (1 + 0.15 * math.sin(math.pi * k))
            ix, iy = x + math.cos(math.radians(ang)) * R, y + math.sin(math.radians(ang)) * R
            circle(cv, ix, iy, 70 * sc, paint("#EAF4FB"))
            with at(cv, ix, iy, sx=sc, sy=sc):
                {"sun": lambda: icon_sun(cv, 0, 0, 110, t),
                 "cloud": lambda: (circle(cv, 0, 0, 60, paint("#9EC9E8")), icon_cloud(cv, 0, 0, 100)),
                 "rain": lambda: (circle(cv, 0, 0, 60, paint("#9EC9E8")), icon_rain(cv, 0, 0, 100, t)),
                 "river": lambda: icon_river(cv, 0, 0, 110, t)}[name]()
        if reveal.get("up", 0) > 0:
            k = reveal["up"]
            icon_arrow_up(cv, x - R * 0.2, y - R * 0.05 - 20 * math.sin(t * 4) * k, 100 * ease_out(k))


def title_card(cv, a, t, line1="Pip and the", line2="Vanishing Puddle"):
    if a <= 0:
        return
    with layer(cv, alpha=a):
        y = 330 + (1 - a) * 30
        rrect(cv, W / 2 - 620, y - 150, 1240, 330, 70, paint("#0B2545", 0.35, blur=20))
        text_center(cv, line1, W / 2, y - 10, 96, "#FFFFFF", outline="#1B4F8A", outline_w=14, shadow=10)
        text_center(cv, line2, W / 2, y + 120, 132, "#FFFFFF", outline="#1B4F8A", outline_w=16, shadow=12)
        mini_drop(cv, W / 2 + 560, y + 40 + math.sin(t * 3) * 8, 90, t, happy=True)
        mini_drop(cv, W / 2 - 570, y + 60 + math.sin(t * 3 + 1) * 8, 70, t, happy=True)


def end_card(cv, a, t):
    if a <= 0:
        return
    with layer(cv, alpha=a):
        cv.drawRect(skia.Rect(0, 0, W, H), paint("#0B2545", 0.45))
        text_center(cv, "The End", W / 2, H / 2 + 50, 170, "#FFFFFF", outline="#1B4F8A", outline_w=18, shadow=14)
        mini_drop(cv, W / 2 - 480, H / 2 + 40, 100, t, happy=True)
        mini_drop(cv, W / 2 + 480, H / 2 + 40, 100, t + 1, happy=True)


LOCATIONS = {"garden": garden, "table": table, "skyclimb": skyclimb, "cloud": cloud_inside,
             "ocean": ocean, "rainfall": rainfall, "hillside": hillside}
FOREGROUNDS = {"garden": garden_fg}


# ======================================================================== story-specific effects
def thought_bubble(cv, x, y, r, a, t, tail=(0, 0)):
    """White thought bubble with trailing dots toward tail point (screen or world space)."""
    with layer(cv, alpha=a):
        tx, ty = tail
        for k in range(3):
            f = (k + 1) / 4
            circle(cv, lerp(tx, x, f), lerp(ty, y + r * 0.8, f), 10 + k * 8, paint("#FFFFFF"))
        for (dx, dy, rr) in ((-0.55, 0.1, 0.55), (0.0, -0.25, 0.65), (0.55, 0.05, 0.55), (0, 0.35, 0.6),
                             (-0.3, 0.3, 0.5), (0.35, 0.35, 0.5)):
            circle(cv, x + dx * r, y + dy * r, rr * r, paint("#FFFFFF"))
        circle(cv, x, y, r * 0.95, paint("#FFFFFF"))


def imagine_straw(cv, x, y, r, a, t):
    """Lenny's theory: a giant striped straw slurping the puddle."""
    thought_bubble(cv, x, y, r, a, t, tail=(x - r * 1.4, y + r * 1.7))
    with layer(cv, alpha=a):
        with saved(cv):
            clip = skia.Path()
            clip.addCircle(x, y, r * 0.9)
            cv.clipPath(clip, doAntiAlias=True)
            cv.drawRect(skia.Rect(x - r, y + r * 0.2, x + r, y + r), paint("#CDBE9F"))
            lvl = 0.55 + 0.45 * (0.5 + 0.5 * math.cos(t * 2.2))
            ellipse(cv, x, y + r * 0.45, r * 0.6 * lvl, r * 0.16 * lvl, paint("#5DADE2"))
            with at(cv, x + r * 0.1, y - r * 0.2, rot=12):
                rrect(cv, -r * 0.08, -r * 1.2, r * 0.16, r * 1.65, r * 0.08, paint("#FFFFFF"))
                for k in range(8):
                    cv.drawLine(-r * 0.12, -r * 1.2 + k * r * 0.22, r * 0.12, -r * 1.1 + k * r * 0.22,
                                paint("#E63946", 1, stroke=r * 0.07))
            for k in range(3):
                ph = (t * 1.5 + k / 3) % 1
                cv.drawPath(path_from([("M", x - r * 0.35, y - r * 0.1 - ph * r * 0.5),
                                       ("Q", x - r * 0.25, y - r * 0.2 - ph * r * 0.5, x - r * 0.15,
                                        y - r * 0.1 - ph * r * 0.5)], closed=False),
                            paint("#5DADE2", 1 - ph, stroke=r * 0.03))


def imagine_dino(cv, x, y, r, a, t):
    """A friendly long-necked dinosaur sipping from a pond, inside a thought bubble."""
    thought_bubble(cv, x, y, r, a, t, tail=(x + r * 1.4, y + r * 1.7))
    with layer(cv, alpha=a):
        with saved(cv):
            clip = skia.Path()
            clip.addCircle(x, y, r * 0.9)
            cv.clipPath(clip, doAntiAlias=True)
            cv.drawRect(skia.Rect(x - r, y - r, x + r, y + r), paint("#FFE8C2"))
            cv.drawRect(skia.Rect(x - r, y + r * 0.35, x + r, y + r), paint("#9CCB6E"))
            ellipse(cv, x - r * 0.35, y + r * 0.5, r * 0.4, r * 0.1, paint("#5DADE2"))
            sip = 0.5 + 0.5 * math.sin(t * 2)
            g = "#7CB66A"
            ellipse(cv, x + r * 0.3, y + r * 0.15, r * 0.38, r * 0.24, paint(g))
            for lx in (0.12, 0.22, 0.4, 0.5):
                rrect(cv, x + r * lx, y + r * 0.2, r * 0.08, r * 0.22, r * 0.03, paint(g))
            cv.drawPath(path_from([("M", x + r * 0.65, y + r * 0.15), ("Q", x + r * 0.85, y + r * 0.05,
                                                                       x + r * 0.9, y + r * 0.25)], closed=False),
                        paint(g, 1, stroke=r * 0.07))
            hx, hy = x - r * 0.3, y + r * (0.28 + 0.12 * sip)
            cv.drawPath(path_from([("M", x + r * 0.05, y + r * 0.05), ("Q", x - r * 0.1, y - r * 0.45, hx, hy)],
                                  closed=False), paint(g, 1, stroke=r * 0.11))
            ellipse(cv, hx, hy, r * 0.11, r * 0.07, paint(g))
            circle(cv, hx - r * 0.02, hy - r * 0.02, r * 0.015, paint("#1A1A1A"))
            for (sx_, sy_) in ((0.22, 0.02), (0.36, 0.0), (0.48, 0.05)):
                circle(cv, x + r * sx_, y + r * sy_, r * 0.035, paint("#5E9A50"))


def sea_closeup(cv, t, k):
    """Full-screen close view of the sea surface: a drop rises; salt crystals stay behind."""
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=linear(0, 0, 0, H * 0.55, ["#6CC4F2", "#E0F4FF"])))
    sy = H * 0.62
    pth = skia.Path()
    pth.moveTo(0, H)
    for i in range(0, W + 40, 40):
        pth.lineTo(i, sy + math.sin(i * 0.012 + t * 2.2) * 18 + math.sin(i * 0.031 - t * 3) * 7)
    pth.lineTo(W, H)
    pth.close()
    cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=linear(0, sy - 20, 0, H, ["#4FA8DA", "#1E6FA8", "#0E3F66"])))
    for i in range(18):
        x = (i * 137 + t * 40) % W
        cv.drawLine(x - 30, sy + 30 + (i % 5) * 50, x + 30, sy + 30 + (i % 5) * 50, paint("#FFFFFF", 0.35, stroke=4))
    r = rng_for(17)
    for i in range(16):
        cx_, cy_ = r.uniform(500, 1400), sy + r.uniform(-6, 30)
        sz = r.uniform(18, 30)
        with at(cv, cx_, cy_ + math.sin(t * 2 + i) * 6, rot=r.uniform(0, 90)):
            rrect(cv, -sz / 2, -sz / 2, sz, sz, 3, paint("#FFFFFF", 0.95))
        if i % 3 == 0:
            star4(cv, cx_ + 10, cy_ - 14, 9 * (0.5 + 0.5 * math.sin(t * 5 + i)), "#FFFFFF", 0.9)
    rise = ease_out(k)
    mini_drop(cv, 960, sy - 20 - rise * 330, 170, t, alpha=1.0, face=True, happy=True)
    for j in range(5):
        ph = (t * 0.8 + j / 5) % 1
        circle(cv, 960 + math.sin(j * 2.1) * 60, sy - ph * 400 * rise, 12 + 20 * ph,
               paint("#FFFFFF", 0.35 * (1 - ph) * rise, blur=8))


def merge_pair(cv, x, y, t_local, t_merge, size=60, gap=120, face=True):
    """Two droplets slide together and merge into one bigger droplet at t_merge."""
    k = seg(t_local, t_merge - 0.8, t_merge)
    if t_local < t_merge:
        d = gap * (1 - ease_out(k))
        mini_drop(cv, x - d - size * 0.2, y, size, t_local, face=face, look=1)
        mini_drop(cv, x + d + size * 0.2, y, size, t_local, face=face, look=-1)
    else:
        w = seg(t_local, t_merge, t_merge + 0.35)
        sc = 1.26 * (1 + 0.18 * math.sin(math.pi * w) * (1 - w))
        mini_drop(cv, x, y, size * sc, t_local, face=face, happy=True)


def trickle(cv, t, k):
    """A thin stream running into the puddle from the left (world space, garden)."""
    if k <= 0:
        return
    pts = [(-120, 720), (150, 760), (380, 820), (600, 850)]
    n = int(3 + 40 * k)
    pth = skia.Path()
    for i in range(n + 1):
        u = i / 40
        x = lerp(pts[0][0], pts[-1][0], u)
        y = 720 + (850 - 720) * (u ** 0.8) + math.sin(u * 8 + t * 4) * 6
        (pth.moveTo if i == 0 else pth.lineTo)(x, y)
    cv.drawPath(pth, paint("#5DADE2", 0.9, stroke=26))
    cv.drawPath(pth, paint("#CFEFFF", 0.7, stroke=8))
