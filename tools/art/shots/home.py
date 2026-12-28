"""Квартира вечером: обои, окно с городом, плед, банка «НА БАЛИ», батарея, постер Бали, телевизор."""
from shots.food import *  # noqa: F401, F403


def paperwall(im, c=('2f3749', '222838'), y1=H):
    im.rect(0, 0, W, y1, c[0])
    for x in range(8, W, 34):
        im.rect(x, 0, 12, y1, c[1])


def city(im, x0, y0, x1, y1, f=0, wet=True, base='263b84', seed=1, lit=.4):
    """Ночной город в прямоугольнике."""
    o = P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], base); r = random.Random(seed); P(im, [(x0, y0), (x1, y0), (x1, y0 + (y1 - y0) * .3), (x0, y0 + (y1 - y0) * .3)], '222838', o)
    for row, c, hh in ((0, '222838', .66), (1, '161a26', .42)):
        x = x0 - 6
        while x < x1:
            w = r.randint(26, 46); h = (y1 - y0) * (hh + r.uniform(-.14, .14)); P(im, [(x, y1 - h), (x + w, y1 - h), (x + w, y1), (x, y1)], c, o)
            for a in range(int(x) + 5, int(x + w) - 6, 10):
                for b in range(int(y1 - h) + 7, int(y1) - 4, 13):
                    if r.random() < lit * (.6 if row == 0 else 1):
                        P(im, [(a, b), (a + 4, b), (a + 4, b + 6), (a, b + 6)], ('debd52', 'fce497', 'cd8d59')[r.randrange(3)], o)
            x += w + r.randint(0, 5)
    if wet:
        rain(im, f, y1, int((x1 - x0) * (y1 - y0) / 1500), '6f82a0', x0, x1, y0)
    return o


def win(im, x0, y0, x1, y1, f=0, wet=True, c='eee2e6', mid=True, **kw):
    P(im, [(x0 - 9, y0 - 9), (x1 + 9, y0 - 9), (x1 + 9, y1 + 9), (x0 - 9, y1 + 9)], '997d84'); P(im, [(x0 - 9, y0 - 9), (x1 + 7, y0 - 9), (x1 + 7, y1 + 7), (x0 - 9, y1 + 7)], c); o = city(im, x0, y0, x1, y1, f, wet, **kw)
    if mid:
        m = (x0 + x1) // 2; im.rect(m - 4, y0, 8, y1 - y0, c); im.rect(m + 2, y0, 2, y1 - y0, '997d84')
    return o


def sill(im, y, x0=0, x1=W, h=12):
    P(im, [(x0, y), (x1, y), (x1, y + h), (x0, y + h)], 'd6c0c7'); im.rect(x0, y, x1 - x0, 3, 'ffffff'); im.rect(x0, y + h, x1 - x0, 4, '6a4d58')


def plaid(im, pts, k=1.0, c=('9e1e26', '5b1018', 'debd52')):
    """Плед в клетку."""
    o = part(im, pts, c[0]); ys = [p[1] for p in pts]; xs = [p[0] for p in pts]; s = 26 * k
    for i in range(int((max(xs) - min(xs)) / s) + 2):
        x = min(xs) + i * s; stroke(im, [(x, min(ys)), (x, max(ys))], c[1], 8 * k, 8 * k, o); stroke(im, [(x + 11 * k, min(ys)), (x + 11 * k, max(ys))], c[2], 1.6, 1.6, o)
    for i in range(int((max(ys) - min(ys)) / s) + 2):
        y = min(ys) + i * s; stroke(im, [(min(xs), y), (max(xs), y)], c[1], 8 * k, 8 * k, o); stroke(im, [(min(xs), y + 11 * k), (max(xs), y + 11 * k)], c[2], 1.6, 1.6, o)
    return o


