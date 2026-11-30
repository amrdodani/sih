"""The 30 blocks of "Pip and the Vanishing Puddle": shots, staging, camera, effects and
sound-effect cues. Each block function maps block time tb (0..10 s) to a Scene.

Line timings come from editing/timeline.json (recorded dialogue); cut points below were
chosen against those timings.
"""
from __future__ import annotations

import math

from . import world as Wd
from .common import clamp, ease_in, ease_in_out, ease_out, lerp, seg, smooth
from .gfx import Cam
from .render import Scene

BLOCKS: dict = {}
SFX: dict = {}          # bid -> list of (time_in_block, name, params)


def block(bid, sfx=()):
    def deco(fn):
        BLOCKS[bid] = fn
        SFX[bid] = list(sfx)
        return fn
    return deco


def base_of(bid):
    return (int(bid[1:]) - 1) * 10.0


def shot(tb, cuts):
    """Return (shot_index, local_time, shot_duration) for cut times like [2.2, 4.6, 5.5]."""
    starts = [0.0] + list(cuts)
    ends = list(cuts) + [10.0]
    i = sum(1 for c in cuts if tb >= c)
    return i, tb - starts[i], ends[i] - starts[i]


def F(x, y, h, frac=0.5, up=0.55, dx=0.0, dy=0.0):
    """Camera framing a character standing at (x, y) of height h; frac = share of frame height."""
    return Cam(x + dx, y - h * up + dy, frac * 1080 / h)


def push(c0: Cam, c1: Cam, u):
    return c0.lerp(c1, ease_in_out(u))


def hop(t, period=0.55, height=24):
    ph = (t % period) / period
    return -abs(math.sin(math.pi * ph)) * height


def P(**k):
    return ("pip", k)


def L(**k):
    return ("lenny", k)


def N(**k):
    return ("nimbus", k)


def rain_fx(density=1.0, alpha=0.5):
    return lambda cv, t: Wd.rain(cv, t, density, alpha=alpha)


def rays(a=0.18):
    return lambda cv, t: Wd.god_rays(cv, t, a)


PUD = (960, 862)
HOME_PIP = (960, 872)
HOME_LEN = (1300, 885)


# =================================================================== ACT ONE
@block("B01", sfx=[(0.0, "rain_amb", {"dur": 10}), (0.1, "fall_whistle", {"dur": 2.2}),
                   (2.3, "plunk", {}), (2.32, "splash", {}), (2.6, "ripple", {}),
                   (2.75, "splash", {"gain": 0.5}), (7.3, "drip", {}), (8.5, "drip", {}),
                   (9.1, "pip_giggle", {})])
def B01(tb):
    base = base_of("B01")
    i, u, d = shot(tb, [2.2, 4.6, 5.5])
    P_ = {"variant": "rain", "puddle": 1.0, "ripples": [(base + 2.3, 940, 866, 420)]}
    wet = 1.0 if tb > 2.62 else 0.0
    len_st = dict(x=1420, y=885, s=150, wet=wet, fog=0.75 * wet, look=(-1, 0))
    if 2.6 < tb < 2.9:
        len_st.update(sq=0.86, arms=("cover", "cover"), mouth=0.5, mouth_o=1)
    fx_front = [lambda cv, t: Wd.splash(cv, 935, 866, base + 2.3, t, 1.3)]
    screen = [rain_fx(1.0)]
    if i == 0:
        y = lerp(-420, 860, ease_in(tb / 2.3))
        pip = dict(x=900, y=y, s=150, happy=1, smile=1, arms=(150, 150), shadow=0,
                   lean=12 * math.sin(tb * 7), sq=1.15)
        cam = Cam(900, min(y - 60, 700), 2.5)
        screen.append(lambda cv, t: Wd.speed_lines(cv, t, 0.25))
        return Scene("garden", P_, cam, [P(**pip)], screen=screen)
    if tb < 2.3:
        pip = dict(x=930, y=lerp(600, 860, (tb - 2.2) / 0.1), s=150, happy=1, shadow=0, sq=1.2)
    elif tb < 2.45:
        pip = dict(x=935, y=868, s=150, alpha=0.0)
    else:
        k = seg(tb, 2.45, 4.6)
        pip = dict(x=lerp(935, 1130, ease_in_out(k)), y=870 + 6 * math.sin(tb * 6), s=150,
                   sq=1 + 0.12 * math.sin(tb * 12) * (1 - k), lean=10, happy=1, mouth=0.35, smile=1,
                   arms=(110, 110))
    if i == 1:
        cam = push(Cam(1000, 760, 1.2), Cam(1020, 770, 1.3), u / d)
        return Scene("garden", P_, cam, [P(**pip), L(**len_st)], fx_front=fx_front, screen=screen)
    if i == 2:
        pip.update(x=1130 + 10 * math.sin(tb * 3))
        return Scene("garden", P_, F(1130, 870, 150, 0.42), [P(**pip)], fx_front=fx_front,
                     screen=screen)
    len_st.update(arms=("out", "out") if tb < 7.0 else (("glasses", "relaxed") if tb > 8.0 else ("hips", "hips")),
                  smile=-0.5, lean=-4)
    if tb > 8.0:
        len_st["fog"] = 0.75 * (1 - seg(tb, 8.0, 9.4))
    cam = push(F(1420, 885, 150, 0.58), F(1420, 885, 150, 0.66), u / d)
    return Scene("garden", P_, cam, [L(**len_st)], screen=screen)


@block("B02", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.0, "rain_amb", {"dur": 1.8, "fade": 1.5}),
                   (0.4, "sparkle", {}), (1.6, "sparkle", {}), (2.6, "shake", {}), (6.3, "boing", {"gain": 0.4}),
                   (7.0, "boing", {"gain": 0.4}), (7.7, "boing", {"gain": 0.4})])
def B02(tb):
    i, u, d = shot(tb, [3.5, 5.9])
    P_ = {"variant": "sun", "puddle": 1.0}
    wash = 1 - seg(tb, 0.0, 1.8)
    screen = [rays(0.22 * (1 - wash))]
    if wash > 0:
        screen.insert(0, lambda cv, t, a=wash: Wd.rain(cv, t, 0.6 * a, alpha=0.4 * a))
    grade = {"tint": "#5B6E85", "tint_a": 0.6 * wash}
    pip = dict(x=960, y=872 + hop(tb, 0.62, 26), s=145, smile=1, arms=(150, 150), look=(0.4, -0.2))
    wet = 1 - seg(tb, 3.0, 5.5)
    len_ = dict(x=1300, y=885, s=150, wet=wet, fog=0.75 * (1 - seg(tb, 4.0, 5.6)), look=(-1, 0))
    if 2.6 < tb < 3.1:
        len_.update(lean=12 * math.sin(tb * 60), sq=0.95)
    if i == 0:
        title_a = smooth(seg(tb, 0.8, 1.3)) * (1 - smooth(seg(tb, 3.0, 3.5)))
        screen.append(lambda cv, t, a=title_a: Wd.title_card(cv, a, t))
        fx = [lambda cv, t: Wd.sparkles(cv, 960, 860, t, 12, 300, 22)]
        return Scene("garden", P_, push(Cam(960, 640, 1.05), Cam(960, 660, 1.14), u / d),
                     [P(**pip), L(**len_)], fx_front=fx, screen=screen, grade=grade)
    if i == 1:
        len_.update(arms=("glasses", "relaxed") if tb > 3.9 else ("out", "out"), lid=0.35, smile=0.5)
        return Scene("garden", P_, F(1300, 885, 150, 0.55, dx=-20), [L(**len_)], screen=screen, grade=grade)
    pip.update(happy=1)
    len_.update(smile=0.6, lid=0.2, look=(-0.8, 0))
    fx = [lambda cv, t: Wd.sparkles(cv, 960, 860, t, 16, 380, 20, seed=8)]
    return Scene("garden", P_, push(Cam(1080, 800, 1.6), Cam(1090, 800, 1.75), u / d),
                 [P(**pip), L(**len_)], fx_front=fx, screen=screen, grade=grade)


FRIENDS = [(700, 875), (820, 905), (1180, 900), (1240, 870), (760, 845), (1120, 842)]


@block("B03", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.9, "fwip", {}), (1.9, "fwip", {}),
                   (2.2, "fwip", {"gain": 0.7}), (5.0, "fwip", {}), (6.4, "fwip", {}), (7.6, "fwip", {}),
                   (2.85, "sting", {})])
