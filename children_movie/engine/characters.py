"""Parametric vector characters: PIP (raindrop), LENNY (ladybug), NIMBUS (cloud).

Each draw function takes a canvas positioned in world space and a state dict.
Origin is the character's base centre on the ground; up is negative y.
State keys are documented at the top of each function; missing keys use defaults.
"""
from __future__ import annotations

import math

import skia

from .common import clamp, lerp
from .gfx import (at, circle, col, ellipse, layer, linear, mix, paint, path_from, radial,
                  saved, star4)

NAVY = "#1B2A6B"


# ------------------------------------------------------------------ face parts
def eye(cv, x, y, rx, ry, iris_cols, look=(0, 0), blink=0.0, happy=0.0, iris_scale=0.72,
        pupil_scale=0.38, lid_color=None, lid=0.0, lid_tilt=0.0, white="#FFFFFF",
        line="#1B2A6B", shine=1.0, side=1):
    """Cartoon eye. blink/lid 0..1 close from the top; happy draws a ^ arc."""
    if happy > 0.5:
        pth = path_from([("M", x - rx * 0.9, y + ry * 0.15),
                         ("Q", x, y - ry * 0.95, x + rx * 0.9, y + ry * 0.15)], closed=False)
        cv.drawPath(pth, paint(line, 1, stroke=rx * 0.28))
        return
    close = clamp(max(blink, lid * 0.75))
    if close > 0.88:
        pth = path_from([("M", x - rx * 0.95, y), ("Q", x, y + ry * 0.35, x + rx * 0.95, y)],
                        closed=False)
        cv.drawPath(pth, paint(line, 1, stroke=rx * 0.22))
        return
    with saved(cv):
        oval = skia.Rect(x - rx, y - ry, x + rx, y + ry)
        clip = skia.Path()
        clip.addOval(oval)
        cv.clipPath(clip, doAntiAlias=True)
        cv.drawOval(oval, paint(white))
        lx, ly = look
        ir = min(rx, ry) * iris_scale
        ix, iy = x + lx * rx * 0.32, y + ly * ry * 0.28
        cv.drawCircle(ix, iy, ir, skia.Paint(AntiAlias=True, Shader=radial(
            ix, iy + ir * 0.35, ir * 1.25, iris_cols, [0, 0.6, 1])))
        cv.drawCircle(ix, iy, ir * pupil_scale / 0.72, paint("#0B0B14"))
        if shine > 0:
            cv.drawCircle(ix - ir * 0.38, iy - ir * 0.42, ir * 0.32, paint("#FFFFFF", 0.95 * shine))
            cv.drawCircle(ix + ir * 0.35, iy + ir * 0.35, ir * 0.13, paint("#FFFFFF", 0.8 * shine))
        if close > 0.01:
            lc = lid_color or white
            top = y - ry
            edge = top + 2 * ry * close
            tilt = lid_tilt * ry * 0.6 * side
            lidp = path_from([("M", x - rx * 1.2, top - 2), ("L", x + rx * 1.2, top - 2),
                              ("L", x + rx * 1.2, edge - tilt), ("L", x - rx * 1.2, edge + tilt)])
            cv.drawPath(lidp, paint(lc))
            cv.drawLine(x - rx * 1.2, edge + tilt, x + rx * 1.2, edge - tilt,
                        paint(line, 0.9, stroke=rx * 0.12))
    cv.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), paint(line, 0.55, stroke=rx * 0.06))


