"""Кафе «Голубая устрица»: панели, окно с неоновой раковиной, аквариум с устрицей, чашки, лампа, гости."""
from shots.home import *  # noqa: F401, F403


def panels(im, y=206, c=('6c2418', '5b1018')):
    im.rect(0, 0, W, y, c[0])
    for x in range(10, W, 30):
        im.rect(x, 0, 12, y, c[1])
    im.rect(0, y - 42, W, 4, '94432e'); im.rect(0, y - 38, W, 38, '3a1a16')


def neon(im, x, y, k=1.0, f=0, o=None):
    """Неоновая раковина."""
    c, h = ('81b7e2', '456fa6') if f != 2 else ('456fa6', '263b84'); q = rot(x, y, 0, k); e = q((-34, 4), (-30, -18), (-14, -30), (14, -30), (30, -18), (34, 4), (12, 20), (-12, 20), (-34, 4)); stroke(im, e, h, 7 * k, 7 * k, o); stroke(im, e, c, 3 * k, 3 * k, o)
    for u in (-20, -7, 7, 20):
        stroke(im, q((u * .35, 18), (u * 1.1, -24)), c, 2 * k, 2 * k, o)


def night(im, x0, y0, x1, y1, f=0, sign=True):
    P(im, [(x0 - 7, y0 - 7), (x1 + 7, y0 - 7), (x1 + 7, y1 + 7), (x0 - 7, y1 + 7)], '94432e'); P(im, [(x0 - 7, y0 - 7), (x1 + 7, y0 - 7), (x1 + 7, y0 - 4), (x0 - 7, y0 - 4)], 'b86640'); o = city(im, x0, y0, x1, y1, f, True, seed=8)
    if sign:
        neon(im, (x0 + x1) / 2, (y0 + y1) / 2, min((x1 - x0) / 96, (y1 - y0) / 68), f, o)
    return o


def oyster(im, x, y, k=1.0, open_=0, f=0, pearl=False, o=None, eyes=True):
    """Устрица: (x, y) — середина низа; open_ 0…1."""
    B = ('81b7e2', '456fa6', '263b84'); q = rot(x, y, 0, k); h = 26 * open_
    if open_:
        part(im, q((-36, -16), (-30, -22 - h), (0, -26 - h * .7), (30, -22 - h), (36, -16)), '3a1a16', o); part(im, q((-28, -16), (-14, -24), (14, -24), (28, -16), (0, -10)), 'f8a6b8', o)
        if pearl:
            part(im, oval(*q((0, -23))[0], 8 * k, 8 * k), 'ffffff', o); part(im, oval(*q((2, -21))[0], 6 * k, 6 * k), 'eee2e6', o); part(im, oval(*q((-3, -26))[0], 2 * k, 2 * k, 6), 'ffffff', o)
    t = part(im, q((-38, -16 - h * .3), (-34, -34 - h), (-16, -46 - h), (16, -46 - h), (34, -34 - h), (38, -16 - h * .3), (18, -20 - h * .8), (-18, -20 - h * .8)), B[1], o); part(im, q((-34, -30 - h), (-16, -44 - h), (6, -45 - h), (-14, -34 - h)), B[0], t); part(im, q((20, -44 - h), (34, -34 - h), (38, -16 - h * .3), (22, -22 - h)), B[2], t)
    for u in (-22, -8, 8, 22):
        stroke(im, q((u * .7, -22 - h * .8), (u, -42 - h)), B[2], 2 * k, 2 * k, t)
    b = part(im, q((-38, -16), (-18, -12), (0, -14), (18, -12), (38, -16), (30, -4), (12, 0), (-12, 0), (-30, -4)), B[1], o); part(im, q((-34, -14), (-18, -11), (0, -12), (-10, -4), (-26, -5)), B[0], b)
    if eyes and open_:
        for s in (-1, 1):
            a = q((17 * s, -20 - h * .3))[0]; part(im, oval(a[0], a[1], 5 * k, 5 * k, 10), 'ffffff', o); part(im, oval(a[0] + (f % 3 - 1) * k, a[1], 2.4 * k, 2.6 * k, 8), INK, o)


def tank(im, x, y, w, h, f=0, open_=0, pearl=False, k=1.0, tag=True):
    """Аквариум: левый верх (x, y)."""
    if tag:
        P(im, [(x + w / 2 - 31, y - 22), (x + w / 2 + 31, y - 22), (x + w / 2 + 31, y - 4), (x + w / 2 - 31, y - 4)], CREAM); say(im, 'НЕ ЕДА', x + w / 2, y - 18, 2, '9e1e26', True)
    P(im, [(x - 4, y - 4), (x + w + 4, y - 4), (x + w + 4, y + h + 4), (x - 4, y + h + 4)], '161a26'); o = P(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], '263b84'); P(im, [(x, y + 8), (x + w, y + 8), (x + w, y + h * .5), (x, y + h * .5)], '2f4a9a', o); im.rect(x, y + 6, w, 3, '81b7e2'); part(im, [(x, y + h - 10, 1), (x + w * .4, y + h - 14), (x + w, y + h - 9, 1), (x + w, y + h, 1), (x, y + h, 1)], 'cd8d59', o)
    for i in range(3):
        a = x + 12 + i * 7; d = (0, 3, 0, -3)[(f + i) % 4]; stroke(im, [(a, y + h - 8), (a + d, y + h * .6), (a - d, y + h * (.34 + i * .07))], '5e6c37', 5, 2, o)
    oyster(im, x + w * .58, y + h - 8, k, open_, f, pearl, o)
    for i in range(3):
        p = oval(x + w * .58 + (i - 1) * 9, y + h * .5 - (f * 9 + i * 13) % (h * .4), 3, 3, 8); stroke(im, p + p[:1], 'b9d9f0', 1.4, 1.4, o)
    stroke(im, [(x + w - 12, y + 16), (x + w - 12, y + h - 24)], '81b7e2', 3, 2)


def cupc(im, x, y, k=1.0, foam=False, f=0, heat=True):
    """Чашка кофе с блюдцем: (x, y) — низ блюдца."""
    q = rot(x, y, 0, k); part(im, oval(x, y - 5 * k, 52 * k, 9 * k), '3a1a16'); part(im, oval(x, y - 9 * k, 50 * k, 9 * k), 'eee2e6'); part(im, oval(x, y - 10 * k, 42 * k, 6 * k), 'd6c0c7'); stroke(im, q((30, -44), (48, -42), (46, -26), (26, -22)), 'd6c0c7', 6 * k, 5 * k)
    o = part(im, q((-34, -52, 1), (34, -52, 1), (28, -24), (16, -10), (-16, -10), (-28, -24)), 'ffffff'); part(im, q((10, -52), (34, -52), (28, -24), (16, -10), (4, -10)), 'd6c0c7', o); part(im, oval(x, y - 52 * k, 34 * k, 8 * k), 'eee2e6'); part(im, oval(x, y - 51 * k, 29 * k, 6 * k), 'cd8d59' if foam else '3a1a16')
    if foam:
        part(im, oval(x, y - 51 * k, 25 * k, 5 * k), 'fce497')
    if heat:
        steam(im, x, y - 60 * k, f, 38 * k, 'd6c0c7', 2, 3)


def hang(im, x, y, w=64, glow='7a3a28', bottom=230, wd=150):
    lamp(im, x, y, w, YELL, glow, bottom, wd)