def B03(tb):
    base = base_of("B03")
    i, u, d = shot(tb, [1.6, 2.7, 4.4])
    lvl = lerp(0.8, 0.66, tb / 10)
    P_ = {"variant": "sun", "puddle": lvl}
    vanish = [0.9, 2.2, 5.0, 6.4, 7.6, 99]

    def friends(cv, t):
        tl = t - base
        for k, (fx_, fy) in enumerate(FRIENDS):
            a = 1 - seg(tl, vanish[k], vanish[k] + 0.5)
            if a > 0:
                Wd.mini_drop(cv, lerp(960, fx_, lvl / 0.8), fy - 40 * (1 - a), 46, t, alpha=a, look=0.5)
            if 0 < tl - vanish[k] < 1.6:
                Wd.wisps(cv, lerp(960, fx_, lvl / 0.8), fy - 20, t, 5, 30, 160, 0.6, seed=k, size=22)
    pip = dict(x=960, y=872, s=140, smile=-0.2, brow_raise=0.6, look=(math.sin(tb * 1.7), 0),
               flip=(int(tb * 1.2) % 2 == 1), arms=(60, 60))
    len_ = dict(x=1250, y=885, s=150, look=(-1, 0.3))
    if i == 0:
        return Scene("garden", P_, Cam(960, 840, 1.55), [P(**pip)], fx_back=[friends], screen=[rays(0.15)])
    if i == 1:
        return Scene("garden", P_, Cam(1180, 880, 4.2), [], fx_back=[friends], screen=[rays(0.12)])
    if i == 2:
        len_.update(mouth_o=0.9, arms=("cover", "out"), smile=-0.3)
        return Scene("garden", P_, F(1250, 885, 150, 0.6), [L(**len_)], screen=[rays(0.12)])
    pip.update(smile=-0.6, brow_tilt=0.8, brow_raise=0.2)
    len_.update(x=1220, arms=("chin", "relaxed"), smile=-0.4, look=(-1, 0))
    if tb > 8.6:
        pip.update(look=(1, 0), flip=False)
    cam = push(Cam(1080, 810, 2.0), Cam(1090, 815, 2.25), u / d)
    return Scene("garden", P_, cam, [P(**pip), L(**len_)], fx_back=[friends], screen=[rays(0.12)])


@block("B04", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.2, "steps", {"dur": 1.3}), (1.9, "glint", {}),
                   (3.0, "slurp", {}), (6.6, "cricket", {"dur": 2.0})])
def B04(tb):
    i, u, d = shot(tb, [1.6, 2.6, 4.8, 7.4])
    P_ = {"variant": "sun", "puddle": 0.64}
    lx = lerp(1320, 1180, ease_in_out(seg(tb, 0.0, 1.5)))
    len_ = dict(x=lx, y=885, s=150, legs_walk=1.0 if tb < 1.5 else 0.0, lid=0.35, smile=0.7,
                arms=("hips", "hips") if tb < 1.5 else ("hips", "point_up"), look=(-1, -0.2))
    pip = dict(x=900, y=872, s=140, smile=-0.1, brow_tilt=-0.4, look=(1, 0), arms=(None, None))
    if i == 0:
        return Scene("garden", P_, F(lx, 885, 150, 0.45, dx=-60), [P(**pip), L(**len_)], screen=[rays(0.12)])
    if i == 1:
        len_.update(arms=("hips", "glasses"), glint=seg(tb, 1.8, 2.2), lid=0.45)
        return Scene("garden", P_, F(1180, 885, 150, 1.5, up=0.72), [L(**len_)])
    if i == 2:
        len_.update(arms=("point_up", "out") if (tb % 0.8) < 0.4 else ("up", "point_up"), lid=0.2, smile=0.9)
        a = smooth(seg(tb, 2.7, 3.1))
        scr = [lambda cv, t, a=a: Wd.imagine_straw(cv, 1450, 330, 230, a, t)]
        return Scene("garden", P_, Cam(1100, 780, 1.5), [P(**pip), L(**len_)], screen=scr)
    if i == 3:
        pip.update(brow_tilt=-0.7, smile=-0.3, look=(0.8, -0.2), mouth_o=0.6 if tb > 5.6 else 0,
                   arms=(None, 150) if tb > 5.5 else (None, None))
        return Scene("garden", P_, push(F(900, 872, 140, 0.62), F(900, 872, 140, 0.7), u / d), [P(**pip)])
    pip.update(brow_tilt=-0.6, look=(1, 0))
    len_.update(arms=("hips", "hips"), lid=0.45, smile=0.9, lean=-5)
    return Scene("garden", P_, Cam(1040, 790, 2.0), [P(**pip), L(**len_)])


@block("B05", sfx=[(0.0, "birds_amb", {"dur": 10}), (3.0, "ticktock", {"dur": 3.8}), (2.9, "hmm", {}),
                   (7.2, "sparkle", {"gain": 0.5})])
def B05(tb):
    i, u, d = shot(tb, [1.4, 2.9, 7.0])
    P_ = {"variant": "sun", "puddle": 0.62}
    pip = dict(x=960, y=872, s=140, smile=0.6, brow_raise=0.5)
    if i == 0:
        pip.update(look=(lerp(1, 0, seg(tb, 0.2, 0.9)), 0), arms=(40, 40))
        return Scene("garden", P_, F(960, 872, 140, 0.5), [P(**pip)], screen=[rays(0.14)])
    if i == 1:
        k = ease_out(seg(tb, 1.4, 2.4))
        pip.update(look=(0, 0), s=140, brow_raise=1.0, arms=(70, 70))
        return Scene("garden", P_, F(960, 872, 140, lerp(0.62, 0.8, k), up=0.6), [P(**pip)], screen=[rays(0.14)])
    if i == 2:
        pip.update(lean=8 * math.sin(tb * 2.6), look=(0.3, -0.6), smile=0.2, arms=(None, 155))
        len_ = dict(x=1150, y=885, s=150, arms=("relaxed", "chin"), look=(-0.2, -0.7), lid=0.3,
                    lean=3 * math.sin(tb * 5))
        scr = [rays(0.12), lambda cv, t: Wd.think_dots(cv, 1010, 360, t), lambda cv, t: Wd.think_dots(cv, 1300, 330, t + 0.6)]
        return Scene("garden", P_, Cam(1060, 800, 2.1), [P(**pip), L(**len_)], screen=scr)
    g = seg(tb, 7.3, 9.5)
    pip.update(look=(lerp(0, 0.8, seg(tb, 7.2, 8.0)), lerp(0, -1, seg(tb, 7.2, 8.0))), glow=0.5 * g,
               brow_raise=0.8, smile=0.4)
    return Scene("garden", P_, push(F(960, 872, 140, 0.75, up=0.62), F(960, 872, 140, 0.85, up=0.64), u / d),
                 [P(**pip)], screen=[rays(0.18 + 0.2 * g)])


@block("B06", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.0, "warm_hum", {"dur": 4.0}),
                   (1.4, "sparkle", {}), (1.9, "sparkle", {}), (2.7, "whoosh_up", {}), (5.7, "sparkle", {}),
                   (6.8, "boing", {"gain": 0.4}), (7.6, "boing", {"gain": 0.4}), (8.4, "boing", {"gain": 0.4})])
def B06(tb):
    i, u, d = shot(tb, [1.4, 2.6, 3.9, 5.6])
    P_ = {"variant": "sun", "puddle": 0.6}
    rise = 40 * ease_in_out(seg(tb, 2.7, 3.9)) + 90 * ease_in_out(seg(tb, 5.6, 10))
    pip = dict(x=960, y=872 - rise, s=140, glow=0.8, smile=0.9, shadow=1 - rise / 160, arms=(30, 30))
    sp = [lambda cv, t: Wd.sparkles(cv, 960, 800 - rise, t, 14, 110, 18)]
    if i == 0:
        pip.update(happy=1)
        return Scene("garden", P_, F(960, 872, 140, 0.62), [P(**pip)], fx_front=sp, screen=[rays(0.4)])
    if i == 1:
        pip.update(happy=1 if tb < 2.0 else 0)
        return Scene("garden", P_, F(960, 872, 140, 1.35, up=0.62), [P(**pip)], fx_front=sp, screen=[rays(0.35)])
    if i == 2:
        pip.update(brow_raise=1.0, mouth_o=0.6, look=(0, 0.6), arms=(70, 70))
        return Scene("garden", P_, F(960, 872, 140, 0.45, up=0.65), [P(**pip)], fx_front=sp, screen=[rays(0.3)])
    len_ = dict(x=1180, y=885, s=150, arms=("point", "cover") if i == 3 else ("up", "up"), mouth_o=0.8,
                look=(-1, -0.5), smile=-0.3)
    if i == 3:
        return Scene("garden", P_, F(1180, 885, 150, 0.6, dx=-30), [L(**len_)], screen=[rays(0.2)])
    len_.update(y=885 + hop(tb, 0.8, 50))
    pip.update(brow_raise=0.8, smile=0.8, mouth_o=0.4, arms=(100, 100))
    return Scene("garden", P_, push(Cam(1070, 760, 1.7), Cam(1060, 720, 1.6), u / d), [P(**pip), L(**len_)],
                 fx_front=sp, screen=[rays(0.25)])