def mouth(cv, x, y, w, open_=0.0, smile=0.4, roundness=0.0, line="#1B2A6B",
          interior="#3B1430", tongue="#FF7A9A", lw=None, h_max=None):
    lw = lw or w * 0.15
    h_max = h_max or w * 0.95
    w_eff = w * (1 - 0.45 * roundness) * (1 + 0.12 * smile)
    h = open_ * h_max * (1 + 0.3 * roundness)
    if h < w * 0.07:
        pth = path_from([("M", x - w_eff / 2, y - smile * w * 0.05),
                         ("Q", x, y + smile * w * 0.38, x + w_eff / 2, y - smile * w * 0.05)],
                        closed=False)
        cv.drawPath(pth, paint(line, 1, stroke=lw))
        return
    top_y = y - smile * w * 0.06
    pth = path_from([("M", x - w_eff / 2, top_y),
                     ("Q", x, top_y + smile * w * 0.12 - h * 0.12, x + w_eff / 2, top_y),
                     ("Q", x + w_eff * 0.42, top_y + h * 1.15, x, top_y + h * 1.05),
                     ("Q", x - w_eff * 0.42, top_y + h * 1.15, x - w_eff / 2, top_y)])
    cv.drawPath(pth, paint(interior))
    with saved(cv):
        cv.clipPath(pth, doAntiAlias=True)
        ellipse(cv, x, top_y + h * 1.0, w_eff * 0.32, h * 0.42, paint(tongue))
    cv.drawPath(pth, paint(line, 1, stroke=lw * 0.8))


def blush(cv, x, y, rx, ry, a=0.5):
    ellipse(cv, x, y, rx, ry, paint("#FF8FA3", a, blur=rx * 0.35))


# ------------------------------------------------------------------ PIP
PIP_DEFAULT = dict(x=0, y=0, s=130, sq=1.0, lean=0.0, look=(0, 0), blink=0.0, smile=0.5,
                   mouth=0.0, mouth_o=0.0, brow_raise=0.0, brow_tilt=0.0, happy=0.0,
                   arms=(None, None), vapor=0.0, alpha=1.0, shadow=1.0, flip=False,
                   tear=0.0, glow=0.0, cheeks=0.55, wink=0.0)


