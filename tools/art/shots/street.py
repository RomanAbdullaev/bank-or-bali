"""Улица у банка: фасад с вывеской, мокрая плитка, лавочка, ларёк, банкомат."""
from shots.food import *  # noqa: F401, F403


def bank(im, f=0, y=150, sign=True, lit=(), sx=256, wet=True):
    """Фасад прямо на зрителя, y — линия земли."""
    im.rect(0, 0, W, y, '2f3749')
    for i, v in enumerate(range(6, y, 14)):
        for x in range(-20 + i % 2 * 24, W, 96):
            im.rect(max(0, x), v, 40, 1, '222838')
    for i, x in enumerate(range(18, W, 82)):
        P(im, [(x - 5, 50), (x + 47, 50), (x + 47, 118), (x - 5, 118)], '415069'); im.rect(x, 54, 42, 60, 'debd52' if i in lit else '161a26'); im.rect(x + 19, 54, 4, 60, '415069'); im.rect(x, 78, 42, 3, '415069'); im.rect(x - 8, 116, 58, 5, '5b6d89')
        if i not in lit:
            stroke(im, [(x + 4, 74), (x + 14, 58)], '2f3749', 4, 2)
    im.rect(0, y - 16, W, 16, '222838')
    if sign:
        P(im, [(sx - 122, 6), (sx + 122, 6), (sx + 122, 40), (sx - 122, 40)], INK); P(im, [(sx - 119, 9), (sx + 119, 9), (sx + 119, 37), (sx - 119, 37)], '161a26'); shake(im, sx - 92, 23, .7); say(im, 'ЧЕСТНОБАНК', sx + 22, 16, 3, '8fe3a0', True)
    P(im, [(0, y), (W, y), (W, H), (0, H)], '415069'); im.rect(0, y, W, 3, '5b6d89')
    v, s = y + 16, 16
    while v < H:
        im.rect(0, int(v), W, 1, '2f3749'); v += s; s *= 1.4
    if wet:
        for x, v, a in ((70, y + 22, 50), (430, y + 34, 62), (250, y + 84, 70)):
            part(im, oval(x, v, a, a * .15), '5b6d89'); part(im, oval(x - a * .2, v - 1, a * .5, a * .06), '8797b0')


def shake(im, x, y, k=1.0, broken=False, c=(GOLD, 'cd8d59')):
    """Логотип-рукопожатие."""
    d = 9 * k if broken else 0
    P(im, [(x - 26 * k - d, y - 7 * k), (x - 4 * k - d, y - 7 * k), (x - 4 * k - d, y + 7 * k), (x - 26 * k - d, y + 7 * k)], c[0]); P(im, [(x + 4 * k + d, y - 7 * k), (x + 26 * k + d, y - 7 * k), (x + 26 * k + d, y + 7 * k), (x + 4 * k + d, y + 7 * k)], c[1])
    part(im, [(x - 8 * k - d, y - 7 * k), (x + 3 * k - d, y - 9 * k), (x + 9 * k - d, y), (x + 2 * k - d, y + 9 * k), (x - 8 * k - d, y + 7 * k)], 'fce497')
    if broken:
        part(im, [(x + 8 * k + d, y - 7 * k), (x - 3 * k + d, y - 9 * k), (x - 9 * k + d, y), (x - 2 * k + d, y + 9 * k), (x + 8 * k + d, y + 7 * k)], 'ffecdb')


def bench(im, x0=90, x1=422, y=206, back_=True, seat=True):
    for x in (x0 + 22, x1 - 30):
        P(im, [(x, y - 62), (x + 8, y - 62), (x + 8, y + 54), (x, y + 54)], '2a191c'); im.rect(x, y - 62, 2, 116, '6a4d58')
    if back_:
        for v in (y - 58, y - 36):
            P(im, [(x0, v), (x1, v), (x1, v + 14), (x0, v + 14)], WOOD[1]); im.rect(x0, v, x1 - x0, 3, WOOD[0]); im.rect(x0, v + 12, x1 - x0, 3, WOOD[3])
    if seat:
        P(im, [(x0 - 10, y), (x1 + 10, y), (x1 + 18, y + 16), (x0 - 18, y + 16)], WOOD[1]); im.rect(x0 - 10, y, x1 - x0 + 20, 3, WOOD[0]); im.rect(x0 - 18, y + 15, x1 - x0 + 36, 5, WOOD[3])


def kiosk(im, x0=100, x1=412, f=0):
    """Ларёк дяди Завена: навес, тёплое окно, вертел слева."""
    P(im, [(x0, 20), (x1, 20), (x1, 300), (x0, 300)], '5b1018'); P(im, [(x0 + 6, 20), (x1 - 6, 20), (x1 - 6, 300), (x0 + 6, 300)], '9e1e26'); P(im, [(x0 + 18, 34), (x1 - 18, 34), (x1 - 18, 200), (x0 + 18, 200)], 'fce497'); part(im, [(x0 + 18, 34, 1), (x0 + 120, 34, 1), (x0 + 50, 200, 1), (x0 + 18, 200, 1)], 'ffecdb')
    spit(im, x0 + 58, 48, 1.0, f); awning(im, x0 - 20, x1 + 20)