# =================================================================== ACT TWO
@block("B07", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.3, "shimmer_up", {"dur": 2.4}), (0.6, "fizz", {}),
                   (2.5, "shimmer_up", {"dur": 2.0}), (7.6, "pip_giggle", {}), (7.2, "sparkle", {})])
def B07(tb):
    i, u, d = shot(tb, [2.4, 4.6, 6.6])
    P_ = {"variant": "sun", "puddle": 0.58}
    v = ease_in_out(seg(tb, 0.3, 2.2))
    if i == 0:
        pip = dict(x=960, y=740 - 40 * u / d, s=140, vapor=v, smile=0.9, brow_raise=0.9, mouth_o=0.3,
                   shadow=0, arms=(60, 60))
        w = [lambda cv, t: Wd.wisps(cv, 960, 760, t, 10, 90, 300, 0.6)]
        return Scene("garden", P_, F(960, 740, 140, 0.55), [P(**pip)], fx_front=w, screen=[rays(0.25)])
    if i == 1:
        y = lerp(700, 260, ease_in_out(u / d))
        pip = dict(x=1000, y=y, s=200, vapor=0.85, smile=0.9, shadow=0, arms=(140, 140), glow=0.7)
        w = [lambda cv, t, y=y: Wd.wisps(cv, 1000, y + 40, t, 12, 120, 300, 0.55),
             lambda cv, t, y=y: Wd.sparkles(cv, 1000, y - 120, t, 12, 160, 20)]
        return Scene("garden", P_, Cam(1000, 520, 1.1), [P(**pip)], fx_front=w, screen=[rays(0.35)])
    if i == 2:
        len_ = dict(x=1180, y=885, s=150, flip=(int(tb * 2.5) % 2 == 1), look=(math.sin(tb * 4), -0.4),
                    arms=("out", "out"), mouth_o=0.6, smile=-0.4)
        return Scene("garden", P_, F(1180, 885, 150, 0.55), [L(**len_)], screen=[rays(0.2)])
    pip = dict(x=1000, y=640, s=140, vapor=1, smile=1, wink=1 if 7.4 < tb < 8.2 else 0, shadow=0, arms=(None, 120))
    sp = [lambda cv, t: Wd.sparkles(cv, 1000, 560, t, 10, 120, 16)]
    return Scene("garden", P_, F(1000, 640, 140, 1.0, up=0.6), [P(**pip)], fx_front=sp, screen=[rays(0.2)])


@block("B08", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.05, "swish", {}), (0.35, "swish", {}),
                   (0.95, "boing", {}), (4.6, "lenny_laugh", {}), (5.3, "pip_giggle", {}),
                   (8.4, "shimmer_up", {"dur": 1.5})])
def B08(tb):
    i, u, d = shot(tb, [0.9, 1.6, 3.3, 5.2])
    P_ = {"variant": "sun", "puddle": 0.56}
    lx = 1150
    len_ = dict(x=lx, y=885, s=150, look=(1, -0.3))
    if i == 0:
        len_.update(arms=("up", "out") if (tb % 0.3) < 0.15 else ("out", "up"), look=(1, -0.6))
        pip = dict(x=lx - 150, y=760, s=130, vapor=1, alpha=smooth(seg(tb, 0.3, 0.6)), shadow=0, smile=1,
                   arms=(150, 150), mouth_o=0.4)
        return Scene("garden", P_, Cam(lx - 60, 800, 2.1), [P(**pip), L(**len_)], screen=[rays(0.15)])
    if i == 1:
        len_.update(y=885 - 110 * math.sin(math.pi * seg(tb, 0.9, 1.5)), arms=("up", "up"), mouth=0.9,
                    mouth_o=1, sq=1.15, look=(0, -0.3))
        pip = dict(x=lx - 220, y=760, s=130, vapor=1, shadow=0, happy=1, smile=1)
        return Scene("garden", P_, Cam(lx - 80, 760, 1.4), [P(**pip), L(**len_)], screen=[rays(0.15)])
    if i == 2:
        pip = dict(x=lx - 150, y=760, s=130, vapor=1, shadow=0, smile=0.9, arms=(None, 100), look=(1, 0))
        return Scene("garden", P_, F(lx - 150, 760, 130, 0.62), [P(**pip)],
                     fx_front=[lambda cv, t: Wd.sparkles(cv, lx - 150, 690, t, 8, 90, 14)], screen=[rays(0.15)])
    if i == 3:
        len_.update(arms=("heart", "heart") if tb < 4.5 else ("relaxed", "relaxed"), look=(-1, -0.2),
                    happy=1 if tb > 4.55 else 0, smile=0.9 if tb > 4.55 else -0.3,
                    mouth=0.5 if tb > 4.55 else None)
        if len_["mouth"] is None:
            del len_["mouth"]
        return Scene("garden", P_, F(lx, 885, 150, 0.58, dx=-20), [L(**len_)], screen=[rays(0.15)])
    py = lerp(760, 560, ease_in_out(seg(tb, 7.5, 10)))
    pip = dict(x=lx - 170, y=py, s=130, vapor=1, shadow=0, happy=1 if tb < 6.6 else 0, smile=1,
               mouth=0.4 if tb < 6.6 else 0, arms=(150, 150) if tb > 7.0 else (60, 60), look=(1, 0.4))
    len_.update(happy=1 if tb < 6.6 else 0, smile=0.9, look=(-0.7, -0.8), arms=("relaxed", "relaxed"),
                mouth=0.45 if tb < 6.6 else 0)
    return Scene("garden", P_, push(Cam(lx - 80, 780, 1.8), Cam(lx - 80, 700, 1.6), u / d),
                 [P(**pip), L(**len_)], screen=[rays(0.18)])


@block("B09", sfx=[(0.0, "birds_amb", {"dur": 10}), (1.7, "click", {}), (2.4, "buzz", {"dur": 7.6}),
                   (5.0, "whoosh_up", {})])
def B09(tb):
    i, u, d = shot(tb, [1.5, 2.6, 4.8])
    P_ = {"variant": "sun", "puddle": 0.55}
    len_ = dict(x=1100, y=885, s=150, look=(0, -0.8), lid=0.2, lid_tilt=-0.6, smile=0.3, arms=("hips", "hips"))
    trail = lambda cv, t, y=200: Wd.sparkles(cv, 1000, y, t, 10, 140, 18)
    if i == 0:
        return Scene("garden", P_, F(1100, 885, 150, 0.7, up=0.68), [L(**len_)], screen=[rays(0.2)])
    if i == 1:
        len_.update(fly=ease_out(seg(tb, 1.6, 2.4)), arms=("relaxed", "relaxed"), shadow=1)
        return Scene("garden", P_, F(1100, 885, 150, 0.95, up=0.55), [L(**len_)], screen=[rays(0.2)])
    if i == 2:
        k = seg(tb, 2.6, 4.8)
        len_.update(fly=1, y=885 - 240 * ease_in(k), lean=8 * math.sin(tb * 9), shadow=1 - k,
                    arms=("out", "out"), look=(0, -1))
        return Scene("garden", P_, Cam(1100, 760 - 100 * k, 1.6), [L(**len_)],
                     fx_front=[lambda cv, t: trail(cv, t, 420)], screen=[rays(0.2)])
    k = ease_in_out(u / d)
    cy = lerp(600, -500, k)
    len_.update(fly=1, y=cy + 140, x=1050 + 40 * math.sin(tb * 2), shadow=0, arms=("out", "out"),
                look=(0, -1), lean=6 * math.sin(tb * 7))
    pip = dict(x=1000, y=cy - 220, s=120, vapor=1, shadow=0, smile=1, arms=(150, 150))
    pip.update(y=cy - 130, s=130)
    len_.update(y=cy + 110)
    return Scene("garden", P_, Cam(1010, cy, 1.55), [P(**pip), L(**len_)],
                 fx_front=[lambda cv, t, cy=cy: Wd.sparkles(cv, 1000, cy - 190, t, 10, 110, 18)],
                 screen=[rays(0.25)])


@block("B10", sfx=[(0.0, "birds_amb", {"dur": 10, "gain": 0.6}), (0.0, "buzz", {"dur": 1.2}),
                   (1.25, "tap", {}), (2.0, "clink", {}), (5.0, "drip_roll", {}), (7.5, "clink", {"gain": 0.6})])