def pip(cv, st: dict, t: float):
    """PIP: teardrop of sky-blue water, curl tip, inner bubble, navy eyes, nub arms."""
    s = {**PIP_DEFAULT, **st}
    R = s["s"] / 2.85
    v = clamp(s["vapor"])
    A = clamp(s["alpha"])
    if A <= 0.01:
        return
    sy = s["sq"]
    sx = 1 / math.sqrt(max(sy, 0.2))
    with at(cv, s["x"], s["y"]):
        if s["shadow"] > 0.01:
            ellipse(cv, 0, R * 0.02, R * 0.95 * sx, R * 0.2,
                    paint("#000000", 0.22 * s["shadow"] * A * (1 - v), blur=R * 0.12))
        with at(cv, 0, 0, rot=s["lean"], sx=sx * (-1 if s["flip"] else 1), sy=sy):
            body = path_from([("M", 0, -2.72 * R),
                              ("C", 0.34 * R, -2.25 * R, R, -1.78 * R, R, -1.0 * R),
                              ("C", R, -0.42 * R, 0.56 * R, 0, 0, 0),
                              ("C", -0.56 * R, 0, -R, -0.42 * R, -R, -1.0 * R),
                              ("C", -R, -1.78 * R, -0.34 * R, -2.25 * R, 0, -2.72 * R)])
            curl = path_from([("M", 0, -2.66 * R), ("Q", 0.02 * R, -3.08 * R, 0.4 * R, -3.02 * R),
                              ("Q", 0.6 * R, -2.96 * R, 0.52 * R, -2.78 * R)], closed=False)
            fill = radial(-0.3 * R, -1.45 * R, 1.95 * R,
                          ["#DDF4FF", "#86D0FF", "#3E9DE6", "#2777C4"], [0, 0.33, 0.8, 1])
            body_a = A * (0.96 - 0.62 * v)
            # glow behind (warm sun / magic moments)
            if s["glow"] > 0.01:
                circle(cv, 0, -1.2 * R, 1.9 * R, paint("#FFF3B0", 0.45 * s["glow"] * A, blur=R * 0.8))
            # vapor mist puffs
            if v > 0.01:
                for i in range(7):
                    ang = t * 0.6 + i * 0.9
                    mx = math.cos(ang) * R * (0.9 + 0.25 * math.sin(t * 0.8 + i))
                    my = -1.2 * R + math.sin(ang * 1.3) * R * 0.95
                    circle(cv, mx, my, R * (0.55 + 0.15 * math.sin(t + i)),
                           paint("#EAF7FF", 0.28 * v * A, blur=R * 0.4))
            with layer(cv, alpha=body_a, blur=v * R * 0.14):
                # arms behind body edges
                _pip_arms(cv, s, R, fill)
                cv.drawPath(body, skia.Paint(AntiAlias=True, Shader=fill))
                cv.drawPath(curl, skia.Paint(AntiAlias=True, Shader=fill,
                                             Style=skia.Paint.kStroke_Style,
                                             StrokeWidth=0.17 * R, StrokeCap=skia.Paint.kRound_Cap))
                with saved(cv):
                    cv.clipPath(body, doAntiAlias=True)
                    ellipse(cv, 0.12 * R, -0.3 * R, 0.62 * R, 0.24 * R,
                            paint("#C8EEFF", 0.45, blur=0.12 * R))      # refraction caustic
                    ellipse(cv, 0.55 * R, -1.0 * R, 0.5 * R, 1.1 * R,
                            paint("#1F63A8", 0.18, blur=0.25 * R))      # shade side
                cv.drawPath(body, paint("#2468B0", 0.55, stroke=0.045 * R))
                # specular highlights
                with at(cv, -0.5 * R, -1.58 * R, rot=-28):
                    ellipse(cv, 0, 0, 0.13 * R, 0.33 * R, paint("#FFFFFF", 0.9))
                circle(cv, -0.32 * R, -2.08 * R, 0.07 * R, paint("#FFFFFF", 0.85))
                # inner bubble
                bx = 0.44 * R + 0.05 * R * math.sin(t * 1.7)
                by = -0.56 * R + 0.06 * R * math.sin(t * 2.3)
                circle(cv, bx, by, 0.11 * R, paint("#FFFFFF", 0.75, stroke=0.03 * R))
                circle(cv, bx - 0.04 * R, by - 0.04 * R, 0.025 * R, paint("#FFFFFF", 0.9))
            face_a = A * (1 - 0.4 * v)
            with layer(cv, alpha=face_a):
                _pip_face(cv, s, R)


def _pip_arms(cv, s, R, fill):
    for side, ang in ((-1, s["arms"][0]), (1, s["arms"][1])):
        if ang is None:
            continue
        with at(cv, side * 0.86 * R, -0.95 * R, rot=-side * ang):
            rrp = skia.RRect.MakeRectXY(skia.Rect(-0.14 * R, -0.06 * R, 0.14 * R, 0.46 * R),
                                        0.14 * R, 0.14 * R)
            cv.drawRRect(rrp, skia.Paint(AntiAlias=True, Shader=fill))
            cv.drawRRect(rrp, paint("#2468B0", 0.5, stroke=0.035 * R))


def _pip_face(cv, s, R):
    lx, ly = s["look"]
    iris = ["#4A6BD6", "#24388F", NAVY]
    for side in (-1, 1):
        ex, ey = side * 0.36 * R, -1.08 * R - 0.05 * R * s["brow_raise"]
        eye(cv, ex, ey, 0.25 * R, 0.31 * R * (1 + 0.08 * s["brow_raise"]), iris, (lx, ly),
            blink=max(s["blink"], s["wink"] if side > 0 else 0.0), happy=s["happy"],
            lid_color="#8BD1FF", line="#1E4F96",
            shine=1 + 0.4 * s["tear"], side=side)
        # brows
        by = -1.5 * R - 0.1 * R * s["brow_raise"]
        tilt = s["brow_tilt"] * 0.12 * R          # >0 inner end up (worried)
        inner = ex - side * 0.14 * R
        outer = ex + side * 0.14 * R
        bp = path_from([("M", outer, by + 0.02 * R), ("Q", ex, by - 0.06 * R, inner, by - tilt)],
                       closed=False)
        cv.drawPath(bp, paint("#1F5FA8", 0.9, stroke=0.055 * R))
    if s["cheeks"] > 0:
        for side in (-1, 1):
            blush(cv, side * 0.62 * R, -0.74 * R, 0.16 * R, 0.09 * R, s["cheeks"])
    if s["tear"] > 0.05:
        tr = s["tear"]
        for side in (-1, 1):
            tx, ty = side * 0.55 * R, -0.95 * R + tr * 0.25 * R
            ellipse(cv, tx, ty, 0.05 * R, 0.08 * R, paint("#E6F8FF", 0.85 * tr))
    mouth(cv, 0, -0.66 * R, 0.3 * R, s["mouth"], s["smile"], s["mouth_o"], line="#1E4F96",
          lw=0.045 * R, h_max=0.3 * R)


