"""Skia drawing helpers: colours, gradients, paints, blur layers, camera transforms."""
from __future__ import annotations

import contextlib
import math

import numpy as np
import skia

from .common import H, W, clamp, lerp


def hexc(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def col(c, a: float = 1.0) -> int:
    if isinstance(c, str):
        c = hexc(c)
    r, g, b = (int(clamp(v, 0, 255)) for v in c[:3])
    return skia.ColorSetARGB(int(clamp(a, 0, 1) * 255), r, g, b)


def mix(c1, c2, t: float):
    a, b = (hexc(c) if isinstance(c, str) else c for c in (c1, c2))
    return tuple(lerp(a[i], b[i], clamp(t)) for i in range(3))


def paint(c="#000000", a=1.0, stroke=0.0, cap="round", shader=None, blur=0.0,
          aa=True) -> skia.Paint:
    p = skia.Paint(AntiAlias=aa)
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(clamp(a))
    else:
        p.setColor(col(c, a))
    if stroke > 0:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap}[cap])
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0.05:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def radial(cx, cy, r, colors, stops=None, alpha=1.0):
    cols = [col(c, alpha) for c in colors]
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 0.01), cols, stops)


def linear(x0, y0, x1, y1, colors, stops=None, alpha=1.0):
    cols = [col(c, alpha) for c in colors]
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], cols, stops)


def ellipse(cv, cx, cy, rx, ry, p):
    cv.drawOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry), p)


def circle(cv, cx, cy, r, p):
    cv.drawCircle(cx, cy, r, p)


def rrect(cv, x, y, w, h, r, p):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), r, r), p)


def path_from(points, closed=True):
    """Build a path from a list of ops: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x,y) ('Q',x1,y1,x,y)."""
    pth = skia.Path()
    for op in points:
        k = op[0]
        if k == "M":
            pth.moveTo(*op[1:])
        elif k == "L":
            pth.lineTo(*op[1:])
        elif k == "C":
            pth.cubicTo(*op[1:])
        elif k == "Q":
            pth.quadTo(*op[1:])
    if closed:
        pth.close()
    return pth


@contextlib.contextmanager
def saved(cv):
    cv.save()
    try:
        yield cv
    finally:
        cv.restore()


@contextlib.contextmanager
def layer(cv, alpha=1.0, blur=0.0):
    """Offscreen layer composited with optional opacity and gaussian blur."""
    p = skia.Paint()
    if alpha < 0.999:
        p.setAlphaf(clamp(alpha))
    if blur > 0.05:
        p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    cv.saveLayer(None, p)
    try:
        yield cv
    finally:
        cv.restore()


@contextlib.contextmanager
def at(cv, x, y, rot=0.0, sx=1.0, sy=1.0):
    cv.save()
    cv.translate(x, y)
    if rot:
        cv.rotate(rot)
    if sx != 1.0 or sy != 1.0:
        cv.scale(sx, sy)
    try:
        yield cv
    finally:
        cv.restore()


class Cam:
    """Camera in world coordinates of a 1920x1080 stage. zoom=1 shows the full stage."""

    def __init__(self, cx=960.0, cy=540.0, zoom=1.0, rot=0.0):
        self.cx, self.cy, self.zoom, self.rot = cx, cy, zoom, rot

    def lerp(self, other: "Cam", t: float) -> "Cam":
        # interpolate zoom geometrically so pushes feel even
        z = math.exp(lerp(math.log(self.zoom), math.log(other.zoom), t))
        return Cam(lerp(self.cx, other.cx, t), lerp(self.cy, other.cy, t), z,
                   lerp(self.rot, other.rot, t))

    def for_layer(self, p: float) -> "Cam":
        return Cam(960 + (self.cx - 960) * p, 540 + (self.cy - 540) * p,
                   1 + (self.zoom - 1) * p, self.rot * p)

    def apply(self, cv):
        cv.translate(W / 2, H / 2)
        if self.rot:
            cv.rotate(self.rot)
        cv.scale(self.zoom, self.zoom)
        cv.translate(-self.cx, -self.cy)

    def dof_blur(self, p: float) -> float:
        """Depth-of-field blur for a background layer at parallax p."""
        if p >= 0.95:
            return 0.0
        return min(16.0, max(0.0, (self.zoom - 1.15) * 5.5 * (1 - p)))