def B10(tb):
    i, u, d = shot(tb, [1.3, 2.6, 4.4])
    land = seg(tb, 0.0, 1.2)
    P_ = {"condense": 1.0, "roll": seg(tb, 5.0, 8.0) if tb > 5.0 else None}
    len_ = dict(x=lerp(300, 820, ease_out(land)), y=lerp(700, 1000, ease_out(land)), s=170,
                fly=1 - seg(tb, 1.0, 1.3), look=(1, -0.2), shadow=seg(tb, 0.9, 1.2),
                arms=("point", "relaxed") if tb > 0.5 else ("out", "out"))
    len_["flip"] = False
    pip = dict(x=640, y=860 + 10 * math.sin(tb * 2), s=140, vapor=1, shadow=0, look=(1, -0.2), smile=0.5)
    if i == 0:
        return Scene("table", P_, Cam(960, 700, 1.0), [P(**pip), L(**len_)])
    if i == 1:
        return Scene("table", P_, Cam(1180, 760, 2.6), [],
                     fx_front=[lambda cv, t: Wd.sparkles(cv, 1180, 760, t, 8, 160, 14)])
    if i == 2:
        len_.update(x=820, y=1000)
        pip.update(brow_tilt=-0.4, smile=0.1, look=(0.6, 0.2), arms=(None, 140))
        return Scene("table", P_, Cam(760, 860, 1.9), [P(**pip), L(**len_)])
    len_.update(x=560, y=1060, s=330, look=(1, -0.3 + 0.4 * seg(tb, 5.2, 8)), arms=("relaxed", "relaxed"),
                blur=3.0)
    pip.update(x=900, y=820, s=140, look=(1, 0.2))
    return Scene("table", P_, push(Cam(1020, 760, 1.35), Cam(1060, 760, 1.45), u / d), [P(**pip), L(**len_)])


@block("B11", sfx=[(0.0, "birds_amb", {"dur": 10, "gain": 0.5}), (4.1, "ding", {}), (4.45, "ding", {}),
                   (8.5, "drip_roll", {})])
def B11(tb):
    i, u, d = shot(tb, [1.8, 3.9, 8.4])
    P_ = {"condense": 1.0, "roll": seg(tb, 8.4, 10.0) if tb >= 8.4 else None}
    len_ = dict(x=820, y=1000, s=170, arms=("fold", "fold"), lid=0.45, smile=0.5, look=(-0.6, 0))
    pip = dict(x=620, y=860, s=140, vapor=1, shadow=0, smile=0.8, look=(1, 0))
    if i == 0:
        return Scene("table", P_, F(820, 1000, 170, 0.6, dx=20), [L(**len_)])
    if i == 1:
        pip.update(lean=10 * math.sin(tb * 9) if tb < 2.7 else 0, arms=(None, 120) if tb > 2.8 else (None, None))
        return Scene("table", P_, F(620, 860, 140, 0.62), [P(**pip)])
    if i == 2:
        pip.update(look=(0, 0), arms=(110, 110) if tb < 5.4 else (40, 40), smile=0.9)
        len_.update(look=(0, 0), arms=("point_up", "relaxed") if tb > 5.8 else ("fold", "fold"), lid=0.2)
        scr = []
        if tb > 5.5:
            scr = [lambda cv, t: Wd.think_dots(cv, 1210, 400, t)]
        return Scene("table", P_, Cam(760, 850, 1.75), [P(**pip), L(**len_)], screen=scr)
    return Scene("table", P_, Cam(1250, 700, 2.4), [])


@block("B12", sfx=[(0.0, "birds_amb", {"dur": 10, "gain": 0.5}), (2.4, "plink", {}), (2.75, "plink", {}),
                   (3.05, "plink", {}), (3.4, "plink", {}), (3.7, "plink", {}), (4.0, "plink", {}),
                   (6.45, "chime", {}), (8.6, "glint", {})])
def B12(tb):
    base = base_of("B12")
    i, u, d = shot(tb, [2.2, 4.4, 6.6])
    cond = 0.25 + 0.75 * seg(tb, 2.2, 4.3) if tb >= 2.2 else 0.25
    P_ = {"condense": cond}
    if i in (0, 1):
        def w(cv, t):
            tl = t - base
            for k in range(8):
                ph = (tl * 0.35 + k / 8) % 1.0
                x = lerp(780, 1080, ph)
                y = 640 + math.sin(k * 1.7 + tl) * 120 + (k - 4) * 25
                Wd.circle(cv, x, y, 30 + 10 * math.sin(k), Wd.paint("#FFFFFF", 0.45 * math.sin(math.pi * ph), blur=14))
        cam = Cam(1090, 640, 3.4) if i == 0 else push(Cam(1110, 650, 4.0), Cam(1120, 650, 4.6), u / d)
        return Scene("table", P_, cam, [], fx_front=[w], grade={"tint": "#7FC8FF", "tint_a": 0.25})
    pip = dict(x=640, y=860, s=140, vapor=1, shadow=0, smile=1, arms=(130, 70), glow=0.4, look=(0.2, 0))
    if i == 2:
        return Scene("table", P_, F(640, 860, 140, 0.68), [P(**pip)],
                     fx_front=[lambda cv, t: Wd.sparkles(cv, 640, 790, t, 10, 110, 16)])
    len_ = dict(x=820, y=1000, s=170, look=(-0.6, -0.1), smile=0.9 if tb > 7.4 else 0.2,
                mouth_o=1, glint=seg(tb, 8.5, 8.9), lean=4 * math.sin(tb * 6) if tb > 7.6 else 0,
                arms=("relaxed", "glasses") if tb > 8.4 else ("relaxed", "relaxed"))
    return Scene("table", P_, F(820, 1000, 170, 0.62), [L(**len_)])


@block("B13", sfx=[(0.0, "wind_amb", {"dur": 10}), (0.0, "buzz", {"dur": 10, "gain": 0.5}),
                   (3.15, "pop", {}), (4.7, "pops", {"dur": 3.5})])
def B13(tb):
    base = base_of("B13")
    i, u, d = shot(tb, [1.3, 2.7, 4.4])
    P_ = {"alt": 0.45 + 0.4 * tb / 10, "cool": 0.3 + 0.5 * tb / 10}
    len_ = dict(x=1150, y=620, s=150, fly=1, shadow=0, look=(-0.6, 0))
    vap = 1 - smooth(seg(tb, 2.9, 3.3))
    pip = dict(x=880, y=560, s=110, vapor=vap, shadow=0, smile=0.9, arms=(80, 80))
    if i == 0:
        len_.update(y=lerp(900, 620, ease_out(u / d)))
        return Scene("skyclimb", P_, Cam(), [P(**pip), L(**len_)], screen=[rays(0.2)])
    if i == 1:
        len_.update(x=1150 + 3 * math.sin(tb * 70), arms=("hug", "hug"), smile=-0.3, mouth_o=0.4)
        return Scene("skyclimb", P_, F(1150, 620, 150, 0.6), [L(**len_)])
    if i == 2:
        pip.update(brow_raise=0.8, mouth_o=0.4)
        fx = [lambda cv, t: Wd.sparkles(cv, 880, 500, t, 10, 90, 16)]
        return Scene("skyclimb", P_, F(880, 560, 110, 0.75, up=0.6), [P(**pip)], fx_front=fx)

    def gather(cv, t):
        tl = t - base
        for k in range(26):
            appear = 4.5 + k * 0.17
            if tl < appear:
                continue
            a = smooth(seg(tl, appear, appear + 0.3))
            ang = k * 2.4 + tl * 0.25
            rr = 160 + (k % 6) * 55
            x = 1000 + math.cos(ang) * rr * 1.5
            y = 600 + math.sin(ang) * rr * 0.6
            Wd.mini_drop(cv, x, y, 44 + (k % 3) * 8, t, alpha=a, happy=(k % 2 == 0))
        mist = seg(tl, 5.0, 10)
        for k in range(6):
            Wd.soft_cloud(cv, 400 + k * 230, 700 + math.sin(k) * 80, 300, "#FFFFFF", 0.35 * mist)
    pip.update(arms=(150, 150), happy=1 if tb > 6.6 else 0, x=900)
    len_.update(x=1100, look=(-0.3, 0.2), smile=0.8)
    return Scene("skyclimb", P_, push(Cam(1000, 600, 1.15), Cam(1000, 600, 1.35), u / d),
                 [P(**pip), L(**len_)], fx_back=[gather])


# =================================================================== ACT THREE
@block("B14", sfx=[(0.0, "cloud_amb", {"dur": 10}), (0.0, "buzz", {"dur": 10, "gain": 0.35}),
                   (1.3, "rumble", {}), (1.35, "whoosh_soft", {}), (6.2, "gulp", {})])