# ------------------------------------------------------------------ LENNY
LENNY_DEFAULT = dict(x=0, y=0, s=140, sq=1.0, lean=0.0, look=(0, 0), blink=0.0, smile=0.4,
                     mouth=0.0, mouth_o=0.0, lid=0.0, lid_tilt=0.0, happy=0.0,
                     arms=("down", "down"), fly=0.0, flap_speed=7.0, wet=0.0, fog=0.0,
                     flip=False, shadow=1.0, glint=0.0, alpha=1.0, legs_walk=0.0)

ARM_POSES = {                      # (shoulder angle from down, elbow bend), degrees
    "down": (18, 12), "relaxed": (32, 25), "out": (80, 10), "up": (165, 0),
    "point": (98, -4), "point_up": (148, -8), "wave_a": (150, 35), "wave_b": (150, -5),
    "shrug": (100, -70), "cheer": (160, 15),
}
# Hand targets (in units of u, for the right side; mirrored for the left), solved with IK.
ARM_TARGETS = {
    "glasses": (0.5, -2.02), "cover": (0.2, -2.08), "chin": (0.12, -1.52),
    "scratch": (0.45, -2.5), "hug": (0.15, -1.05), "fold": (-0.25, -1.1),
    "hips": (0.95, -0.95), "heart": (0.12, -1.25),
}
L1, L2 = 0.38, 0.36
SHOULDER = (0.7, -1.42)


def _arm_points(pose, side, u, t):
    sx_, sy_ = side * SHOULDER[0] * u, SHOULDER[1] * u
    if isinstance(pose, str) and pose in ARM_TARGETS:
        tx, ty = ARM_TARGETS[pose]
        tx, ty = side * tx * u, ty * u
        dx, dy = tx - sx_, ty - sy_
        d = min(math.hypot(dx, dy), (L1 + L2) * u * 0.999)
        base = math.atan2(dy, dx)
        cos_a = clamp((L1 * L1 * u * u + d * d - L2 * L2 * u * u) / (2 * L1 * u * d), -1, 1)
        a = math.acos(cos_a)
        ang = base - side * a          # elbow bends outward/downward
        ex, ey = sx_ + math.cos(ang) * L1 * u, sy_ + math.sin(ang) * L1 * u
        k = d / math.hypot(dx, dy) if math.hypot(dx, dy) > 0 else 1
        return (sx_, sy_), (ex, ey), (sx_ + dx * k, sy_ + dy * k)
    if isinstance(pose, tuple):
        a1, a2 = pose
    elif pose == "wave":
        k = 0.5 + 0.5 * math.sin(t * 9)
        a, b = ARM_POSES["wave_a"], ARM_POSES["wave_b"]
        a1, a2 = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
    else:
        a1, a2 = ARM_POSES.get(pose, ARM_POSES["down"])
    r1, r2 = math.radians(a1), math.radians(a1 + a2)
    ex, ey = sx_ + side * math.sin(r1) * L1 * u, sy_ + math.cos(r1) * L1 * u
    return (sx_, sy_), (ex, ey), (ex + side * math.sin(r2) * L2 * u, ey + math.cos(r2) * L2 * u)


