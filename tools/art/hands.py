"""Руки в кадрах 320×180: кисти и рукава плоскостями (docs/art-characters.md, раздел «Руки»).

Кисть — клин от запястья к костяшкам, пальцы разной длины веером, большой палец отдельно, запястье уже кисти,
затем манжета и рукав. Чёрной обводки и овалов нет. Кожа — рампа из пяти тонов: блик, свет, основной, тень, линия.
Точки кистей заданы для руки, которая входит справа; t — перенос, поворот, масштаб и зеркало.
"""
import math

from planes import mask, plane, stroke

SHADE = {'d78579': 'cb7053'}


def tones(sk):
    """Свет, основной, тень, блик, линия."""
    return sk[1], sk[2], SHADE.get(sk[3], sk[3]), sk[0], sk[4]


def placer(x, y, k=1.0, a=0.0, s=1):
    """Местные точки → точки кадра. s = -1 — рука входит слева."""
    ca, sa = math.cos(a), math.sin(a)

    def at(pts):
        return [((x + s * (p[0] * ca - p[1] * sa) * k), (y + (p[0] * sa + p[1] * ca) * k)) + tuple(p[2:]) for p in pts]
    return at


def part(im, pts, c, clip=None):
    m = mask(im, pts)
    if clip is not None:
        m &= clip
    for x, y in m:
        im.set(x, y, c)
    return m