def awning(im, a, b):
    n = max(1, round((b - a) / 34)); w = (b - a) / n
    for i in range(n):
        c, d = (('ffecdb', 'd6c0c7'), ('9e1e26', '5b1018'))[i % 2]; x = a + i * w; P(im, [(x, 0), (x + w, 0), (x + w, 30), (x, 30)], c); part(im, [(x, 30, 1), (x + w, 30, 1), (x + w * .85, 42), (x + w * .5, 46), (x + w * .15, 42)], c); im.rect(int(x), 28, int(w), 2, d)


def spit(im, x, y, k=1.0, f=0):
    stroke(im, [(x, y - 12 * k), (x, y + 138 * k)], STEEL[2], 5 * k); W_ = (24, 34, 38, 36, 32, 26, 19)
    for i, w in enumerate(W_):
        o = part(im, oval(x, y + (8 + i * 18) * k, w * k, 13 * k, 14, 2, i + 1), '80432e'); part(im, oval(x - w * .2 * k, y + (5 + i * 18) * k, w * .66 * k, 7 * k, 12, 1, i), 'b86640', o); u = ((f * 9 + i * 13) % 50 - 25) * k * w / 38; part(im, oval(x + u, y + (6 + i * 18) * k, 7 * k, 4 * k, 8), 'e3775c', o)


def atm(im, x, y, k, f=0, mood='', text='БАЛАНС', dark=False, card=True):
    """Банкомат-лицо: огоньки-глаза, щель-рот. (x, y) — левый верх, 150×216."""
    C = ('b9c4d4', '8797b0', '5b6d89', '415069') if not dark else ('415069', '2f3749', '222838', '161a26'); G = '8fe3a0'
    def r(a, b, w, h, c):
        P(im, [(x + a * k, y + b * k), (x + (a + w) * k, y + b * k), (x + (a + w) * k, y + (b + h) * k), (x + a * k, y + (b + h) * k)], c)
    r(-6, -6, 162, 228, INK); r(0, 0, 150, 216, C[1]); r(0, 0, 5, 216, C[0]); r(0, 0, 150, 5, C[0]); r(138, 0, 12, 216, C[2]); r(14, 12, 118, 30, INK); say(im, text, x + 73 * k, y + 20 * k, max(1, int(2.6 * k)), G if not dark else '5e6c37', True)
    for e in (42, 106):
        a, b = x + e * k, y + 76 * k; part(im, oval(a, b, 22 * k, 20 * k), INK); o = part(im, oval(a, b, 18 * k, 16 * k), G if not dark else '3c4a31')
        if mood == 'sly':
            r(e - 24, 54, 48, 20, C[1]); stroke(im, [(a - 21 * k, b - 2 * k), (a, b - 5 * k), (a + 21 * k, b - 2 * k)], INK, 5 * k)
        elif mood == 'sorry':
            part(im, oval(a, b + 9 * k, 8 * k, 7 * k, 12), INK, o); s = 1 if e > 60 else -1; stroke(im, [(a - 20 * k * s, b - 30 * k), (a + 20 * k * s, b - 15 * k)], C[3], 7 * k, 5 * k)
        elif f == 3 and mood != 'open':
            r(e - 18, 60, 36, 32, C[2]); stroke(im, [(a - 16 * k, b), (a, b + 5 * k), (a + 16 * k, b)], INK, 4 * k)
        else:
            part(im, oval(a, b, 8 * k, 8 * k, 12), INK, o); part(im, oval(a - 6 * k, b - 6 * k, 5 * k, 4 * k, 8), 'ffffff', o)
    r(26, 112, 98, 18, INK); r(30, 116, 90, 8, '3a1a16')
    if card:
        d = (0, 3, 5, 3)[f] * k; P(im, [(x + 44 * k, y + 120 * k), (x + 106 * k, y + 120 * k), (x + 106 * k, y + 158 * k - d), (x + 44 * k, y + 158 * k - d)], 'c03a5b'); P(im, [(x + 92 * k, y + 120 * k), (x + 106 * k, y + 120 * k), (x + 106 * k, y + 158 * k - d), (x + 92 * k, y + 158 * k - d)], '9e1e26'); im.rect(int(x + 52 * k), int(y + 136 * k - d), int(12 * k), int(9 * k), GOLD)
    for i in range(9):
        r(48 + i % 3 * 19, 168 + i // 3 * 14, 15, 10, C[0] if not dark else C[1])