def lenny(cv, st: dict, t: float):
    """LENNY: cherry-red shell with seven black spots, black head, white cheek patches,
    amber eyes, round gold glasses, curly antennae, six legs."""
    s = {**LENNY_DEFAULT, **st}
    u = s["s"] / 3.1
    A = clamp(s["alpha"])
    if A <= 0.01:
        return
    fly = clamp(s["fly"])
    sy = s["sq"]
    sx = 1 / math.sqrt(max(sy, 0.2))
    with at(cv, s["x"], s["y"]):
        if s["shadow"] > 0.01:
            ellipse(cv, 0, 0.02 * u, 0.95 * u, 0.2 * u,
                    paint("#000000", 0.24 * s["shadow"] * A, blur=0.12 * u))
        with layer(cv, alpha=A):
            with at(cv, 0, 0, rot=s["lean"], sx=sx * (-1 if s["flip"] else 1), sy=sy):
                _lenny_body(cv, s, u, t, fly)


def _lenny_body(cv, s, u, t, fly):
    # wings (behind)
    if fly > 0.02:
        flap = math.sin(t * 2 * math.pi * s["flap_speed"])
        for side in (-1, 1):
            ang = side * (38 + 22 * flap) * fly
            with at(cv, side * 0.15 * u, -1.55 * u, rot=-ang - side * 90 + side * 90):
                with at(cv, side * 0.75 * u, -0.25 * u, rot=side * -35 - side * 20 * flap):
                    sh = linear(-0.8 * u, 0, 0.8 * u, 0, ["#FFFFFF", "#CFF6FF", "#E9D8FF"])
                    p = skia.Paint(AntiAlias=True, Shader=sh)
                    p.setAlphaf(0.6 * fly)
                    ellipse(cv, 0, 0, 0.95 * u, 0.36 * u, p)
                    ellipse(cv, 0, 0, 0.95 * u, 0.36 * u, paint("#6FB8D8", 0.65 * fly, stroke=0.03 * u))
                    cv.drawLine(-0.7 * u, 0, 0.7 * u, 0, paint("#9FD9F0", 0.35 * fly, stroke=0.015 * u))
    # legs (behind shell)
    lp = paint("#151515", 1, stroke=0.1 * u)
    walk = s["legs_walk"]
    for side in (-1, 1):
        for k, (hx, hy, fx, fy) in enumerate(((0.32, -0.3, 0.4, 0.0), (0.6, -0.42, 0.78, -0.02))):
            ph = math.sin(t * 12 + k * math.pi + (side > 0) * math.pi) * walk
            fx2 = lerp(fx, hx + 0.12, fly) + 0.06 * ph
            fy2 = lerp(fy, hy + 0.18, fly) - abs(ph) * 0.08
            kx, ky = (hx + fx2) / 2 + 0.08, (hy + fy2) / 2 - 0.05
            pth = path_from([("M", side * hx * u, hy * u), ("Q", side * kx * u, ky * u,
                                                            side * fx2 * u, fy2 * u)], closed=False)
            cv.drawPath(pth, lp)
            ellipse(cv, side * (fx2 + 0.04) * u, fy2 * u, 0.09 * u, 0.05 * u, paint("#151515"))
    # abdomen (visible when the shell opens to fly)
    if fly > 0.02:
        ellipse(cv, 0, -0.95 * u, 0.72 * u, 0.8 * u, skia.Paint(AntiAlias=True, Shader=radial(
            -0.2 * u, -1.2 * u, 0.9 * u, ["#4A4A4A", "#222222", "#111111"], [0, 0.6, 1])))
        for k in range(4):
            yk = (-1.35 + k * 0.28) * u
            cv.drawLine(-0.5 * u, yk, 0.5 * u, yk, paint("#3A3A3A", 0.8, stroke=0.03 * u))
    # shell
    pivot = (0, -1.72 * u)
    for side in (-1, 1):
        with saved(cv):
            cv.translate(*pivot)
            cv.rotate(-side * 15 * fly)
            cv.translate(-pivot[0], -pivot[1])
            half = skia.Path()
            half.addOval(skia.Rect(-0.92 * u, -1.83 * u, 0.92 * u, -0.07 * u))
            clip = skia.Path()
            clip.addRect(skia.Rect(0 if side > 0 else -2 * u, -3 * u, 2 * u if side > 0 else 0, 1 * u))
            with saved(cv):
                cv.clipPath(clip, doAntiAlias=True)
                cv.drawPath(half, skia.Paint(AntiAlias=True, Shader=radial(
                    -0.3 * u, -1.3 * u, 1.35 * u, ["#FF8F8F", "#E63946", "#B5172A", "#861020"],
                    [0, 0.35, 0.82, 1])))
                with saved(cv):
                    cv.clipPath(half, doAntiAlias=True)
                    for (sx_, sy_, r) in ((0.0, -1.5, 0.16), (0.46, -1.22, 0.17),
                                          (0.62, -0.74, 0.15), (0.33, -0.38, 0.14)):
                        if sx_ == 0.0:
                            circle(cv, 0, sy_ * u, r * u, paint("#161616"))
                        else:
                            circle(cv, side * sx_ * u, sy_ * u, r * u, paint("#161616"))
                    with at(cv, -0.45 * u, -1.32 * u, rot=-25):
                        ellipse(cv, 0, 0, 0.18 * u, 0.32 * u, paint("#FFFFFF", 0.42, blur=0.05 * u))
                cv.drawPath(half, paint("#6E0C18", 0.7, stroke=0.035 * u))
    if fly < 0.15:
        cv.drawLine(0, -1.78 * u, 0, -0.1 * u, paint("#5C0A12", 0.85, stroke=0.035 * u))
    # head
    hx, hy, hr = 0, -2.0 * u, 0.6 * u
    cv.drawCircle(hx, hy, hr, skia.Paint(AntiAlias=True, Shader=radial(
        -0.2 * u, -2.22 * u, 0.8 * u, ["#555555", "#2A2A2A", "#151515"], [0, 0.5, 1])))
    # antennae
    for side in (-1, 1):
        sw = 0.05 * u * math.sin(t * 2.1 + side)
        ex, ey = side * 0.5 * u + sw, -3.0 * u
        pth = path_from([("M", side * 0.16 * u, -2.5 * u),
                         ("Q", side * 0.22 * u, -2.98 * u, ex, ey)], closed=False)
        cv.drawPath(pth, paint("#151515", 1, stroke=0.06 * u))
        circle(cv, ex, ey, 0.09 * u, paint("#151515"))
        circle(cv, ex - 0.03 * u, ey - 0.03 * u, 0.025 * u, paint("#FFFFFF", 0.6))
    # cheek patches
    for side in (-1, 1):
        ellipse(cv, side * 0.43 * u, -1.8 * u, 0.12 * u, 0.16 * u, paint("#FFFFFF", 0.96))
    # eyes
    lx, ly = s["look"]
    for side in (-1, 1):
        eye(cv, side * 0.235 * u, -2.08 * u, 0.2 * u, 0.24 * u, ["#FFE08A", "#FFB703", "#D98500"],
            (lx, ly), blink=s["blink"], happy=s["happy"], lid=s["lid"], lid_tilt=s["lid_tilt"],
            lid_color="#2A2A2A", line="#0E0E0E", side=side)
    # glasses
    g = paint("#E3B341", 1, stroke=0.045 * u)
    for side in (-1, 1):
        cx = side * 0.235 * u
        if s["fog"] > 0.01:
            circle(cv, cx, -2.08 * u, 0.27 * u, paint("#F2F6F8", 0.6 * s["fog"]))
        circle(cv, cx, -2.08 * u, 0.27 * u, g)
        cv.drawLine(side * 0.5 * u, -2.12 * u, side * 0.6 * u, -2.2 * u, g)
    cv.drawPath(path_from([("M", -0.04 * u, -2.12 * u), ("Q", 0, -2.2 * u, 0.04 * u, -2.12 * u)],
                          closed=False), g)
    if s["glint"] > 0.01:
        k = clamp(s["glint"])
        with saved(cv):
            clip = skia.Path()
            clip.addCircle(-0.235 * u, -2.08 * u, 0.25 * u)
            cv.clipPath(clip, doAntiAlias=True)
            gx = lerp(-0.6, 0.15, k) * u
            cv.drawLine(gx, -1.8 * u, gx + 0.3 * u, -2.4 * u, paint("#FFFFFF", 0.85, stroke=0.07 * u))
    # mouth
    mouth(cv, 0, -1.66 * u, 0.27 * u, s["mouth"], s["smile"], s["mouth_o"], line="#9A9A9A",
          interior="#9E1236", tongue="#FF7A9A", lw=0.04 * u, h_max=0.24 * u)
    # arms (front legs)
    _lenny_arms(cv, s, u, t)
    # wet drips
    if s["wet"] > 0.01:
        w = s["wet"]
        for (dx, dy, r) in ((-0.5, -1.1, 0.07), (0.3, -0.7, 0.06), (0.55, -1.35, 0.05),
                            (-0.15, -2.4, 0.05), (0.25, -0.35, 0.05)):
            ellipse(cv, dx * u, dy * u, r * u, r * 1.4 * u, paint("#DFF4FF", 0.85 * w))
            circle(cv, (dx - 0.02) * u, (dy - 0.03) * u, r * 0.35 * u, paint("#FFFFFF", 0.9 * w))
        dy = (-1.55 + ((t * 0.9) % 1.0) * 0.9) * u
        ellipse(cv, 0.02 * u, dy, 0.05 * u, 0.075 * u, paint("#DFF4FF", 0.9 * w))