def tube(im, a, b, wa, wb, c, folds=True, cap=False):
    """Рукав от a (плечо, локоть) к b (запястье): сужается, свет сверху, тень снизу, складки у локтя."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    if px * .6 + py > 0:      # px, py — в сторону света: вверх и влево
        px, py = -px, -py
    q = lambda t, w: (a[0] + ux * t + px * w, a[1] + uy * t + py * w)
    r = wa * .42
    body = [q(-r * .55, wa * .34), q(n * .1, wa * .5), q(n * .5, (wa + wb) * .262), q(n, wb * .5) + (1,), q(n, -wb * .5) + (1,), q(n * .55, -(wa + wb) * .27), q(n * .1, -wa * .52), q(-r * .7, -wa * .3)]
    if cap:                                      # локоть: конец скруглён
        body[3:5] = [q(n + wb * .2, wb * .42), q(n + wb * .36, 0), q(n + wb * .2, -wb * .42)]
    m = part(im, body, c[1])
    plane(im, [q(-r, wa * .5), q(n * .3, wa * .56), q(n, wb * .6), q(n, wb * .22), q(n * .6, wb * .16), q(n * .25, wa * .3), q(0, wa * .2)], c[0], m)
    plane(im, [q(-r, -wa * .2), q(n * .3, -wa * .3), q(n * .7, -wb * .22), q(n, -wb * .3), q(n, -wb * .7), q(n * .4, -wa * .7), q(-r, -wa * .6)], c[2], m)
    if folds and n > 16:
        for t, w0, w1, z in ((.16, .3, -.22, c[2]), (.34, .1, -.34, c[3]), (.62, .36, -.05, c[2]), (.8, -.02, -.4, c[3])):
            stroke(im, [q(n * t, wa * w0), q(n * t + 3, wa * (w0 + w1) / 2), q(n * t + 1, wa * w1)], z, 2 if z == c[2] else 1, 1, m)
    return m


def forearm(im, hand, frm, sk, sleeve, cuff, k, wrist=9):
    """Запястье, манжета и рукав от точки frm. hand — где запястье входит в кисть."""
    L, M, D, H, X = tones(sk)
    dx, dy = frm[0] - hand[0], frm[1] - hand[1]
    n = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / n, dy / n
    at = lambda d: (hand[0] + ux * d * k, hand[1] + uy * d * k)
    c0, c1 = at(wrist), at(wrist + 5)
    if n > (wrist + 8) * k:
        tube(im, frm, c0, 29 * k, 23 * k, sleeve)
    # запястье уже кисти, выходит из рукава
    m = tube(im, at(wrist + 1), at(-4), 14.5 * k, 17 * k, (L, M, D, X), folds=False)
    # край рукава или манжета — с толщиной
    px, py = -uy, ux
    e = lambda p, w, h=0: (p[0] + px * w * k + ux * h, p[1] + py * w * k + uy * h, 1)
    z = {'white': ('ffffff', 'eee2e6', 'c0a6ae')}.get(cuff) or ((sleeve[0], sleeve[1], sleeve[3]) if not cuff else ('ae6942', '80432e', '402b2f'))
    if cuff == 'skin':
        return m
    b = part(im, [e(c0, -11), e(c0, 11), e(c1, 12), e(c1, -12)], z[1])
    plane(im, [e(c0, 11), e(c1, 12), e(c1, 4), e(c0, 4)] if px * .6 + py < 0 else [e(c0, -11), e(c1, -12), e(c1, -4), e(c0, -4)], z[0], b)
    stroke(im, [e(c1, -12)[:2], e(c1, 12)[:2]], z[2], 1, 1, b)
    return m


def arm(im, pts, sleeve, w=26):
    """Рука в рукаве по точкам плечо — локоть — запястье, к запястью уже."""
    n = len(pts) - 1
    for i in range(n):
        tube(im, pts[i], pts[i + 1], w * (1 - .16 * i / n), w * (1 - .16 * (i + 1) / n), sleeve, w > 14, i < n - 1)


def bend(x, y, frm, s, most=.75):
    """Насколько кисть поворачивается вслед за предплечьем: половина угла, чтобы запястье гнулось, а не ломалось."""
    a = math.atan2(frm[1] - y, s * (frm[0] - x))
    return max(-most, min(most, a * .5))


def grip(im, x, y, sk, sleeve, frm, flip=True, cuff='white', ring=False, k=.8, wide=True):
    """Кисть держит предмет, большой палец — навстречу остальным. flip — рука входит справа.
    wide — предмет широкий (кружка, коробка, лист), пальцы лежат на нём; иначе сомкнуты вокруг тонкого (вилка, нож)."""
    s = 1 if flip else -1
    a = bend(x, y, frm, s)
    t = placer(x, y, k, a, s)
    L, M, D, H, X = tones(sk)
    forearm(im, t([(15, 5)])[0], frm, sk, sleeve, cuff, k)
    h = part(im, t([(-6, -14), (1, -17), (10, -15), (18, -8), (21, 0), (20, 9), (14, 14), (6, 16), (-2, 12), (-7, 0)]), M)
    plane(im, t([(-1, -15), (8, -14), (16, -7), (18, 1), (11, 1), (4, -5), (-3, -10)]), L, h)
    stroke(im, t([(20, 9), (13, 14), (5, 15)]), D, 2, 1, h)
    stroke(im, t([(4, -7), (8, -5)]), M, 1, 1, h); stroke(im, t([(3, -1), (7, 1)]), M, 1, 1, h)
    for y0, tip, w in ((-15, -17, 7.4), (-8, -21, 7.6), (-.6, -19, 7.2), (6.4, -13, 6.2)) if wide else ((-14, -10, 7.6), (-7, -13, 7.8), (.2, -12, 7.4), (7, -8.5, 6.4)):
        mid = -8 if wide else -5
        o = [(3, y0), (mid, y0 + .4), (tip + 3, y0 + (1.6 if wide else .6)), (tip, y0 + 4.2), (tip + 3, y0 + w), (mid + 1, y0 + w + .2), (3, y0 + w - .6)]
        c = part(im, t(o), D)
        plane(im, t([(p[0], p[1] - (1.5 if j > 3 else 0)) for j, p in enumerate(o)]), M, c)
        stroke(im, t([(-1, y0 + 1.6), (mid, y0 + 1.6), (tip + 4, y0 + 3)]), L, 1.6 * k, 1, c)
        q = t([(tip + 2, y0 + 3.6)])[0]; im.set(int(q[0]), int(q[1]), H)
    if ring:
        q = t([(-6, -5)])[0]; rx, ry = int(q[0]), int(q[1])
        im.rect(rx, ry, 2, 5, 'debd52'); im.rect(rx - 1, ry, 4, 3, '9e1e26'); im.rect(rx, ry, 2, 1, 'e3775c'); im.set(rx, ry, 'ffffff')
    if wide:
        th = part(im, t([(11, -12), (6, -19), (0, -23), (-6, -23), (-6, -19), (-1, -16), (4, -9)]), M)
        plane(im, t([(8, -15), (2, -21), (-4, -22), (0, -19), (6, -13)]), L, th)
        stroke(im, t([(-6, -19), (-1, -16), (4, -10)]), D, 1, 1, th)
    else:                                        # большой лежит поверх сомкнутых пальцев
        th = part(im, t([(13, -11), (6, -18), (-3, -19), (-10, -16), (-11, -12), (-6, -10), (1, -11), (6, -5)]), M)
        plane(im, t([(10, -14), (4, -18), (-6, -17), (-2, -14), (6, -12)]), L, th)
        stroke(im, t([(-11, -13), (-6, -10), (1, -11), (6, -6)]), D, 1.6 * k, 1)


def offer(im, x, y, sk, sleeve, frm, flip=False, k=1.0, cuff='white'):
    """Раскрытая ладонь вверх; flip — рука входит слева."""
    s = -1 if flip else 1
    t = placer(x, y, k, bend(x, y, frm, s, .3) * .5, s)
    L, M, D, H, X = tones(sk)
    forearm(im, t([(27, 7)])[0], frm, sk, sleeve, cuff, k * 1.12, 8)
    # дальние пальцы рисуются первыми, ближние их перекрывают
    for y0, tip, up, w in ((-9, -33, -5, 7), (-4, -40, -5, 7.4), (2, -37, -3, 7.4), (8, -27, 0, 6.6)):
        o = [(2, y0), (-12, y0 - 1), (tip + 9, y0 + up * .4), (tip + 2, y0 + up), (tip, y0 + up + 3), (tip + 4, y0 + up + w - 1), (tip + 13, y0 + w), (-10, y0 + w + 1), (3, y0 + w + 1)]
        c = part(im, t(o), D)
        plane(im, t([(p[0], p[1] - (1.6 if j > 4 else 0)) for j, p in enumerate(o)]), M, c)
        stroke(im, t([(-6, y0 + 1.6), (-14, y0 + 1), (tip + 6, y0 + up + 2)]), L, 2 * k, 1, c)
        stroke(im, t([(-18, y0 + .5), (-17, y0 + w - 2)]), D, 1, 1, c)
        q = t([(tip + 2, y0 + up + 2)])[0]; im.set(int(q[0]), int(q[1]), H)
    p = part(im, t([(30, -2), (20, -9), (8, -11), (-4, -10), (-10, -4), (-10, 6), (-5, 14), (6, 18), (18, 17), (31, 14)]), M)
    plane(im, t([(-8, 2), (0, 10), (12, 15), (28, 14), (18, 19), (4, 19), (-8, 12)]), L, p)
    plane(im, t([(-4, -5), (6, -8), (16, -4), (18, 4), (8, 8), (-2, 4)]), D if sk[3] != 'd78579' else 'd78579', p)
    stroke(im, t([(-7, 4), (2, 6), (12, 3), (18, -4)]), D, 1, 1, p); stroke(im, t([(-4, -7), (3, -2), (14, -1)]), D, 1, 1, p)
    stroke(im, t([(30, 14), (18, 18), (4, 18), (-6, 13)]), D, 2, 1, p)
    th = part(im, t([(23, -4), (16, -12), (6, -18), (-3, -21), (-7, -18), (-3, -14), (5, -10), (12, -2)]), M)
    plane(im, t([(18, -10), (6, -18), (-3, -20), (0, -17), (10, -11)]), L, th); stroke(im, t([(-7, -18), (-3, -14), (5, -10), (12, -3)]), D, 1, 1, th)


def point(im, tip, x, y, sk, sleeve, frm, flip=True, k=1.0, cuff='white', two=False):
    """Указательный вытянут к tip, остальные пальцы подогнуты. x, y — середина кисти."""
    s = 1 if flip else -1
    a = bend(x, y, frm, s, .5)
    t = placer(x, y, k, a, s)
    L, M, D, H, X = tones(sk)
    forearm(im, t([(16, 5)])[0], frm, sk, sleeve, cuff, k)

    def long(b, e, w):
        dx, dy = e[0] - b[0], e[1] - b[1]
        n = max(1.0, math.hypot(dx, dy)); ux, uy = dx / n, dy / n; px, py = uy, -ux
        if py > 0:
            px, py = -px, -py
        q = lambda d, h: (b[0] + ux * d + px * h, b[1] + uy * d + py * h)
        o = [q(-4, w * .5), q(n * .45, w * .52), q(n * .8, w * .42), q(n - 1, w * .22), q(n, -w * .1), q(n - 3, -w * .4), q(n * .5, -w * .44), q(-4, -w * .55)]
        c = part(im, o, M)
        plane(im, [q(0, w * .55), q(n * .5, w * .6), q(n - 2, w * .4), q(n - 3, w * .08), q(n * .5, w * .16), q(0, w * .12)], L, c)
        stroke(im, [q(-2, -w * .4), q(n * .5, -w * .36), q(n - 3, -w * .28)], D, max(1, w * .2), 1, c)
        stroke(im, [q(n * .5, w * .4), q(n * .5 + 1, 0)], D, 1, 1, c)
        g = q(n - 2, w * .12); im.set(int(g[0]), int(g[1]), H)
    if two:
        long(t([(-3, -13)])[0], (tip[0] + s * 7 * k, tip[1] - 13 * k), 8 * k)
    h = part(im, t([(-8, -12), (0, -16), (10, -14), (19, -7), (22, 1), (20, 10), (13, 15), (4, 16), (-4, 13), (-9, 2)]), M)
    long(t([(-2, -8)])[0], tip, 8.6 * k)
    plane(im, t([(-2, -13), (8, -13), (17, -6), (19, 2), (11, 1), (3, -5)]), L, h)
    stroke(im, t([(20, 10), (13, 14), (4, 15)]), D, 2, 1, h)
    for y0, e, w in ((-3, -14, 7), (3.6, -13, 6.6), (9.6, -9, 5.8)):
        o = [(5, y0), (-6, y0 - .4), (e + 1, y0 + 1.4), (e, y0 + 4), (e + 3, y0 + w), (-3, y0 + w + .2), (5, y0 + w - .6)]
        c = part(im, t(o), D)
        plane(im, t([(p[0], p[1] - (1.4 if j > 3 else 0)) for j, p in enumerate(o)]), M, c)
        stroke(im, t([(2, y0 + 1.4), (-5, y0 + 1.2), (e + 3, y0 + 2.6)]), L, 1.6 * k, 1, c)
    th = part(im, t([(11, -2), (4, -4), (-4, -3), (-9, 1), (-7, 4), (0, 3), (8, 7)]), M)      # большой поверх подогнутых
    stroke(im, t([(9, -1), (2, -2), (-6, 1)]), L, 2 * k, 1, th); stroke(im, t([(-7, 4), (0, 3), (8, 7)]), D, 1, 1)


def spread(im, x, y, sk, s=1, a=0.0, k=1.0):
    """Поднятая раскрытая кисть, пальцы вверх, большой палец в сторону -s. Запястье — внизу, в точке (x, y + 13·k)."""
    t = placer(x, y, k, a, s)
    L, M, D, H, X = tones(sk)
    m = part(im, t([(-5.5, 18, 1), (-5, 9), (5, 9), (5.5, 18, 1)]), M); stroke(im, t([(5, 9), (5, 18)]), D, 2, 2, m)
    for x0, dx, n, w in ((-6, -5, 17, 5.4), (-1.6, -1, 20, 5.6), (3, 2.6, 18, 5.4), (7, 6.6, 13, 4.8)):
        b, e = (x0, -3), (x0 + dx, -5 - n)
        o = [(b[0] - w / 2, b[1]), ((b[0] + e[0]) / 2 - w / 2, (b[1] + e[1]) / 2), (e[0] - w * .34, e[1] + 1.4), (e[0], e[1]), (e[0] + w * .36, e[1] + 1.6), ((b[0] + e[0]) / 2 + w / 2, (b[1] + e[1]) / 2), (b[0] + w / 2, b[1])]
        c = part(im, t(o), M)
        stroke(im, t([(b[0] + w * .4, b[1]), ((b[0] + e[0]) / 2 + w * .4, (b[1] + e[1]) / 2), (e[0] + w * .3, e[1] + 2)]), D, 1, 1, c)
        stroke(im, t([(b[0] - w * .25, b[1]), ((b[0] + e[0]) / 2 - w * .25, (b[1] + e[1]) / 2), (e[0] - w * .1, e[1] + 2)]), L, 1.6 * k, 1, c)
    p = part(im, t([(-9, -5), (-3, -7), (5, -6), (10, -3), (10, 4), (6, 11), (-5, 11), (-9, 4)]), M)
    plane(im, t([(-8, -4), (0, -6), (5, -4), (0, 0), (-6, 3)]), L, p); stroke(im, t([(10, -1), (9, 6), (5, 11)]), D, 2, 1, p)
    stroke(im, t([(-6, 1), (0, 1), (7, -2)]), D, 1, 1, p); stroke(im, t([(-2, 9), (-2, 4), (-6, 0)]), D, 1, 1, p)
    th = part(im, t([(-5, 9), (-10, 4), (-16, -2), (-18, -7), (-15, -8), (-10, -3), (-5, 0)]), M)
    stroke(im, t([(-16, -6), (-11, 0), (-7, 4)]), L, 1.6 * k, 1, th); stroke(im, t([(-15, -8), (-10, -3), (-6, 0)]), D, 1, 1, th)


def rest(im, x, y, sk, s=1, k=1.0):
    """Маленькая кисть лежит или держится за край: пальцы вниз-вбок к -s."""
    t = placer(x, y, k, 0, s)
    L, M, D, H, X = tones(sk)
    m = part(im, t([(9, -5), (3, -7), (-5, -5), (-10, 0), (-9, 4), (-5, 6), (3, 6), (9, 4)]), M)
    plane(im, t([(8, -5), (2, -7), (-6, -4), (-3, -2), (5, -1)]), L, m); stroke(im, t([(9, 4), (2, 6), (-6, 6)]), D, 1, 1, m)
    for a, b in (((-2, -1), (-9, 2)), ((0, 2), (-7, 5))):
        stroke(im, t([a, b]), D, 1, 1, m)
    stroke(im, t([(4, -4), (0, 1), (-3, 1)]), D, 1, 1, m)


def fan(im, x, y, sk, sleeve, frm, tips, flip=False, cuff=None, k=1.2, polish=None):
    """Кисть с растопыренными пальцами: tips — концы пальцев от указательного к мизинцу."""
    s = 1 if flip else -1
    t = placer(x, y, k, bend(x, y, frm, s, .5), s)
    L, M, D, H, X = tones(sk)
    forearm(im, t([(14, 3)])[0], frm, sk, sleeve, cuff, k)
    roots = t([(-9, -9), (-11, -3), (-10, 4), (-6, 10)])
    if (tips[-1][1] - tips[0][1]) * (roots[-1][1] - roots[0][1]) < 0 or (tips[-1][0] - tips[0][0]) * (roots[-1][0] - roots[0][0]) < 0 and abs(tips[-1][0] - tips[0][0]) > abs(tips[-1][1] - tips[0][1]):
        roots = roots[::-1]
    for i in (3, 2, 1, 0):
        w = (8.4, 8.6, 8, 6.8)[i] * k
        tube(im, roots[i], tips[i], w, w * .74, (L, M, D, D), False)
        (ax, ay), (bx, by) = roots[i], tips[i]
        n = max(1.0, math.hypot(bx - ax, by - ay)); ux, uy = (bx - ax) / n, (by - ay) / n
        tube(im, (bx - ux * 2, by - uy * 2), (bx + ux * 2, by + uy * 2), w * .72, w * .4, (L, M, D, D), False)
        im.set(int(bx), int(by) - 1, H)
        if polish:
            plane(im, [(bx - ux * 5 - uy * 2.4, by - uy * 5 + ux * 2.4), (bx + ux * 2, by + uy * 2), (bx - ux * 5 + uy * 2.4, by - uy * 5 - ux * 2.4)], polish); im.set(int(bx - ux * 2), int(by - uy * 2) - 1, 'ffffff')
    h = part(im, t([(-11, -12), (-3, -15), (8, -13), (18, -6), (20, 3), (14, 12), (2, 15), (-9, 13), (-13, 2)]), M)
    plane(im, t([(-9, -12), (4, -13), (14, -6), (14, 1), (2, -3), (-8, -5)]), L, h)
    stroke(im, t([(18, 6), (10, 13), (-4, 15)]), D, 2, 1, h)
    for a, b in (((-8, -6), (-2, -4)), ((-10, 1), (-3, 1)), ((-8, 7), (-2, 5))):
        stroke(im, t([a, b]), D, 1, 1, h)
