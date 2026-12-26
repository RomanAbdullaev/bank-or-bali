"""Рисование плоскостями: кривые по точкам вместо эллипсов. Дополнение к pix.Img, только стандартная библиотека.

Точка — (x, y) для плавного хода или (x, y, 1) для острого угла. Координаты — в пикселях холста.
"""
import math


def curve(pts, closed=True, step=.35):
    """Гладкая кривая через все точки (эрмитов сплайн); в точках с третьим числом — излом."""
    n = len(pts)
    if n < 3:
        closed = False
    p = [(float(q[0]), float(q[1])) for q in pts]
    hard = [len(q) > 2 and bool(q[2]) for q in pts]
    out = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        a, b = p[i], p[j]

        def tangent(k, k0, k1, fallback):
            if hard[k] or (not closed and k in (0, n - 1)):
                return fallback
            return ((p[k1][0] - p[k0][0]) / 2, (p[k1][1] - p[k0][1]) / 2)
        d = (b[0] - a[0], b[1] - a[1])
        ta, tb = tangent(i, i - 1, j, d), tangent(j, i, (j + 1) % n, d)
        m = max(2, int(math.hypot(*d) / step))
        for s in range(m):
            t = s / m
            h1, h2, h3, h4 = 2*t**3 - 3*t*t + 1, t**3 - 2*t*t + t, -2*t**3 + 3*t*t, t**3 - t*t
            out.append(tuple(h1*a[k] + h2*ta[k] + h3*b[k] + h4*tb[k] for k in (0, 1)))
    if not closed:
        out.append(p[-1])
    return out


def mask(im, pts):
    """Множество пикселей внутри фигуры — чтобы обрезать по ней тени и блики."""
    t = type(im)(im.w, im.h)
    t.poly(curve(pts), 'ffffff')
    return {(x, y) for y in range(im.h) for x in range(im.w) if t.px[y * im.w + x] is not None}


def plane(im, pts, c, clip=None):
    """Залитая плоскость одного тона. clip — множество пикселей (mask), за которое нельзя выйти."""
    for x, y in mask(im, pts):
        if clip is None or (x, y) in clip:
            im.set(x, y, c)


def stroke(im, pts, c, w0=1, w1=None, clip=None):
    """Мазок с переменной толщиной: w0 в начале, w1 в конце (складка, прядь, морщина)."""
    w1 = w0 if w1 is None else w1
    path = curve(pts, closed=False)
    for i, (x, y) in enumerate(path):
        w = w0 + (w1 - w0) * i / max(1, len(path) - 1)
        k = max(1, int(w + .5))
        for dy in range(k):
            for dx in range(k):
                q = (int(math.floor(x - k / 2 + .5)) + dx, int(math.floor(y - k / 2 + .5)) + dy)
                if clip is None or q in clip:
                    im.set(q[0], q[1], c)


def rows(im, x, y, art, key):
    """Мелкая деталь попиксельно: art — строки символов, key — символ → цвет, точка — пропуск."""
    for j, line in enumerate(art):
        for i, ch in enumerate(line):
            if ch != '.':
                im.set(x + i, y + j, key[ch])