@contextlib.contextmanager
def world(cv, cam: Cam, p: float = 1.0, dof: bool = True, extra_blur: float = 0.0):
    c = cam.for_layer(p)
    blur = (cam.dof_blur(p) if dof else 0.0) + extra_blur
    if blur > 0.3:
        with layer(cv, blur=blur):
            cv.save()
            c.apply(cv)
            try:
                yield cv
            finally:
                cv.restore()
    else:
        cv.save()
        c.apply(cv)
        try:
            yield cv
        finally:
            cv.restore()


_GRAIN: list = []


def grain_images(n=6, strength=9):
    if not _GRAIN:
        rng = np.random.default_rng(7)
        for _ in range(n):
            g = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
            rgba = np.zeros((H // 2, W // 2, 4), dtype=np.uint8)
            rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = g
            rgba[..., 3] = strength
            _GRAIN.append(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType))
    return _GRAIN


def finish(cv, frame: int, tint=None, tint_a=0.0, vignette=0.35, grain=True):
    """Grade: optional colour wash, vignette, film grain."""
    if tint is not None and tint_a > 0:
        p = paint(tint, tint_a)
        p.setBlendMode(skia.BlendMode.kSoftLight)
        cv.drawRect(skia.Rect(0, 0, W, H), p)
    if vignette > 0:
        sh = radial(W / 2, H / 2, W * 0.75, ["#000000", "#000000"], [0.55, 1.0], 1.0)
        p = skia.Paint(Shader=skia.GradientShader.MakeRadial(
            skia.Point(W / 2, H / 2), W * 0.72,
            [col("#000000", 0), col("#000000", vignette)], [0.55, 1.0]))
        cv.drawRect(skia.Rect(0, 0, W, H), p)
    if grain:
        img = grain_images()[frame % 6]
        cv.drawImageRect(img, skia.Rect(0, 0, W, H), skia.SamplingOptions())


def star4(cv, x, y, r, c="#FFFFFF", a=1.0, rot=0.0):
    """Four-point sparkle."""
    pth = skia.Path()
    k = r * 0.22
    pts = [(0, -r), (k, -k), (r, 0), (k, k), (0, r), (-k, k), (-r, 0), (-k, -k)]
    cs, sn = math.cos(rot), math.sin(rot)
    for i, (px, py) in enumerate(pts):
        X, Y = x + px * cs - py * sn, y + px * sn + py * cs
        (pth.moveTo if i == 0 else pth.lineTo)(X, Y)
    pth.close()
    cv.drawPath(pth, paint(c, a))
    circle(cv, x, y, r * 0.18, paint("#FFFFFF", a))


def font(size, family="Quicksand", bold=True):
    tf = skia.Typeface(family, skia.FontStyle.Bold() if bold else skia.FontStyle.Normal())
    return skia.Font(tf, size)


def text_center(cv, s, x, y, size, c="#FFFFFF", a=1.0, family="Quicksand", outline=None,
                outline_w=0.0, shadow=0.0):
    f = font(size, family)
    w = f.measureText(s)
    if shadow > 0:
        cv.drawString(s, x - w / 2 + shadow * 0.4, y + shadow, f, paint("#000000", 0.35 * a,
                                                                       blur=shadow * 0.6))
    if outline:
        cv.drawString(s, x - w / 2, y, f, paint(outline, a, stroke=outline_w))
    cv.drawString(s, x - w / 2, y, f, paint(c, a))
    return w