def _lenny_arms(cv, s, u, t):
    lp = paint("#151515", 1, stroke=0.11 * u)
    for side, pose in ((-1, s["arms"][0]), (1, s["arms"][1])):
        (sx_, sy_), (ex, ey), (hx, hy) = _arm_points(pose, side, u, t + (0.3 if side < 0 else 0))
        pth = path_from([("M", sx_, sy_), ("L", ex, ey), ("L", hx, hy)], closed=False)
        cv.drawPath(pth, lp)
        circle(cv, hx, hy, 0.095 * u, paint("#151515"))
        circle(cv, hx - 0.03 * u, hy - 0.03 * u, 0.025 * u, paint("#FFFFFF", 0.35))


# ------------------------------------------------------------------ NIMBUS
NIMBUS_DEFAULT = dict(x=0, y=0, s=700, grey=0.0, sag=0.0, look=(0, 0), blink=0.0, smile=0.6,
                      mouth=0.0, mouth_o=0.0, brow_raise=0.0, lid=0.38, alpha=1.0,
                      face=True, glitter=0.6, body=True, face_scale=1.0, happy=0.0, strain=0.0)

PUFFS = [(-0.38, -0.12, 0.15), (-0.2, -0.13, 0.17), (0.0, -0.13, 0.18), (0.2, -0.13, 0.17),
         (0.39, -0.12, 0.15), (-0.31, -0.29, 0.17), (-0.1, -0.34, 0.21), (0.13, -0.35, 0.21),
         (0.32, -0.28, 0.16), (-0.15, -0.5, 0.16), (0.08, -0.54, 0.18), (0.26, -0.44, 0.13),
         (-0.31, -0.42, 0.12)]