def jar(im, x, y, k=1.0, fill=.5, label=True, f=0):
    """Банка «НА БАЛИ»: (x, y) — середина дна."""
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    o = part(im, q((-34, -6), (-34, -84), (-26, -96, 1), (26, -96, 1), (34, -84), (34, -6), (26, 0), (-26, 0)), '6f82a0'); part(im, q((-30, -8), (-30, -82), (-22, -92), (22, -92), (30, -82), (30, -8), (22, -4), (-22, -4)), '415069', o); r = random.Random(3)
    h = 84 * fill
    for i in range(int(46 * fill)):
        a, b = -22 + i % 6 * 9 + (i // 6 % 2) * 4, -9 - (i // 6) * 10
        if -b < h + 8:
            coin(im, *q((a, b))[0][:2], 6.5 * k, s=None)
    if label:
        P(im, q((-25, -66), (25, -66), (25, -30), (-25, -30)), CREAM); a = q((0, -61))[0]; say(im, 'НА', a[0], a[1], max(1, int(2.4 * k)), '9e1e26', True); a = q((0, -46))[0]; say(im, 'БАЛИ', a[0], a[1], max(1, int(2.4 * k)), '9e1e26', True)
    stroke(im, q((-27, -84), (-28, -20)), 'b9c4d4', 4 * k, 2 * k); part(im, q((-29, -94, 1), (29, -94, 1), (29, -106, 1), (-29, -106, 1)), 'cd8d59'); P(im, q((-29, -106), (29, -106), (29, -103), (-29, -103)), 'fce497')


def heater(im, x, y, n=7, h=92, w=20):
    """Батарея: левый верх (x, y)."""
    im.rect(x - 8, y + 10, n * w + 30, 7, STEEL[2]); im.rect(x - 8, y + h - 18, n * w + 30, 7, STEEL[2])
    for i in range(n):
        o = part(im, [(x + i * w, y + 6), (x + i * w + w / 2 - 1, y), (x + i * w + w - 3, y + 6), (x + i * w + w - 3, y + h - 5), (x + i * w + w / 2 - 1, y + h), (x + i * w, y + h - 5)], STEEL[1]); part(im, [(x + i * w, y + 6), (x + i * w + 6, y + 3), (x + i * w + 6, y + h - 3), (x + i * w, y + h - 5)], STEEL[0], o); part(im, [(x + i * w + w - 7, y + 3), (x + i * w + w - 3, y + 6), (x + i * w + w - 3, y + h - 5), (x + i * w + w - 7, y + h)], STEEL[2], o)


def bali(im, x0, y0, x1, y1, f=0, sun=True, trees=1, say_=None):
    """Пляж в прямоугольнике: небо, море, песок, пальма."""
    h = y1 - y0; w = x1 - x0; o = P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '81b7e2'); P(im, [(x0, y0), (x1, y0), (x1, y0 + h * .2), (x0, y0 + h * .2)], '6ea6d8', o)
    if sun:
        part(im, oval(x0 + w * .76, y0 + h * .24, h * .11, h * .11), 'fce497', o)
    P(im, [(x0, y0 + h * .5), (x1, y0 + h * .5), (x1, y0 + h * .76), (x0, y0 + h * .76)], '3d9a9a', o)
    for i in range(7):
        a = x0 + (i * 57 + f * 7) % max(1, int(w)); b = y0 + h * (.53 + i % 4 * .05); stroke(im, [(a, b), (a + w * .09, b)], 'b9d9f0', 2, 1, o)
    part(im, [(x0, y0 + h * .74, 1), (x0 + w * .3, y0 + h * .7), (x0 + w * .7, y0 + h * .76), (x1, y0 + h * .7, 1), (x1, y1, 1), (x0, y1, 1)], 'ffffff', o); part(im, [(x0, y0 + h * .78, 1), (x0 + w * .3, y0 + h * .73), (x0 + w * .7, y0 + h * .79), (x1, y0 + h * .73, 1), (x1, y1, 1), (x0, y1, 1)], 'fce497', o)
    from shots.lunch_pavlych import palm
    if trees:
        palm(im, x0 + w * .3, y0 + h * .9, h / 150, '3c4a31', f, o)
    if say_:
        say(im, say_, x0 + w * .05, y0 + h * .06, max(2, int(h / 34)), 'ffffff')
    return o


def chef(im, x, y, w, h):
    """Табличка."""
    P(im, [(x - 3, y - 3), (x + w + 3, y - 3), (x + w + 3, y + h + 3), (x - 3, y + h + 3)], INK); return P(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], CREAM)


def drop(im, x, y, k=1.0, c='81b7e2'):
    part(im, [(x, y - 12 * k, 1), (x + 7 * k, y + 2 * k), (x, y + 9 * k), (x - 7 * k, y + 2 * k)], c); part(im, oval(x - 2 * k, y + 2 * k, 2 * k, 3 * k, 8), 'ffffff')