def B14(tb):
    i, u, d = shot(tb, [1.2, 2.4, 4.6])
    P_ = {"grey": 0.0, "droplets": 0.8}
    pip = dict(x=880, y=640, s=120, shadow=0, look=(0.5, -0.4), smile=0.4)
    len_ = dict(x=1040, y=660, s=130, fly=1, shadow=0, look=(-0.4, -0.4))
    if i == 0:
        return Scene("cloud", P_, push(Cam(960, 560, 1.0), Cam(960, 560, 1.3), u / d), [P(**pip), L(**len_)])
    if i == 1:
        nb = dict(x=960, y=1700, s=5200, body=False, lid=0.38, blink=1 - ease_out(seg(tb, 1.3, 2.1)),
                  look=(0, 0.3), smile=0.6)
        return Scene("cloud", P_, Cam(960 - 5200 * 0.115, 1700 - 5200 * 0.31, 1.0), [N(**nb)])
    if i == 2:
        nb = dict(x=960, y=1250, s=2400, body=True, alpha=0.85, smile=0.8, look=(0, 0.4), glitter=0.4)
        return Scene("cloud", P_, push(Cam(960, 560, 1.0), Cam(960, 560, 1.08), u / d), [N(**nb)])
    pip.update(x=920, y=700, mouth_o=0.8, brow_raise=1.0, arms=(70, 70), look=(0.2, -0.6),
               smile=0.7 if tb > 6.8 else 0.2)
    len_.update(x=1050, y=715, arms=("hug", "cover") if tb < 6.6 else ("relaxed", "relaxed"),
                look=(-0.2, -0.7), smile=0.6 if tb > 7.2 else -0.2, mouth_o=0.6)
    return Scene("cloud", P_, push(Cam(985, 600, 2.2), Cam(985, 600, 2.4), u / d), [P(**pip), L(**len_)])


@block("B15", sfx=[(0.0, "cloud_amb", {"dur": 10}), (0.0, "buzz", {"dur": 10, "gain": 0.35}),
                   (2.35, "rumble", {"gain": 0.7}), (4.3, "twinkles", {"dur": 2.3}), (8.0, "pip_giggle", {})])
def B15(tb):
    i, u, d = shot(tb, [2.0, 4.2, 6.6])
    P_ = {"grey": 0.0, "droplets": 1.0}
    if i == 0:
        pip = dict(x=900, y=700, s=130, shadow=0, arms=(None, 95), look=(1, -0.2), smile=0.8, brow_raise=0.6)
        poke = 18 * max(0.0, math.sin(tb * 5))
        fx = [lambda cv, t: Wd.circle(cv, 1060 + poke * 0.3, 640, 110, Wd.paint("#FFFFFF", 0.9, blur=20))]
        return Scene("cloud", P_, F(950, 700, 130, 0.55), [P(**pip)], fx_back=fx)
    if i == 1:
        nb = dict(x=960, y=1250, s=2400, alpha=0.9, happy=1 if tb < 3.0 else 0, smile=1.0, look=(0, 0.4),
                  glitter=0.5)
        return Scene("cloud", P_, Cam(960, 560, 1.0 + 0.02 * math.sin(tb * 6)), [N(**nb)])
    if i == 2:
        def friends(cv, t):
            for k in range(14):
                x = 200 + k * 120
                y = 560 + math.sin(k * 1.3 + t * 1.2) * 160
                Wd.mini_drop(cv, x, y, 50, t, happy=(k % 2 == 0))
        P2 = {"grey": 0.0, "droplets": 2.0}
        return Scene("cloud", P2, push(Cam(860, 560, 1.0), Cam(1060, 560, 1.05), u / d), [], fx_back=[friends])
    len_ = dict(x=1000, y=720, s=150, fly=1, shadow=0, mouth=0.55, mouth_o=0.2, smile=0.2,
                look=(0, -0.5))
    if tb > 7.8:
        len_.update(mouth=0.0, smile=-0.6, lid=0.3, look=(-0.6, 0))
    return Scene("cloud", P_, F(1000, 720, 150, 0.6), [L(**len_)])


@block("B16", sfx=[(0.0, "ocean_amb", {"dur": 10}), (0.0, "buzz", {"dur": 6.0, "gain": 0.3}),
                   (6.3, "shimmer_up", {"dur": 2.5})])
def B16(tb):
    i, u, d = shot(tb, [1.4, 3.6, 6.0])
    nb = dict(x=1400, y=1000, s=900, glitter=0.3, look=(-0.8, 0))
    len_ = dict(x=700, y=930, s=170, look=(1, 0), arms=("relaxed", "relaxed"))
    pip = dict(x=520, y=925, s=140, look=(1, -0.2), smile=0.6)
    if i == 0:
        return Scene("ocean", {}, Cam(960, 560, 1.0), [P(**pip), L(**len_), N(**nb)])
    if i == 1:
        len_.update(arms=("relaxed", "scratch"), look=(0.6, -0.3), smile=-0.3, lid_tilt=0.3)
        return Scene("ocean", {}, F(700, 930, 170, 0.6), [L(**len_)])
    if i == 2:
        nb.update(smile=0.8)
        return Scene("ocean", {}, Cam(1380, 760, 2.0), [N(**nb)])
    k = seg(tb, 6.4, 9.6)
    return Scene("ocean", {}, Cam(), [], screen=[lambda cv, t, k=k: Wd.sea_closeup(cv, t, k)], grade={"vignette": 0.25})


@block("B17", sfx=[(0.0, "cloud_amb", {"dur": 10}), (1.3, "bloop", {}), (2.25, "bloop", {}),
                   (2.65, "bloop", {}), (3.05, "bloop", {}), (5.2, "chime", {}), (6.5, "sparkle", {})])
def B17(tb):
    base = base_of("B17")
    i, u, d = shot(tb, [1.8, 3.3, 5.0])
    P_ = {"grey": 0.05, "droplets": 0.7}
    if i == 0:
        fx = [lambda cv, t: Wd.merge_pair(cv, 960, 640, t - base, 1.3, size=150, gap=260)]
        return Scene("cloud", P_, Cam(960, 560, 1.0), [], fx_back=fx)
    if i == 1:
        def chain(cv, t):
            tl = t - base
            for k, (x, y, tm) in enumerate(((600, 520, 2.25), (1320, 560, 2.65), (820, 820, 3.05),
                                            (1180, 860, 3.5))):
                Wd.merge_pair(cv, x, y, tl, tm, size=80, gap=120)
        pip = dict(x=960, y=720, s=130, shadow=0, smile=0.9, arms=(80, 80), look=(0.3, 0))
        return Scene("cloud", P_, Cam(960, 640, 1.1), [P(**pip)], fx_back=[chain])
    if i == 2:
        pip = dict(x=960, y=720, s=130, shadow=0, smile=0.9, brow_raise=0.8, look=(0, 0), arms=(110, 110))
        return Scene("cloud", P_, F(960, 720, 130, 0.62), [P(**pip)])

    def field(cv, t):
        for k in range(22):
            x = 180 + (k * 263) % 1600
            y = 330 + (k * 157) % 520
            if abs(x - 700) < 130 and abs(y - 600) < 160:
                continue
            Wd.mini_drop(cv, x, y + math.sin(t + k) * 8, 46 + (k % 4) * 9, t, face=True, happy=(k % 3 == 0))
    grow = ease_in_out(seg(tb, 5.2, 9.5))
    pip = dict(x=700, y=660, s=lerp(105, 160, grow), shadow=0, smile=0.7, glow=0.6 * grow, look=(0.2, 0))
    return Scene("cloud", P_, push(Cam(860, 590, 1.25), Cam(820, 600, 1.4), u / d), [P(**pip)],
                 fx_back=[field], fx_front=[lambda cv, t: Wd.sparkles(cv, 700, 560, t, 8, 120, 16, a=grow)])


@block("B18", sfx=[(0.0, "cloud_amb", {"dur": 10}), (0.3, "bloop_big", {}), (4.6, "wobble", {"dur": 1.6}),
                   (7.5, "boing", {"gain": 0.6}), (8.6, "lenny_laugh", {})])