def nimbus(cv, st: dict, t: float):
    """NIMBUS: big flat-based cumulus with a kind face; whitens to slate grey as it fills."""
    s = {**NIMBUS_DEFAULT, **st}
    S = s["s"]
    A = clamp(s["alpha"])
    if A <= 0.01:
        return
    g = clamp(s["grey"])
    top_c = mix("#FFFFFF", "#9AA6B6", g)
    bot_c = mix("#D7E2EE", "#5E6B7D", g)
    with at(cv, s["x"], s["y"], sx=1 + 0.05 * s["sag"], sy=1 - 0.08 * s["sag"]):
        with layer(cv, alpha=A):
            if s["body"]:
                union = skia.Path()
                for i, (px, py, r) in enumerate(PUFFS):
                    rr = r * (1 + 0.018 * math.sin(t * 1.3 + i * 1.7))
                    union.addCircle(px * S, py * S, rr * S)
                with saved(cv):
                    clip = skia.Path()
                    clip.addRect(skia.Rect(-S, -S, S, 0))
                    cv.clipPath(clip, doAntiAlias=True)
                    # soft outer glow
                    cv.drawPath(union, paint(top_c, 0.55, blur=S * 0.03))
                    sh = linear(0, -0.75 * S, 0, 0, [top_c, top_c, bot_c], [0, 0.45, 1])
                    cv.drawPath(union, skia.Paint(AntiAlias=True, Shader=sh))
                    with saved(cv):
                        cv.clipPath(union, doAntiAlias=True)
                        for i, (px, py, r) in enumerate(PUFFS):
                            circle(cv, (px - r * 0.3) * S, (py - r * 0.35) * S, r * 0.55 * S,
                                   paint("#FFFFFF", 0.5 * (1 - 0.6 * g), blur=r * S * 0.35))
                        ellipse(cv, 0, -0.02 * S, 0.5 * S, 0.06 * S,
                                paint(mix("#B8C6D6", "#4C586A", g), 0.6, blur=0.03 * S))
                        if s["glitter"] > 0:
                            for i in range(14):
                                gx = ((i * 0.137 + 0.05) % 0.8 - 0.4) * S
                                gy = -((i * 0.291) % 0.55 + 0.05) * S
                                tw = 0.5 + 0.5 * math.sin(t * 3 + i * 2.1)
                                star4(cv, gx, gy, 0.012 * S * (0.6 + tw), "#FFFFFF",
                                      0.8 * tw * s["glitter"])
            if s["face"]:
                with at(cv, 0, 0, sx=s["face_scale"], sy=s["face_scale"]):
                    _nimbus_face(cv, s, S, g)


