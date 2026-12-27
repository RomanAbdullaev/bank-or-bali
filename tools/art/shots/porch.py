"""Крыльцо банка и «Новая прошивка»: двор, провод, ноутбук, флешка, терминал, рукав Кирилла."""
import math

from chars import npc_kirill
from planes import stroke
from shots.common import SKINS, lay, layer, part
from shots.view import View

W, H = 512, 300
SK = SKINS[1]
K0, K1, K2, K3 = '6a4d58', '402b2f', '2a191c', '161a26'
S0, S1, S2, S3, S4, N = '8797b0', '5b6d89', '415069', '2f3749', '222838', '161a26'
PH, G0, G1, G2 = '8fe3a0', '919445', '5e6c37', '3c4a31'
R0, R1, R2 = 'c03a5b', '9e1e26', '5b1018'
VX, VY = 452, 104                                           # точка схода


def wall(x, y0):
    """Точка стены на столбце x: y0 — высота той же линии у левого края кадра."""
    return (x, VY + (y0 - VY) * (VX - x) / VX)


def yard(im, end=348):
    """Двор: стена банка уходит вправо, за углом забор, дома и лужи."""
    im.rect(0, 0, W, H, '2a3042')
    for x, y, w in ((352, 44, 36), (392, 26, 44), (442, 52, 30), (476, 34, 40)):      # дома
        part(im, [(x, y, 1), (x + w, y, 1), (x + w, 140, 1), (x, 140, 1)], S4)
        for i in range(8):
            if (i * 5 + x) % 3:
                im.rect(x + 6 + i % 3 * 11, y + 10 + i // 3 * 16, 5, 7, 'debd52' if (i + x) % 4 == 0 else '2f3749')
    part(im, [(end - 10, 112, 1), (512, 118, 1), (512, 154, 1), (end - 10, 140, 1)], S3)
    for x in range(end, 512, 13):
        stroke(im, [(x, 112 + (x - end) * .04), (x, 140 + (x - end) * .08)], S4, 2)
    stroke(im, [(end - 10, 113), (512, 119)], S1, 2)
    g = part(im, [(0, 236, 1), (end, 138, 1), (512, 152, 1), (512, 300, 1), (0, 300, 1)], S2)
    for p in ([(392, 176), (430, 170), (484, 174), (500, 184), (450, 190), (404, 186)], [(350, 158), (380, 154), (404, 159), (376, 164)]):
        part(im, p, S1, g); stroke(im, [(p[0][0] + 12, p[0][1]), (p[1][0] + 10, p[1][1] + 4)], S0, 2, 1)
    w = part(im, [(0, 0, 1), (end, 0, 1), wall(end, 262) + (1,), wall(0, 262) + (1,)], S3)
    part(im, [(end - 12, 0, 1), (end, 0, 1), wall(end, 262) + (1,), wall(end - 12, 262) + (1,)], S2, w)
    for i, y in enumerate(range(-250, 262, 22)):            # кирпич местами
        for x in range(i % 2 * 30 - 10, end - 20, 62):
            if (x * 7 + y * 3) % 5 < 2:
                stroke(im, [wall(x, y), wall(x + 34 - x * .06, y)], S4, 2, 1, w)
    part(im, [wall(0, 226) + (1,), wall(end, 226) + (1,), wall(end, 262) + (1,), wall(0, 262) + (1,)], S4, w)


def window(im, x0=26, x1=118, a=-34, b=92, f=0):
    """Окно бухгалтерии с открытой форточкой; возвращает точку, где провод входит внутрь."""
    def q(x, y):
        return wall(x, y) + (1,)
    part(im, [q(x0 - 7, a - 8), q(x1 + 6, a - 8), q(x1 + 6, b + 10), q(x0 - 7, b + 10)], S1)
    g = part(im, [q(x0, a), q(x1, a), q(x1, b), q(x0, b)], 'debd52'); part(im, [q(x0, a), q(x0 + 50, a), q(x0 + 16, b), q(x0, b)], 'fce497', g)
    # бухгалтер спит на счётах, тень на шторе
    part(im, [q(x0 + 40, b), q(x0 + 44, b - 22), q(x0 + 60, b - 30), q(x0 + 78, b - 20), q(x0 + 86, b)], '94432e', g)
    part(im, [q(x0 + 48, b - 26), q(x0 + 50, b - 46), q(x0 + 62, b - 52), q(x0 + 74, b - 42), q(x0 + 70, b - 24)], '94432e', g)
    m = x0 + (x1 - x0) * .52; h = a + (b - a) * .34
    stroke(im, [wall(m, a), wall(m, b)], S1, 5); stroke(im, [wall(x0, h), wall(x1, h)], S1, 5)
    part(im, [q(m, a), q(x1, a), q(x1, h), q(m, h)], N); part(im, [wall(x1, a), (x1 + 20, wall(x1, a)[1] + 10), (x1 + 20, wall(x1, h)[1] + 9), wall(x1, h)], S0); stroke(im, [(x1 + 4, wall(x1, a)[1] + 8), (x1 + 15, wall(x1, h)[1] - 2)], 'b9c4d4', 3, 1)
    stroke(im, [wall(x0 - 9, b + 10), wall(x1 + 9, b + 10)], S0, 5)
    return wall((m + x1) / 2, (a + h) / 2 + 8)


def cable(im, pts, w=5):
    stroke(im, [(x + 1, y + 3) for x, y in pts], N, w); stroke(im, pts, R1, w); stroke(im, [(x, y - 1) for x, y in pts], R0, max(1, w * .4))


def sleeve(im, pts, shade, folds=(), light=()):
    o = part(im, pts, K1); part(im, shade, K2, o)
    for p in folds:
        stroke(im, p, K2, 3, 1, o)
    for p in light:
        stroke(im, p, K0, 3, 1, o)
    return o


def cuff(im, a, b, w):
    stroke(im, [a, b], K0, w); stroke(im, [(a[0], a[1] + w * .3), (b[0], b[1] + w * .3)], K2, 1)


def kirill(im, x, y, k, glow=False, clip=None, flip=False, **kw):
    """Портрет без кружки; glow — экран ноутбука подсвечивает лицо снизу."""
    o = layer(npc_kirill, x, y, k, flip, props=False, **kw)
    if glow:                                               # зелёный кант по профилю: лоб, нос, губы, подбородок
        v = View(o, npc_kirill, x, y, k, kw.get('tilt', 0)); m = {(i % W, i // W) for i, c in enumerate(o.px) if c}
        for p, w in (([(88, 42), (90, 49), (88, 54)], 3), ([(89, 56), (97, 62), (107, 69), (108, 74)], 3), ([(96, 80), (96, 85)], 2), ([(95, 89), (92, 94), (91, 99), (85, 102)], 3), ([(80, 70), (86, 68)], 2)):
            stroke(o, v.pts(p), PH, w * k * .7, k * .7, m)
    lay(im, o, clip)


def dino(im, at, k, c=PH, eye=N):
    """Динозавр-наклейка: at(u, v) — точка кадра, рисунок 60×50 клеток."""
    def q(*p):
        return [at(a * k, b * k) + tuple(h) for a, b, *h in p]
    o = part(im, q((30, 2, 1), (52, 2, 1), (56, 6), (56, 16, 1), (44, 17, 1), (44, 20, 1), (52, 21, 1), (51, 24, 1), (42, 25), (41, 30), (47, 31, 1), (47, 35, 1), (40, 35), (36, 42), (36, 49, 1), (30, 49, 1), (29, 43), (24, 43), (23, 49, 1), (17, 49, 1), (16, 40), (8, 34), (0, 22, 1), (12, 28), (22, 24), (29, 14)), c)
    part(im, q((30, 14), (36, 20), (36, 32), (28, 42), (16, 40), (26, 34)), G0, o)
    part(im, q((46, 5, 1), (50, 5, 1), (50, 9, 1), (46, 9, 1)), eye); stroke(im, q((46, 13), (55, 13)), eye, 1.4 * k)
    for a, b in ((27, 12), (21, 21), (12, 25)):
        part(im, q((a, b), (a - 3, b - 5), (a + 5, b - 2)), G0)


def terminal(im, x, y, w, h, body=('eee2e6', 'd6c0c7', '997d84'), scr=G2):
    """Рабочий терминал: пузатый монитор на ножке. Возвращает маску экрана."""
    a, b, c = body
    part(im, [(x + w * .34, y + h, 1), (x + w * .66, y + h, 1), (x + w * .72, y + h + 26, 1), (x + w * .28, y + h + 26, 1)], c)
    part(im, [(x + w, y + 8, 1), (x + w + 16, y + 22, 1), (x + w + 16, y + h - 14, 1), (x + w, y + h, 1)], c)
    o = part(im, [(x, y + 5, 1), (x + 5, y, 1), (x + w - 5, y, 1), (x + w, y + 5, 1), (x + w, y + h - 5, 1), (x + w - 5, y + h, 1), (x + 5, y + h, 1), (x, y + h - 5, 1)], b)
    stroke(im, [(x + 4, y + h - 6), (x + 4, y + 4)], a, 4, 4, o); stroke(im, [(x + 4, y + 4), (x + w - 6, y + 4)], a, 4, 4, o)
    part(im, [(x + 11, y + 11, 1), (x + w - 11, y + 11, 1), (x + w - 11, y + h - 20, 1), (x + 11, y + h - 20, 1)], c)
    m = part(im, [(x + 14, y + 19, 1), (x + 19, y + 14, 1), (x + w - 19, y + 14, 1), (x + w - 14, y + 19, 1), (x + w - 14, y + h - 28, 1), (x + w - 19, y + h - 23, 1), (x + 19, y + h - 23, 1), (x + 14, y + h - 28, 1)], N)
    for j in range(y + 14, y + h - 22, 4):
        for i in range(x + 14, x + w - 14):
            if (i, j) in m:
                im.set(i, j, scr)
    return m