def B18(tb):
    i, u, d = shot(tb, [1.0, 2.2, 4.4])
    g = 0.3 * seg(tb, 4.4, 10)
    P_ = {"grey": g, "droplets": 0.8}
    big = 250
    pip = dict(x=880, y=760, s=big, shadow=0, smile=0.8, glow=0.4 * (1 - seg(tb, 0, 2)), look=(0.3, 0))
    len_ = dict(x=1160, y=760, s=150, fly=1, shadow=0, look=(-1, 0))
    if i == 0:
        return Scene("cloud", P_, push(Cam(960, 560, 1.0), Cam(900, 600, 1.4), u / d), [P(**pip), L(**len_)])
    if i == 1:
        len_.update(arms=("relaxed", "point") if False else ("point", "relaxed"), mouth_o=0.7, brow=0, smile=0.6)
        len_["flip"] = True
        return Scene("cloud", P_, F(1160, 760, 150, 0.6), [L(**len_)])
    if i == 2:
        pip.update(look=(0, 1) if tb < 3.0 else (0.4, 0), brow_raise=0.9, smile=0.9, arms=(70, 70))
        return Scene("cloud", P_, F(880, 760, big, 0.7), [P(**pip)])
    wob = math.sin(tb * 7)
    pip.update(sq=1 + 0.09 * wob * (1 - seg(tb, 6.5, 9)), lean=6 * wob, smile=0.8, arms=(100, 100),
               happy=1 if 8.4 < tb < 9.6 else 0)
    if 7.3 < tb < 7.8:
        pip.update(y=760 - 60 * math.sin(math.pi * seg(tb, 7.3, 7.8)), sq=0.85)
    len_.update(happy=1 if tb > 8.4 else 0, smile=0.9, mouth=0.5 if tb > 8.6 else 0)
    return Scene("cloud", P_, Cam(1000, 620, 1.35), [P(**pip), L(**len_)])


@block("B19", sfx=[(0.0, "wind_amb", {"dur": 6.0}), (0.0, "cloud_amb", {"dur": 10, "gain": 0.6}),
                   (0.5, "rumble", {}), (3.9, "rumble", {"gain": 0.6}), (7.0, "thunder", {}), (8.6, "gulp", {})])
def B19(tb):
    i, u, d = shot(tb, [2.0, 3.8, 6.0])
    if i < 3:
        gr = lerp(0.3, 0.85, seg(tb, 0, 6.0))
        dark = lerp(0.2, 0.6, seg(tb, 0, 6.0))
        nb = dict(x=960, y=900, s=1300, grey=gr, sag=seg(tb, 3.8, 6.0), strain=seg(tb, 1.5, 2.5),
                  smile=-0.2, look=(0, 0.2))
        cams = [Cam(960, 560, 1.0), Cam(960, 640, 2.2), Cam(960, 600, 1.35)]
        return Scene("skyclimb", {"alt": 1.0, "cool": 0.6, "dark": dark}, cams[i], [N(**nb)])
    len_ = dict(x=960, y=820, s=160, fly=1, shadow=0, look=(0, -1), smile=-0.4, mouth_o=0.5,
                lid_tilt=0.5, arms=("cover", "relaxed") if tb > 7.0 else ("relaxed", "relaxed"))
    fl = 0.5 * max(0.0, 1 - abs(tb - 7.05) * 6)
    return Scene("cloud", {"grey": 0.6, "droplets": 0.6}, push(F(960, 820, 160, 0.6), F(960, 820, 160, 0.68), u / d),
                 [L(**len_)], screen=[lambda cv, t, fl=fl: Wd.circle(cv, 960, 540, 2000, Wd.paint("#FFFFFF", fl))] if fl > 0 else [])


@block("B20", sfx=[(0.0, "cloud_amb", {"dur": 10, "gain": 0.6}), (0.0, "wind_hush", {"dur": 10}),
                   (5.0, "heartbeat", {}), (6.2, "heartbeat", {}), (7.4, "heartbeat", {"gain": 0.6})])
def B20(tb):
    i, u, d = shot(tb, [2.4, 4.8, 7.0])
    P_ = {"grey": 0.65, "droplets": 0.5}
    pip = dict(x=860, y=780, s=250, shadow=0, smile=-0.6, brow_tilt=1.0, tear=seg(tb, 0.5, 2.0),
               look=(0.4, 0.3), arms=(30, 30))
    len_ = dict(x=1130, y=760, s=150, fly=1, shadow=0, look=(-1, 0.1), smile=-0.4, lid=0.25, lid_tilt=0.6)
    if i == 0:
        return Scene("cloud", P_, push(F(860, 780, 250, 0.75, up=0.55), F(860, 780, 250, 0.85, up=0.56), u / d),
                     [P(**pip)])
    if i == 1:
        len_.update(lid_tilt=0.8, smile=-0.2)
        return Scene("cloud", P_, F(1130, 760, 150, 0.62), [L(**len_)])
    pip.update(arms=(30, 95), look=(1, 0.2))
    len_.update(x=1045, arms=((72, 4), "relaxed"), smile=0.1)
    if i == 2:
        return Scene("cloud", P_, Cam(985, 690, 3.0), [P(**pip), L(**len_)])
    return Scene("cloud", P_, push(Cam(1000, 640, 1.5), Cam(1000, 640, 1.6), u / d), [P(**pip), L(**len_)])


@block("B21", sfx=[(0.0, "cloud_amb", {"dur": 10, "gain": 0.6}), (0.4, "rumble", {"gain": 0.4}),
                   (5.0, "squish", {})])
def B21(tb):
    i, u, d = shot(tb, [2.6, 4.8, 6.5])
    P_ = {"grey": 0.7, "droplets": 0.5}
    if i == 0:
        nb = dict(x=960, y=1250, s=2400, grey=0.7, sag=0.6, smile=0.7, look=(0, 0.4), lid=0.45, glitter=0.3)
        return Scene("cloud", P_, push(Cam(960, 520, 1.25), Cam(960, 520, 1.35), u / d), [N(**nb)])
    pip = dict(x=900, y=780, s=250, shadow=0, smile=lerp(-0.4, 0.5, seg(tb, 2.6, 4.6)),
               brow_tilt=lerp(1.0, 0.2, seg(tb, 2.6, 4.6)), tear=lerp(1.0, 0.3, seg(tb, 2.6, 4.6)), look=(0, -0.6))
    len_ = dict(x=1110, y=760, s=150, fly=1, shadow=0, look=(-1, 0), smile=0.3)
    if i == 1:
        return Scene("cloud", P_, F(900, 780, 250, 0.8, up=0.55), [P(**pip)])
    if i == 2:
        pip.update(look=(1, 0), arms=(None, 80))
        len_.update(x=1050, arms=("hug", "hug"), happy=1, smile=0.8)
        return Scene("cloud", P_, Cam(980, 650, 1.55), [P(**pip), L(**len_)])
    len_.update(x=1110, smile=0.8, lid_tilt=-0.3, arms=("relaxed", "point") if tb > 7.0 else ("relaxed", "relaxed"))
    fade = seg(tb, 9.7, 10.0)
    return Scene("cloud", P_, F(1110, 760, 150, 0.62), [L(**len_)], grade={"fade": fade})


# =================================================================== ACT FOUR
@block("B22", sfx=[(0.0, "rain_amb", {"dur": 10, "gain": 1.2}), (0.0, "fall_whistle", {"dur": 10})])
def B22(tb):
    i, u, d = shot(tb, [1.3, 3.2, 5.6])
    if i == 0:
        y = 780 + 600 * ease_in(seg(tb, 0.7, 1.3))
        pip = dict(x=900, y=y, s=250, shadow=0, smile=0.6, brow_raise=0.5, look=(0, 1), arms=(150, 150))
        return Scene("cloud", {"grey": 0.75, "droplets": 0.5}, F(900, 780, 250, 0.75), [P(**pip)])
    scr = [rain_fx(1.2, 0.55), lambda cv, t: Wd.speed_lines(cv, t, 0.3)]
    if i == 1:
        pip = dict(x=960, y=520 + 20 * math.sin(tb * 3), s=110, shadow=0, happy=1, smile=1, arms=(150, 150))
        return Scene("rainfall", {"near": 0.2 * u / d}, Cam(), [P(**pip)], screen=scr)
    if i == 2:
        pip = dict(x=960, y=620, s=200, shadow=0, smile=1, arms=(120, 120), lean=25 * math.sin(tb * 3),
                   brow_raise=0.6)
        return Scene("rainfall", {"near": 0.3}, Cam(960, 520, 1.6), [P(**pip)], screen=scr)
    k = ease_in(u / d)
    pip = dict(x=960, y=560, s=170, shadow=0, happy=1, smile=1, arms=(150, 150), lean=4 * math.sin(tb * 8),
               p=0.0, nodof=True)
    return Scene("rainfall", {"near": 0.3 + 0.7 * k}, Cam(960, 560 + 200 * k, 1.0 + 1.8 * k), [P(**pip)],
                 screen=scr + [lambda cv, t: Wd.speed_lines(cv, t, 0.3 * k, seed=4)])


def leaf_pos(u, bend):
    """Point on the top of the big leaf (hillside), u from stem (0) to tip (1)."""
    a = math.radians(-8 + bend * 18)
    lx, ly = 380 * u, -55 * math.sin(math.pi * u) + 10 * u
    return 350 + lx * math.cos(a) - ly * math.sin(a), 640 + lx * math.sin(a) + ly * math.cos(a)