def _nimbus_face(cv, s, S, g):
    lx, ly = s["look"]
    lid_col = mix("#F4F8FC", "#A3AEBD", g)
    for side in (-1, 1):
        ex, ey = side * 0.115 * S, -0.31 * S - 0.01 * S * s["brow_raise"]
        eye(cv, ex, ey, 0.042 * S, 0.05 * S, ["#9FB4CC", "#6F86A3", "#4E6382"], (lx, ly),
            blink=s["blink"], happy=s["happy"], lid=s["lid"] + 0.25 * s["strain"],
            lid_tilt=0.35 * s["strain"], lid_color=lid_col, line="#5A6A80", side=side)
        by = -0.395 * S - 0.022 * S * s["brow_raise"] + 0.012 * S * s["sag"]
        for k in range(3):
            bx = ex + side * (k - 1) * 0.022 * S
            byk = by - (0.008 * S if k == 1 else 0) + side * (k - 1) * 0.006 * S * s["strain"]
            circle(cv, bx, byk, 0.019 * S, paint(mix("#E9EFF6", "#7E8A9A", g)))
            circle(cv, bx, byk, 0.019 * S, paint("#8A99AD", 0.35, stroke=0.003 * S))
        blush(cv, side * 0.2 * S, -0.22 * S, 0.035 * S, 0.02 * S, 0.35)
    mouth(cv, 0, -0.205 * S, 0.13 * S, s["mouth"], s["smile"], s["mouth_o"], line="#5A6A80",
          interior="#45546B", tongue="#F2A5B6", lw=0.007 * S, h_max=0.075 * S)


DRAW = {"pip": pip, "lenny": lenny, "nimbus": nimbus}
