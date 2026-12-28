"""Детали лица для chars/: объём по маске, глаза, нос, рот, брови, волосы. Форма головы и причёски у каждого персонажа своя.

Персонаж пишет USES = (face,), тогда View масштабирует и эти рисунки. mood: laugh, sad, angry, side, shock, shut, smirk, flat.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402, F401
from planes import mask, plane, rows, stroke  # noqa: E402

# блик, свет, основной, тень, глубокая тень, линия
SKIN = {1: ('ffecdb', 'ffc6b5', 'f8a691', 'd78579', 'cb7053', '94432e'), 2: ('ffc6b5', 'f8a691', 'd78579', 'cb7053', 'a04a35', '6c2418'),
        3: ('e0a377', 'cd8d59', 'ae6942', 'a26342', '80432e', '5b1018'), 4: ('cd8d59', 'a26342', '94432e', '80432e', '6c2418', '3a1a16')}
INK = '2a191c'


def _raw(im):
    return getattr(im, 'im', im), getattr(im, 'k', 1), -1 if getattr(im, 'mirror', False) else 1


def fill(im, m, c):
    t = _raw(im)[0]
    for x, y in m:
        t.set(x, y, c)


def edge(im, m, dx, dy):
    """Полоса маски у края: точки, от которых сдвиг (dx, dy) уже снаружи."""
    _, k, s = _raw(im); a, b = int(round(dx * k * s)), int(round(dy * k))
    return {(x, y) for x, y in m if (x + a, y + b) not in m}


def vol(im, pts, r, d=8, clip=None, low=.25):
    """Объём: r = (свет, основной, тень). Свет слева сверху, тень справа."""
    m = mask(im, pts)
    if clip is not None:
        m &= clip
    fill(im, m, r[1]); fill(im, edge(im, m, -d * .6, -d * .35), r[0]); fill(im, edge(im, m, d, d * low), r[2])
    return m


def head(im, pts, sk, cheeks=((47, 66), (82, 66)), brow=(64, 36), d=9):
    """Голова: свет на лбу и щеках, тень справа и под скулой."""
    m = mask(im, pts); fill(im, m, sk[2]); fill(im, edge(im, m, -4, -2), sk[1]); fill(im, edge(im, m, d, 3), sk[3]); fill(im, edge(im, m, d * .4, 3), sk[4])
    if brow:
        x, y = brow; plane(im, [(x - 15, y + 4), (x - 9, y - 4), (x + 2, y - 6), (x + 12, y - 3), (x + 8, y + 3), (x - 4, y + 2)], sk[1], m)
    for i, (x, y) in enumerate(cheeks or ()):
        plane(im, [(x - 8, y + 1), (x - 4, y - 5), (x + 4, y - 6), (x + 8, y - 1), (x + 4, y + 6), (x - 4, y + 7)], sk[1], m)
        im.rect(x - 3, y - 3, 3, 1, sk[0]) if (x + 0, y) else None
    return m


def ear(im, x, y, h, s, sk):
    """s = -1 — левое, 1 — правое ухо; (x, y) — верх у головы."""
    e = [(x, y + 2), (x + 5 * s, y - 2), (x + 10 * s, y + h * .2), (x + 8 * s, y + h * .7), (x + 3 * s, y + h), (x - 1 * s, y + h * .9)]
    plane(im, e, sk[2] if s < 0 else sk[3]); m = mask(im, e)
    stroke(im, [(x + 3 * s, y + h * .2), (x + 7 * s, y + h * .3), (x + 4 * s, y + h * .75)], sk[4], 2, 1, m)
    if s < 0:
        stroke(im, [(x + 4 * s, y), (x + 9 * s, y + h * .25)], sk[1], 1, 1, m)


def eye(im, x, y, sk, iris='456fa6', look=0, kind='open', lash=False, bag=False, big=0):
    """Глаз с центром (x, y): look -2…2 — куда смотрит; kind: open, narrow, wide, shut, happy, half."""
    X, D = sk[5], sk[3]
    plane(im, [(x - 8, y), (x - 4, y - 5), (x + 4, y - 5), (x + 8, y), (x + 4, y + 5), (x - 4, y + 5)], D)
    if kind == 'happy':
        stroke(im, [(x - 6, y + 2), (x - 3, y - 2), (x + 3, y - 2), (x + 6, y + 2)], X, 2, 2); stroke(im, [(x - 5, y + 5), (x, y + 4), (x + 5, y + 5)], sk[4], 1)
        return
    if kind == 'shut':
        plane(im, [(x - 7, y), (x - 3, y - 4), (x + 3, y - 4), (x + 7, y), (x + 3, y + 3), (x - 3, y + 3)], sk[2]); stroke(im, [(x - 6, y), (x - 2, y + 3), (x + 3, y + 3), (x + 6, y)], X, 2, 2)
        if lash:
            for i in (-5, 0, 5):
                stroke(im, [(x + i, y + 3), (x + i * 1.4, y + 6)], INK, 1)
        return
    t, b = {'open': (3, 3), 'wide': (5, 4), 'narrow': (1, 2), 'half': (0, 3)}[kind]
    t += big; b += big; w = 6 + big
    e = [(x - w, y), (x - 3, y - t), (x + 3, y - t), (x + w, y), (x + 3, y + b), (x - 3, y + b)]
    plane(im, e, 'ffe5ce'); m = mask(im, e); r = 3 if kind != 'narrow' else 2.6; r += big * .4; u = x + look * 1.6
    plane(im, [(u - r, y), (u, y - r - .5), (u + r, y), (u, y + r + .5)], iris, m); plane(im, [(u - r * .55, y), (u, y - r * .6), (u + r * .55, y), (u, y + r * .6)], INK, m)
    im.rect(u - 2, y - 2, 1.4, 1.4, 'ffffff')
    if kind == 'half':
        plane(im, [(x - w, y), (x - 3, y - 4), (x + 3, y - 4), (x + w, y), (x, y - .5)], sk[2])
    stroke(im, [(x - w - 1, y + .5), (x - 3, y - t - (0 if kind != 'half' else .5)), (x + 3, y - t), (x + w + 1, y + .5)], X, 2, 2); stroke(im, [(x - 4, y + b + 1), (x + 4, y + b + 1)], sk[4], 1)
    if lash:
        s = 1 if x > 64 else -1
        for i in range(3):
            stroke(im, [(x + s * (w - i * 3), y - 1 - i * 1.6), (x + s * (w + 4 - i * 3), y - 4 - i * 2.2)], INK, 1.6, 1)
    if bag:
        stroke(im, [(x - 5, y + b + 4), (x, y + b + 6), (x + 5, y + b + 3)], sk[4], 2, 1)


def eyes(im, a, b, sk, blink=False, mood=None, kind='open', look=0, **kw):
    """Пара глаз с настроением: a, b — центры."""
    if blink or mood == 'shut':
        kind = 'shut'
    elif mood == 'laugh':
        kind = 'happy'
    elif mood == 'shock':
        kind = 'wide'
    elif mood == 'side':
        look, kind = 2, 'narrow'
    elif mood == 'angry':
        kind = 'narrow'
    elif mood == 'sad':
        kind = 'half'
    for p in (a, b):
        eye(im, p[0], p[1], sk, look=look, kind=kind, **kw)


def brows(im, a, b, c, w=4, mood=None, arch=3, n=8):
    """Брови: a, b — центры."""
    for i, (x, y) in enumerate((a, b)):
        s = -1 if i == 0 else 1                            # s — наружу
        inn, out, up = {'angry': (4, -3, 0), 'sad': (-4, 3, 0), 'shock': (-5, -3, 4), 'laugh': (-2, 0, 3)}.get(mood, (0, 0, arch))
        if mood in ('side', 'smirk') and i:
            up += 4
        stroke(im, [(x - n * s, y + inn), (x + 1 * s, y - up), (x + n * s, y + out + 2)], c, w, max(1, w * .5))


def nose(im, x, y, h, w, sk, hook=0, turn=0):
    """Нос от переносицы (x, y): длина h, полуширина w, hook — горбинка, turn — кончик в сторону."""
    t = x + turn; b = y + h
    plane(im, [(x - 2, y), (x + 2, y), (x + 3 + hook, y + h * .45), (t + w * .7, b - 5), (t + w, b - 1), (t, b + 1), (t - w, b - 1), (t - w * .7, b - 6), (x - 2 + hook * .4, y + h * .4)], sk[1])
    plane(im, [(x + 1, y + 2), (x + 4 + hook, y + h * .45), (t + w, b - 5), (t + w + 1, b), (t, b + 2), (t + w * .3, b - 4)], sk[3]); im.rect(t - w * .4, b - 6, 3, 2, sk[0])
    stroke(im, [(t - w - 1, b - 2), (t - w * .4, b + 1), (t + w * .5, b + 1), (t + w + 1, b - 2)], sk[4], 1.6, 1.6); im.rect(t - w * .6, b, 3, 1.4, sk[5]); im.rect(t + w * .3, b, 3, 1.4, sk[5])


def mouth(im, x, y, w, sk, f, talk=False, mood=None, kind='smile', lip=None, tooth=None):
    """Рот: (x, y) — центр, w — полуширина; kind — обычное выражение."""
    X, IN, T = sk[5], '6c2418', 'ffe5ce'
    k = {'laugh': 'laugh', 'sad': 'sad', 'angry': 'sad', 'shock': 'o', 'smirk': 'smirk', 'flat': 'flat'}.get(mood, kind)
    if talk and k != 'laugh':
        k = 'talk'
    if k in ('laugh', 'talk'):
        h, a = (15, 5) if k == 'laugh' else (9, 2)
        q = [(x - w, y - a, 1), (x - w * .4, y - 1), (x + w * .4, y - 1), (x + w, y - a - 1, 1), (x + w * .6, y + h * .7), (x, y + h), (x - w * .6, y + h * .7)]
        plane(im, q, IN, f); m = mask(im, q); plane(im, [(x - w, y - a - 1), (x, y - 1), (x + w, y - a - 2), (x + w * .7, y + 4), (x, y + 5), (x - w * .7, y + 4)], T, m & f); plane(im, [(x - w * .5, y + h), (x, y + h * .62), (x + w * .5, y + h)], 'c03a5b', m & f)
        stroke(im, [(x - w - 1, y - a - 1), (x - w * .4, y - 1), (x + w * .4, y - 1), (x + w + 1, y - a - 2)], lip or X, 2, 2)
        if lip:
            stroke(im, [(x - w * .7, y + h * .7), (x, y + h + 1), (x + w * .7, y + h * .7)], lip, 3, 3)
    elif k == 'grin':
        q = [(x - w, y - 4, 1), (x, y - 1), (x + w, y - 5, 1), (x + w * .6, y + 5), (x, y + 7), (x - w * .6, y + 5)]
        plane(im, q, T, f); stroke(im, q[:3], lip or X, 2, 2); stroke(im, [q[2], q[3], q[4], q[5], q[0]], lip or X, 1.4, 1.4)
        for i in (-.5, 0, .5):
            stroke(im, [(x + w * i, y - 1), (x + w * i, y + 5)], 'd6c0c7', 1)
    elif k == 'o':
        plane(im, [(x - 5, y + 3), (x, y - 4), (x + 5, y + 3), (x, y + 10)], lip or sk[4], f); plane(im, [(x - 3, y + 3), (x, y - 2), (x + 3, y + 3), (x, y + 8)], IN, f)
    elif lip:
        c = {'sad': 3, 'flat': 0, 'smirk': -1}.get(k, -3); d = -3 if k == 'smirk' else 0
        q = [(x - w, y + c * .6 - d * .5, 1), (x - w * .35, y - 3), (x, y - 2), (x + w * .35, y - 3), (x + w, y + c + d, 1), (x + w * .5, y + 5), (x, y + 6), (x - w * .5, y + 5)]
        plane(im, q, lip, f); stroke(im, [q[0], (x, y + 1), q[4]], X, 1.5, 1.5)
    else:
        c = {'sad': 5, 'flat': 0, 'smirk': 0}.get(k, -4)
        a = (x - w, y + (c if k != 'smirk' else 1)); b = (x + w, y + (c if k != 'smirk' else -6))
        stroke(im, [a, (x - w * .4, y - c * .1), (x + w * .4, y - c * .1), b], X, 2, 2); stroke(im, [(x - w * .4, y + 5), (x, y + 6), (x + w * .4, y + 5)], sk[4], 2, 1)
    if tooth and k in ('laugh', 'talk', 'grin'):
        im.rect(x + w * .3, y - 1, 4, 5, tooth)


def age(im, f, sk, n=1, y=0, x=64):
    """Морщины: n = 1 — складки у рта, 2 — ещё лоб и глаза, 3 — старик."""
    stroke(im, [(x - 11, 68 + y), (x - 19, 74 + y), (x - 20, 84 + y)], sk[4], 2, 1, f); stroke(im, [(x + 11, 68 + y), (x + 19, 74 + y), (x + 20, 84 + y)], sk[4], 2, 1, f)
    if n > 1:
        stroke(im, [(x - 14, 34 + y), (x, 32 + y), (x + 15, 35 + y)], sk[3], 1, 1, f); stroke(im, [(x - 10, 38 + y), (x + 3, 37 + y), (x + 12, 39 + y)], sk[3], 1, 1, f)
    if n > 2:
        for a, b in (((x - 26, 66 + y), (x - 24, 80 + y)), ((x + 25, 66 + y), (x + 23, 80 + y)), ((x - 8, 92 + y), (x + 8, 92 + y)), ((x - 13, 30 + y), (x + 11, 29 + y))):
            stroke(im, [a, b], sk[4], 1, 1, f)


def hair(im, pts, r, lines=(), d=7, clip=None):
    """Волосы: масса с объёмом и пряди. r = (свет, основной, тень, линия)."""
    m = vol(im, pts, r, d, clip)
    for i, p in enumerate(lines):
        stroke(im, p, (r[2], r[3], r[0])[i % 3], 2 if i % 3 != 1 else 1.4, 1, m)
    return m


def neck(im, pts, sk, chin=None):
    m = mask(im, pts); fill(im, m, sk[2]); fill(im, edge(im, m, 8, 0), sk[3])
    if chin:
        plane(im, chin, sk[4], m)
    return m


def cloth(im, pts, r, folds=(), d=9):
    """Одежда: r = (свет, основной, тень, линия)."""
    m = vol(im, pts, r, d, low=0)                          # низ портрета без тени: в кадре под ним продолжается туловище
    for p in folds:
        stroke(im, p, r[3] if len(r) > 3 else r[2], 2, 1, m)
    return m


GREY = ('eee2e6', 'd6c0c7', 'c0a6ae', '997d84')
BLACK = ('6a4d58', '402b2f', '2a191c', '161a26')
BROWN = ('b86640', '94432e', '80432e', '3a1a16')
RED = ('c03a5b', '9e1e26', '820f0f', '5b1018')
BLUE = ('81b7e2', '456fa6', '263b84', '222838')
SKY = ('b9d9f0', '81b7e2', '456fa6', '263b84')
GREEN = ('919445', '5e6c37', '3c4a31', '222838')
YELL = ('fce497', 'debd52', 'cd8d59', 'ae6942')
WHITE = ('ffffff', 'eee2e6', 'd6c0c7', 'c0a6ae')
VIOL = ('c9b4ff', '9b7bff', '6f55b8', '3f3170')
SLATE = ('8797b0', '5b6d89', '415069', '2f3749')
GINGER = ('e3775c', 'b86640', '94432e', '6c2418')
TAN = ('e0a377', 'cd8d59', 'ae6942', '80432e')