@block("B23", sfx=[(0.0, "stream_amb", {"dur": 10}), (0.0, "rain_amb", {"dur": 3, "gain": 0.4, "fade": 2}),
                   (1.0, "boing", {}), (2.0, "squeak", {"dur": 1.4}), (6.0, "plip", {}), (6.05, "splash", {"gain": 0.4})])
def B23(tb):
    base = base_of("B23")
    i, u, d = shot(tb, [1.6, 3.6, 5.6])
    bend_spring = math.exp(-3 * max(0, tb - 1.0)) * math.sin(max(0, tb - 1.0) * 14) if tb > 1.0 else 0
    slide = seg(tb, 1.7, 4.6)
    bend = 0.35 + 0.4 * bend_spring + 0.6 * slide * (tb < 5.0)
    P_ = {"clear": 0.5, "leaf_bend": bend}
    if tb < 1.0:
        x, y = leaf_pos(0.25, bend)
        y = lerp(-200, y, ease_in(tb / 1.0))
        pip = dict(x=x, y=y, s=120, shadow=0, happy=1, smile=1, arms=(150, 150), sq=1.1)
    elif tb < 5.0:
        uu = lerp(0.25, 1.0, ease_in(slide))
        x, y = leaf_pos(uu, bend)
        pip = dict(x=x, y=y, s=120, shadow=0.5, happy=1 if tb > 1.4 else 0, smile=1, arms=(120, 120),
                   lean=-8 + 18 * bend, sq=0.8 if tb < 1.25 else 1.0)
    else:
        sx, sy, _ = Wd.stream_point(0.12)
        tipx, tipy = leaf_pos(1.0, bend)
        k = seg(tb, 5.0, 6.0)
        if tb < 6.0:
            pip = dict(x=lerp(tipx, sx, k), y=lerp(tipy, sy, ease_in(k)), s=120, shadow=0, smile=1, mouth_o=0.6,
                       brow_raise=0.8)
        else:
            pip = dict(x=sx + 40 * seg(tb, 6.3, 10), y=sy + 10 + 4 * math.sin(tb * 4), s=120, shadow=0,
                       happy=1 if tb > 6.6 else 0, smile=1, arms=(130, 130) if tb > 6.6 else (60, 60))
    fx = [lambda cv, t: Wd.splash(cv, Wd.stream_point(0.12)[0], Wd.stream_point(0.12)[1], base + 6.0, t, 0.6)]
    if i == 0:
        return Scene("hillside", P_, Cam(560, 560, 1.8), [P(**pip)])
    if i == 1:
        return Scene("hillside", P_, F(pip["x"], pip["y"], 120, 0.5), [P(**pip)])
    if i == 2:
        return Scene("hillside", P_, Cam(600, 600, 1.4), [P(**pip)], fx_front=fx)
    sx, sy, _ = Wd.stream_point(0.12)
    return Scene("hillside", P_, push(Cam(sx + 60, sy - 60, 2.4), Cam(sx + 80, sy - 50, 2.6), u / d), [P(**pip)],
                 fx_front=fx)


@block("B24", sfx=[(0.0, "stream_amb", {"dur": 10, "gain": 1.2}), (5.0, "cheer", {}), (2.6, "boing", {"gain": 0.4})])
def B24(tb):
    i, u, d = shot(tb, [2.2, 4.6, 7.0])
    P_ = {"clear": 0.8}
    s_ = lerp(0.15, 0.95, tb / 10)
    x, y, w = Wd.stream_point(s_)
    pip = dict(x=x, y=y + 10 + 5 * math.sin(tb * 5), s=120, shadow=0, smile=1, happy=1 if tb > 3.6 else 0,
               arms=(140, 140), lean=8 * math.sin(tb * 3))

    def riders(cv, t):
        for k in range(6):
            ss = s_ + (k - 2.5) * 0.045
            if 0 < ss < 1 and abs(ss - s_) > 0.02:
                xx, yy, ww = Wd.stream_point(ss)
                Wd.mini_drop(cv, xx + math.sin(k * 2) * ww * 0.25, yy + 8, 58, t, happy=(k % 2 == 0))
    if i == 0:
        return Scene("hillside", P_, Cam(), [P(**pip)], fx_back=[riders])
    if i == 1:
        return Scene("hillside", P_, F(x, y + 10, 120, 0.42, dx=30), [P(**pip)], fx_back=[riders])
    if i == 2:
        return Scene("hillside", P_, F(x, y + 10, 120, 0.55), [P(**pip)], fx_back=[riders])
    return Scene("hillside", P_, push(Cam(1100, 800, 1.4), Cam(1300, 900, 1.6), u / d), [P(**pip)], fx_back=[riders])


@block("B25", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.0, "buzz", {"dur": 9.0, "gain": 0.6}),
                   (2.2, "pop", {}), (4.4, "trickle", {"dur": 5.6})])
def B25(tb):
    i, u, d = shot(tb, [1.6, 2.4, 4.4])
    lvl = lerp(0.55, 1.0, ease_in_out(seg(tb, 4.6, 9.8)))
    P_ = {"variant": "golden", "puddle": lvl}
    if i == 0:
        len_ = dict(x=lerp(1300, 1150, u / d), y=lerp(150, 520, ease_out(u / d)), s=150, fly=1, shadow=0,
                    look=(0, 1), arms=("out", "out"))
        return Scene("garden", P_, Cam(1000, 520, 1.0), [L(**len_)], screen=[rays(0.25)])
    if i == 1:
        len_ = dict(x=1150, y=560, s=150, fly=1, shadow=0, look=(math.sin(tb * 6) * 0.8, 1), lid_tilt=0.5,
                    smile=-0.3)
        return Scene("garden", P_, F(1150, 560, 150, 0.6), [L(**len_)], screen=[rays(0.2)])
    if i == 2:
        pup = ease_out_back_safe(seg(tb, 2.1, 2.6))
        pip = dict(x=900, y=lerp(920, 872, pup), s=140, smile=1, arms=("wave" if False else 150, 40),
                   look=(0.6, -0.8), brow_raise=0.6, alpha=min(1, pup * 2))
        pip["arms"] = (150 + 15 * math.sin(tb * 10), 40)
        return Scene("garden", P_, F(900, 872, 140, 0.55), [P(**pip)], screen=[rays(0.2)])
    len_ = dict(x=1150, y=lerp(600, 885, ease_in_out(seg(tb, 4.4, 9.5))), s=150, fly=1 - seg(tb, 9.0, 9.5),
                shadow=seg(tb, 8.5, 9.5), look=(-1, 0.6), smile=0.9)
    pip = dict(x=900, y=872 + hop(tb, 0.7, 14), s=140, smile=1, happy=1, arms=(130, 130))
    fx = [lambda cv, t: Wd.trickle(cv, t, seg(tb, 4.4, 5.4))]
    return Scene("garden", P_, Cam(860, 760, 1.3), [P(**pip), L(**len_)], fx_back=fx, screen=[rays(0.2)])


def ease_out_back_safe(t):
    from .common import ease_out_back
    return ease_out_back(t)


@block("B26", sfx=[(0.0, "birds_amb", {"dur": 10}), (0.6, "splash", {}), (3.0, "swirl", {"dur": 2.6}),
                   (6.3, "lenny_laugh", {}), (6.6, "pip_giggle", {}), (8.2, "squish", {"gain": 0.6})])
def B26(tb):
    base = base_of("B26")
    i, u, d = shot(tb, [1.2, 2.6, 5.8])
    P_ = {"variant": "golden", "puddle": 1.0}
    if i == 0:
        len_ = dict(x=1110, y=lerp(700, 885, ease_in(seg(tb, 0, 0.6))), s=150, fly=1 - seg(tb, 0.5, 0.7),
                    look=(-1, 0), smile=0.9, sq=0.85 if 0.6 < tb < 0.8 else 1)
        pip = dict(x=930, y=872, s=140, smile=1, arms=(120, 120), look=(1, 0))
        fx = [lambda cv, t: Wd.splash(cv, 1110, 885, base + 0.6, t, 0.8)]
        return Scene("garden", P_, Cam(1020, 800, 1.9), [P(**pip), L(**len_)], fx_front=fx, screen=[rays(0.2)])
    if i == 1:
        ph = int((tb - 0.45) / 0.32)
        arms = ("point_up", "point_up") if tb < 1.4 else (("down", "down") if ph % 2 else ("relaxed", "relaxed"))
        len_ = dict(x=1110, y=885, s=150, smile=0.9, look=(-0.4, -0.3), arms=arms)
        return Scene("garden", P_, F(1110, 885, 150, 0.58), [L(**len_)], screen=[rays(0.2)])
    if i == 2:
        sw = math.sin((tb - 2.6) * 3.2)
        pip = dict(x=870 + 40 * sw, y=872 + hop(tb, 0.5, 22), s=140, smile=1, happy=1 if tb > 4.5 else 0,
                   arms=(140, 140), flip=(int(tb * 3) % 2 == 0), lean=10 * sw)
        len_ = dict(x=1060 + 40 * sw, y=885 + hop(tb + 0.25, 0.5, 22), s=150, smile=0.9, arms=("up", "up"),
                    flip=(int(tb * 3) % 2 == 1), look=(-1, 0), lean=10 * sw)
        acts = [P(**pip), L(**len_)]
        return Scene("garden", P_, Cam(960, 780, 1.7), acts, screen=[rays(0.2)])
    pip = dict(x=1010, y=872, s=140, smile=1, happy=1, arms=(None, 70), mouth=0.4 if tb < 7.2 else 0)
    len_ = dict(x=1130, y=885, s=150, smile=1, happy=1, arms=("hug", "relaxed"), mouth=0.5 if tb < 7.2 else 0)
    return Scene("garden", P_, push(Cam(1070, 780, 2.4), Cam(1070, 790, 2.1), u / d), [P(**pip), L(**len_)],
                 screen=[rays(0.2)])


