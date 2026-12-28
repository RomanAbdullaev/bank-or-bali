"""Туалет банка: кафель с трещиной, пол, кабинки, зеркало."""
from shots.kit import *  # noqa: F401, F403


def tiles(im, y0=0, y1=H, s=26, c=('5b6d89', '415069', '8797b0'), x0=0, x1=W):
    im.rect(x0, y0, x1 - x0, y1 - y0, c[0])
    for y in range(y0, y1, s):
        im.rect(x0, y, x1 - x0, 2, c[1])
    for x in range(x0 + 8, x1, s):
        im.rect(x, y0, 2, y1 - y0, c[1])
    for i in range(26):                                    # блики на плитках
        a, b = x0 + 8 + (i * 7 % max(1, (x1 - x0) // s)) * s, y0 + (i * 5 % max(1, (y1 - y0) // s)) * s
        if a + 14 < x1 and b + 10 < y1:
            im.rect(a + 5, b + 5, 9, 2, c[2]); im.rect(a + 5, b + 5, 2, 5, c[2])


def crack(im, x, y, c='222838'):
    stroke(im, [(x, y), (x + 9, y + 16), (x + 3, y + 30), (x + 14, y + 48), (x + 10, y + 62)], c, 2, 1); stroke(im, [(x + 3, y + 30), (x - 9, y + 40)], c, 2, 1); stroke(im, [(x + 9, y + 16), (x + 22, y + 22)], c, 2, 1)


def floor(im, y, vx=256, c=('2f3749', '222838', '415069')):
    o = P(im, [(0, y), (W, y), (W, H), (0, H)], c[0]); im.rect(0, y, W, 4, c[2])
    for i in range(-14, 15):
        stroke(im, [(vx + i * 44, y), (vx + i * 130, H)], c[1], 2, 2, o)
    v, s = y + 16, 16
    while v < H:
        im.rect(0, int(v), W, 2, c[1]); v += s; s *= 1.5


def door(im, x, y, w, h, c=STEEL, busy=False, sign=None):
    P(im, [(x - 5, y - 5), (x + w + 5, y - 5), (x + w + 5, y + h), (x - 5, y + h)], '2f3749'); o = P(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c[1]); im.rect(x, y, 4, h, c[0]); im.rect(x + w - 9, y, 9, h, c[2])
    for a, b, d, e in ((x + 13, y + 13, w - 30, h * .4 - 13), (x + 13, y + h * .5, w - 30, h * .42)):
        im.rect(int(a), int(b), int(d), int(e), c[2]); im.rect(int(a) + 3, int(b) + 3, int(d) - 3, int(e) - 3, c[1])
    part(im, [(x + w - 18 + 6 * math.cos(i), y + h * .55 + 6 * math.sin(i)) for i in range(6)], INK); im.rect(x + w - 24, int(y + h * .55) + 10, 13, 6, 'c03a5b' if busy else '5e6c37')
    if sign:
        k = 3; n = wide(sign, k); im.rect(x + w // 2 - n // 2 - 8, y + 24, n + 16, 27, '5b1018'); im.rect(x + w // 2 - n // 2 - 6, y + 26, n + 12, 23, '9e1e26'); say(im, sign, x + w / 2, y + 30, k, CREAM, True)


def boot(im, x, y, k=1.0, d=1, c=('b86640', '80432e', '6c2418'), leg=None, top=80):
    """Ботинок на полу: (x, y) — пятка; leg — цвета штанины."""
    def q(*p):
        return [(x + a * k * d, y + b * k) + tuple(h) for a, b, *h in p]
    if leg:
        o = part(im, q((-6, -top, 1), (28, -top, 1), (31, -22, 1), (-8, -22, 1)), leg[1]); part(im, q((16, -top), (28, -top), (31, -22), (18, -22)), leg[2], o); stroke(im, q((-2, -top), (-4, -26)), leg[0], 4 * k, 3 * k, o); part(im, q((-9, -32, 1), (32, -32, 1), (33, -20, 1), (-10, -20, 1)), leg[0])
    o = part(im, q((-6, 0, 1), (-7, -14), (-2, -26, 1), (24, -26, 1), (32, -16), (50, -12), (56, 0, 1)), c[1]); part(im, q((2, -24), (22, -24), (30, -15), (46, -11), (24, -9), (4, -12)), c[0], o); stroke(im, q((-7, 0), (57, 0)), INK, 5 * k)
    for i in range(3):
        stroke(im, q((20 + i * 6, -20 + i * 3), (27 + i * 6, -23 + i * 3)), CREAM, 2 * k)


def roll(im, x, y, k=1.0, tail=0):
    """Рулон бумаги боком к зрителю."""
    def c(r, n=20):
        return [(x + r * k * math.cos(i * math.tau / n), y + r * k * math.sin(i * math.tau / n)) for i in range(n)]
    if tail:
        P(im, [(x - 6 * k, y + 26 * k), (x + tail, y + 26 * k), (x + tail, y + 33 * k), (x - 6 * k, y + 33 * k)], 'd6c0c7')
    part(im, c(32), 'd6c0c7'); part(im, c(29), 'ffffff'); part(im, c(21), 'eee2e6'); part(im, c(19), 'ffffff'); part(im, c(11), 'ae6942'); part(im, c(7), '3a1a16')


def mirror(im, glass='81b7e2', edge=STEEL):
    """Зеркало под лицо героя: игра кладёт портрет 256×256 в (128, −28), низ — на полке y = 228."""
    P(im, [(108, 0), (404, 0), (404, 232), (108, 232)], INK); P(im, [(112, 0), (400, 0), (400, 230), (112, 230)], edge[1]); im.rect(112, 0, 5, 230, edge[0]); im.rect(393, 0, 7, 230, edge[2])
    return P(im, [(122, 0), (390, 0), (390, 228), (122, 228)], glass)


def shelf(im, edge=STEEL):
    im.rect(100, 226, 312, 14, INK); im.rect(102, 228, 308, 9, edge[1]); im.rect(102, 228, 308, 3, edge[0])
