"""Тело персонажа в кадре: туловище, рукав, кисть — всё в масштабе головы k (тот же k, что у layer()/View).

Размеры в точках портрета 128×128: кулак 41 в длину, рукав 36 у плеча, 30 у локтя, 22 у запястья.
Кисть отдельным размером не рисуется: у grip, flat и pinch масштаб — k персонажа.
Порядок: дальняя рука → torso → голова (layer) → стол → arm ближней руки → предмет → кисть → cuff.
"""
import math

from planes import stroke
from shots.common import finger, part

SHOULDER, ELBOW, WRIST, FIST = 36, 30, 22, 38


def axis(x, y, deg, k=1.0, up=1):
    """Местные оси: a вдоль руки, b поперёк; up=-1 — зеркально, для руки, которая смотрит влево."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda *p: [(x + (a * c - b * up * s) * k, y + (a * s + b * up * c) * k) + tuple(h) for a, b, *h in p]


def at(x, y, k, *p):
    return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]


def torso(im, x, y, k, bottom, c, dark, l=6, r=124):
    """Туловище под портретом до строки bottom: портрет обрывается на 128, тело — нет."""
    o = part(im, [(x + l * k, y + 120 * k, 1), (x + r * k, y + 120 * k, 1), (x + (r - 12) * k, bottom, 1), (x + (l + 12) * k, bottom, 1)], c)
    part(im, [(x + (r - 10) * k, y + 118 * k, 1), (x + r * k, y + 120 * k, 1), (x + (r - 12) * k, bottom, 1), (x + (r - 34) * k, bottom, 1)], dark, o)
    return o


def _u(a, b):
    n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    return (b[0] - a[0]) / n, (b[1] - a[1]) / n


def arm(im, s, e, w, k, c, size=1.0, folds=True):
    """Рукав одной формой: плечо s, локоть e, запястье w. c — свет, основной, тень, складка. folds=False — прямой кусок рукава без сгиба."""
    d1, d2 = _u(s, e), _u(e, w)
    n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])
    m = (n1[0] + n2[0], n1[1] + n2[1]); q = math.hypot(*m) or 1; m = (m[0] / q, m[1] / q)
    z = 1 / max(.72, m[0] * n1[0] + m[1] * n1[1]); r0, r1, r2 = (v * k * size / 2 for v in (SHOULDER, ELBOW, WRIST))

    bend = m[0] * (d1[0] - d2[0]) + m[1] * (d1[1] - d2[1])   # наружная сторона локтя — круглая, внутренняя — углом

    def side(g, t=1.0):
        z1 = .98 if bend * g > 0 else z
        mid1 = ((s[0] + e[0]) / 2, (s[1] + e[1]) / 2); mid2 = ((e[0] + w[0]) / 2, (e[1] + w[1]) / 2); r01, r12 = (r0 + r1) / 2, (r1 + r2) / 2
        return [(s[0] + n1[0] * r0 * g * t, s[1] + n1[1] * r0 * g * t), (mid1[0] + n1[0] * r01 * g * t, mid1[1] + n1[1] * r01 * g * t), (e[0] + m[0] * r1 * z1 * g * t, e[1] + m[1] * r1 * z1 * g * t),
                (mid2[0] + n2[0] * r12 * g * t, mid2[1] + n2[1] * r12 * g * t), (w[0] + n2[0] * r2 * g * t, w[1] + n2[1] * r2 * g * t, 1)]
    cap = (s[0] - d1[0] * r0 * .8, s[1] - d1[1] * r0 * .8)
    o = part(im, side(1) + side(-1)[::-1] + [cap], c[1])
    low = 1 if n2[1] > 0 else -1                          # нижний край предплечья — в тени
    part(im, side(low) + side(low, .3)[::-1], c[2], o)
    hi = side(-low, .62); stroke(im, [p[:2] for p in hi[:2]], c[0], 5 * k, 2 * k, o); stroke(im, [p[:2] for p in hi[3:]], c[0], 3 * k, 1.5 * k, o)
    f = side(-low, .9)[2]; g = side(low, .35)[2]           # складки сходятся во внутреннем сгибе
    for t in (-.34, 0, .3) if folds else ():
        a = (f[0] + d2[0] * t * r1, f[1] + d2[1] * t * r1); b = (g[0] + (d2[0] - d1[0]) * t * r1 * 1.4, g[1] + (d2[1] - d1[1]) * t * r1 * 1.4)
        stroke(im, [a, ((a[0] + b[0]) / 2 + 2 * k, (a[1] + b[1]) / 2), b], c[3], 2.4 * k, 1, o)
    return o


def cuff(im, w, deg, k, c, dark, size=1.0):
    """Манжета закрывает стык рукава и кисти."""
    q = axis(w[0], w[1], deg, k); r = WRIST / 2 * size + 1.5
    o = part(im, q((-4, -r, 1), (4, -r + 1, 1), (4, r - 1, 1), (-4, r, 1)), c); part(im, q((-4, r * .3, 1), (4, r * .3, 1), (4, r - 1, 1), (-4, r, 1)), dark, o)


def front(w, deg, k):
    """Где передний край кулака при запястье w."""
    return axis(w[0], w[1], deg, k)((FIST, 0))[0]


def grip(im, w, deg, k, sk, up=1, nail=None, ring=False):
    """Кулак на ручке прибора: w — запястье, прибор идёт по оси."""
    x, y = front(w, deg, k); q = axis(x, y, deg, k, up)
    o = part(im, q((-41, -10), (-30, -16), (-12, -18), (2, -11), (5, 3), (-3, 13), (-26, 15), (-41, 11)), sk[1])
    top, low = (sk[0], sk[2]) if math.cos(math.radians(deg)) * up > 0 or abs(math.cos(math.radians(deg))) < .3 else (sk[2], sk[0])
    part(im, q((-36, -8), (-28, -15), (-12, -17), (0, -10), (-14, -9), (-28, -6)), top, o); part(im, q((-41, 4), (-22, 8), (0, 6), (-3, 13), (-26, 15), (-41, 11)), low, o)
    for i in range(3, -1, -1):
        a = -1 - i * 7.6
        finger(im, *q((a - 4, -10), (a + 1, -1), (a - 3, 10 - i)), 10.5 * k, sk, nail if nail and i < 3 else None)
        if ring and i == 2:
            stroke(im, q((a - 4, -5), (a + 4, -4)), 'debd52', 3 * k); g = q((a, -6))[0]; im.rect(int(g[0]) - 2, int(g[1]) - 2, 5, 4, 'c03a5b')
    finger(im, *q((-26, -12), (-12, -18), (8, -8)), 11 * k, sk, nail)


def flat(im, w, deg, k, sk, up=1, nail=None):
    """Ладонь лежит на листе."""
    q = axis(w[0], w[1], deg, k, up)
    o = part(im, q((-3, -10), (14, -14), (29, -13), (34, -2), (30, 11), (14, 14), (-3, 10)), sk[1]); part(im, q((-3, 3), (16, 6), (31, 3), (30, 11), (14, 14), (-3, 10)), sk[2], o)
    for i in range(3, -1, -1):
        finger(im, *q((27, -9 + 6.2 * i), (39, -10 + 7 * i), (51 - (0, -3, 0, 6)[i], -9 + 7.4 * i)), 8.5 * k, sk, nail)
    finger(im, *q((10, 9), (22, 18), (33, 19)), 9.5 * k, sk, nail)


def pinch(im, w, deg, k, sk, up=1, nail=None, pen=('debd52', '2a191c')):
    """Кисть с пером: перо между большим и указательным."""
    q = axis(w[0], w[1], deg, k, up)
    finger(im, *q((22, 9), (34, 15), (24, 19)), 9 * k, sk); finger(im, *q((25, 4), (39, 11), (31, 17)), 9 * k, sk)
    o = part(im, q((-3, -10), (12, -15), (26, -12), (33, 0), (27, 13), (12, 15), (-3, 10)), sk[1]); part(im, q((-3, 3), (14, 7), (30, 5), (27, 13), (12, 15), (-3, 10)), sk[2], o)
    stroke(im, q((16, -30), (51, 13)), pen[0], 5 * k, 5 * k); stroke(im, q((51, 13), (57, 21)), pen[1], 4 * k, 1)
    finger(im, *q((24, -8), (40, -8), (49, 8)), 9.5 * k, sk, nail); finger(im, *q((13, 5), (29, 9), (45, 11)), 10 * k, sk, nail)
    return q((57, 21))[0]


def solid(im, *boxes):
    """Убрать рябь: пиксели, которые касаются только углом, соединить. boxes — (x0, y0, x1, y1), надписи не включать."""
    w, p = im.w, im.px
    for _ in range(3):
        n = 0
        for x0, y0, x1, y1 in boxes:
            for y in range(max(1, y0), min(im.h - 2, y1)):
                for x in range(max(1, x0), min(w - 2, x1)):
                    i = y * w + x; a, b, c, d = p[i], p[i + 1], p[i + w], p[i + w + 1]
                    if a == d and b == c and a != b:
                        near = [p[(y + j) * w + x + k] for j in range(-1, 3) for k in range(-1, 3)]
                        if near.count(a) <= near.count(b):     # a — тонкая линия: дорисовать ей угол
                            p[i + 1] = a
                        else:
                            p[i] = b
                        n += 1
        if not n:
            break