@block("B27", sfx=[(0.0, "birds_amb", {"dur": 10}), (2.4, "gasp", {}), (2.9, "roar", {}), (7.2, "lenny_laugh", {}),
                   (7.4, "pip_giggle", {})])
def B27(tb):
    i, u, d = shot(tb, [2.2, 4.2, 6.9])
    P_ = {"variant": "golden", "puddle": 1.0}
    pip = dict(x=1000, y=872, s=140, smile=0.8, lean=-8, arms=(None, 150), look=(1, 0), brow_raise=0.5)
    len_ = dict(x=1160, y=885, s=150, look=(-1, 0))
    if i == 0:
        return Scene("garden", P_, Cam(1080, 790, 2.3), [P(**pip), L(**len_)], screen=[rays(0.15)])
    if i == 1:
        len_.update(lid=-0.0, mouth_o=1, mouth=0.35, look=(0, -0.2), glint=seg(tb, 2.3, 2.7))
        a = smooth(seg(tb, 2.4, 2.8))
        scr = [lambda cv, t, a=a: Wd.imagine_dino(cv, 640, 330, 240, a, t)]
        return Scene("garden", P_, F(1160, 885, 150, 0.6, dx=-60), [L(**len_)], screen=scr)
    if i == 2:
        ew, wow = 6.0 < tb < 6.4, tb >= 6.4
        len_.update(look=(-0.6, 0), smile=-0.8 if ew else 0.6, arms=("cover", "cover") if ew else ("up", "up") if wow else ("relaxed", "chin"),
                    mouth_o=1 if wow else 0, lid=0.3 if ew else 0)
        return Scene("garden", P_, F(1160, 885, 150, 0.6), [L(**len_)])
    pip.update(happy=1, smile=1, mouth=0.4, lean=0, arms=(60, 60))
    len_.update(happy=1, smile=1, mouth=0.5, y=885 + hop(tb, 0.5, 8))
    return Scene("garden", P_, Cam(1080, 760, 1.6), [P(**pip), L(**len_)], screen=[rays(0.15)])


# =================================================================== FINALE
def panel(tb, reveal):
    return lambda cv, t: Wd.cycle_panel(cv, 1500, 470, t, reveal)


@block("B28", sfx=[(0.0, "birds_amb", {"dur": 10, "gain": 0.5}), (0.5, "ding", {}), (1.6, "pop", {}),
                   (3.3, "drumroll", {"dur": 2.0}), (5.45, "tada", {}), (5.6, "whoosh_up", {})])
def B28(tb):
    i, u, d = shot(tb, [1.0, 3.2, 5.4])
    P_ = {"variant": "golden", "puddle": 1.0}
    rev = {"panel": smooth(seg(tb, 0.1, 0.6)), "sun": seg(tb, 1.5, 2.0), "up": seg(tb, 5.5, 6.0)}
    pip = dict(x=760, y=872, s=140, look=(0, 0), smile=0.9, arms=(None, 120))
    len_ = dict(x=920, y=885, s=150, look=(0, 0), smile=0.8)
    scr = [panel(tb, rev)]
    if i == 0:
        return Scene("garden", P_, Cam(1100, 760, 1.6), [P(**pip), L(**len_)], screen=scr)
    if i == 1:
        return Scene("garden", P_, Cam(950, 760, 2.4), [P(**pip)], screen=scr)
    if i == 2:
        pip.update(arms=(None, 155), look=(0.3, -0.6))
        len_.update(arms=("relaxed", "chin"), look=(0.3, -0.6))
        return Scene("garden", P_, Cam(1100, 760, 1.6), [P(**pip), L(**len_)], screen=scr)
    len_.update(arms=("cheer", "cheer"), y=885 + hop(tb, 0.6, 20), smile=1)
    return Scene("garden", P_, Cam(1150, 760, 2.4), [L(**len_)], screen=scr)


@block("B29", sfx=[(0.0, "birds_amb", {"dur": 10, "gain": 0.5}), (3.6, "pop", {}), (3.62, "ding", {}),
                   (7.7, "pop", {}), (7.72, "ding", {}), (8.2, "pop", {}), (8.6, "tada", {})])
def B29(tb):
    i, u, d = shot(tb, [1.9, 4.3, 7.6])
    P_ = {"variant": "golden", "puddle": 1.0}
    rev = {"panel": 1.0, "sun": 1.0, "up": 1.0, "cloud": seg(tb, 3.55, 4.0), "rain": seg(tb, 7.65, 8.1),
           "river": seg(tb, 8.15, 8.6), "ring": ease_in_out(seg(tb, 8.4, 9.6))}
    pip = dict(x=760, y=872, s=140, look=(0.5, 0), smile=0.8)
    len_ = dict(x=920, y=885, s=150, look=(0, 0), smile=0.8, arms=("relaxed", "point"))
    scr = [panel(tb, rev)]
    if i == 0:
        return Scene("garden", P_, Cam(1150, 760, 2.4), [L(**len_)], screen=scr)
    if i == 1:
        len_.update(arms=("cheer", "relaxed") if tb > 3.6 else ("relaxed", "chin"))
        return Scene("garden", P_, Cam(1100, 760, 1.6), [P(**pip), L(**len_)], screen=scr)
    if i == 2:
        pip.update(arms=(None, 155), look=(0.3, -0.6))
        return Scene("garden", P_, Cam(1100, 760, 2.4), [P(**pip), L(**len_)], screen=scr)
    pip.update(arms=(150, 150), happy=1 if tb > 8.2 else 0, smile=1, y=872 + hop(tb, 0.55, 18))
    len_.update(arms=("cheer", "cheer"), happy=1 if tb > 8.2 else 0, smile=1)
    return Scene("garden", P_, Cam(1100, 760, 1.6), [P(**pip), L(**len_)], screen=scr)


@block("B30", sfx=[(0.0, "birds_amb", {"dur": 10}), (6.0, "chime", {}), (7.5, "sparkle", {})])
def B30(tb):
    i, u, d = shot(tb, [1.0, 3.4, 6.0])
    P_ = {"variant": "golden", "puddle": 1.0}
    nb = ("nimbus", dict(x=1450, y=330, s=600, p=0.15, smile=0.9, look=(-0.5, 0.5)))
    pip = dict(x=900, y=872, s=140, smile=1, look=(0, 0), arms=(40, 40))
    len_ = dict(x=1060, y=885, s=150, smile=0.9, look=(0, 0))
    if i == 0:
        return Scene("garden", P_, Cam(960, 600, 1.0), [nb, P(**pip), L(**len_)], screen=[rays(0.25)])
    if i == 1:
        pip.update(arms=(120, 40) if tb > 2.2 else (40, 40), brow_raise=0.5)
        return Scene("garden", P_, F(900, 872, 140, 0.55), [P(**pip)], screen=[rays(0.2)])
    if i == 2:
        pip.update(arms=(150 + 15 * math.sin(tb * 10), 40))
        len_.update(arms=("wave", "relaxed"))
        return Scene("garden", P_, Cam(980, 780, 1.8), [P(**pip), L(**len_)], screen=[rays(0.2)])
    k = ease_in_out(u / d)
    pip.update(arms=(150 + 15 * math.sin(tb * 10), 40), happy=1)
    len_.update(arms=("wave", "relaxed"), happy=1)
    end_a = smooth(seg(tb, 7.5, 8.1))
    scr = [rays(0.25), lambda cv, t, a=end_a: Wd.end_card(cv, a, t)]
    return Scene("garden", P_, push(Cam(980, 760, 1.4), Cam(1250, 380, 1.15), u / d), [nb, P(**pip), L(**len_)],
                 screen=scr, grade={"fade": seg(tb, 9.55, 10.0)})


assert len(BLOCKS) == 30, len(BLOCKS)
