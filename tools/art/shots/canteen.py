"""Столовая для кадров 512×300: зал с точкой схода, плакат, стол, папки Лёши."""
from chars import chair
from planes import plane, stroke
from shots.common import POSTER, lay, layer, part

W, H = 512, 300
B0, B1, B2, B3, B4 = 'b86640', '94432e', '80432e', '6c2418', '3a1a16'
N, N1, N2 = '2a191c', '402b2f', '6a4d58'
FOLDERS = (('c03a5b', '9e1e26', '5b1018'), ('919445', '5e6c37', '3c4a31'), ('fce497', 'debd52', 'ae6942'), ('81b7e2', '456fa6', '263b84'), ('e3775c', 'b86640', '6c2418'), ('c0588a', '9a3f6b', '5b1018'))


def hall(im, vx, vy, x0, y0, x1, y1):
    """Зал: дальняя стена (x0, y0)–(x1, y1), всё остальное сходится в (vx, vy)."""
    def out(x, y, k):
        return (vx + (x - vx) * k, vy + (y - vy) * k, 1)
    k = 6
    im.rect(0, 0, W, H, B2)
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    plane(im, [a + (1,), b + (1,), out(*b, k), out(*a, k)], B4); plane(im, [d + (1,), c + (1,), out(*c, k), out(*d, k)], N2)
    plane(im, [a + (1,), d + (1,), out(*d, k), out(*a, k)], B2); plane(im, [b + (1,), c + (1,), out(*c, k), out(*b, k)], B3)
    plane(im, [a + (1,), b + (1,), c + (1,), d + (1,)], B1)
    m = y0 + (y1 - y0) * .55
    plane(im, [(x0, m, 1), (x1, m, 1), c + (1,), d + (1,)], B3)
    for p, q, u in (((x0, m), d, B3), ((x1, m), c, B4)):
        plane(im, [p + (1,), q + (1,), out(*q, k), out(*p, k)], u); stroke(im, [p, out(*p, k)[:2]], B0 if u == B3 else B1, 2, 5)
    stroke(im, [(x0, m), (x1, m)], B0, 2)
    floor = part(im, [d + (1,), c + (1,), out(*c, k), out(*d, k)], N2)
    for i in range(-14, 15):                               # плитка
        x = vx + i * (x1 - x0) / 5
        stroke(im, [(x, y1), out(x, y1, k)[:2]], N1, 1, 1, floor)
    y = y1; s = (y1 - vy) * .16
    while y < H:
        for x in range(W):
            if (x, int(y)) in floor:
                im.set(x, int(y), N1)
        y += s; s *= 1.3


def poster(im, x, y, k):
    """Плакат председателя: k = 1 — 144×170."""
    def p(*q):
        return [(x + a * k, y + b * k, 1) for a, b in q]
    part(im, p((5, 6), (150, 6), (150, 178), (5, 178)), B4)
    part(im, p((0, 0), (144, 0), (144, 172), (0, 172)), 'ffecdb'); s = part(im, p((8, 8), (136, 8), (136, 132), (8, 132)), '81b7e2')
    part(im, p((8, 100), (50, 60), (136, 44), (136, 132), (8, 132)), '456fa6', s); lay(im, layer(chair, x + 8 * k, y + 10 * k, .95 * k, **POSTER), s)
    stroke(im, [(x + 22 * k, y + 143 * k), (x + 122 * k, y + 143 * k)], 'c03a5b', 8 * k); stroke(im, [(x + 36 * k, y + 159 * k), (x + 108 * k, y + 159 * k)], '9e1e26', 11 * k)


def table(im, x0, x1, y, d=16, leg=60):
    """Стол: ближний край на строке y, d — видимая глубина столешницы."""
    for x in (x0 + 10, x1 - 14):
        part(im, [(x, y, 1), (x + 6, y, 1), (x + 5, y + leg, 1), (x + 1, y + leg, 1)], N)
    part(im, [(x0 + d, y - d, 1), (x1 - d, y - d, 1), (x1, y, 1), (x0, y, 1)], 'cd8d59'); part(im, [(x0, y, 1), (x1, y, 1), (x1, y + 7, 1), (x0, y + 7, 1)], B1)
    stroke(im, [(x0 + d, y - d + 1), (x1 - d, y - d + 1)], 'debd52', 1)


def folder(im, x, y, w, h, c, tilt=0, label=True):
    """Папка корешком к зрителю: (x, y) — левый верх, tilt — насколько правый край ниже."""
    a, b, d = FOLDERS[c % len(FOLDERS)]

    def p(*q):
        return [(x + u, y + v + tilt * u / w, 1) for u, v in q]
    o = part(im, p((0, 0), (w, 0), (w, h), (0, h)), b)
    part(im, p((0, 0), (w, 0), (w, 2), (0, 2)), a, o); part(im, p((0, h - 3), (w, h - 3), (w, h), (0, h)), d, o); part(im, p((w - 7, 0), (w, 0), (w, h), (w - 7, h)), d, o)
    if label:
        part(im, p((w * .16, 4), (w * .46, 4), (w * .46, h - 4), (w * .16, h - 4)), 'ffecdb', o); stroke(im, [q[:2] for q in p((w * .2, h / 2), (w * .41, h / 2))], '415069', 1)
    return o


def sheet(im, p, lines=4):
    """Лист бумаги по четырём углам."""
    o = part(im, [q + (1,) for q in p], 'ffecdb')
    a, b, c, d = p

    def at(u, v):
        return ((a[0] + (b[0] - a[0]) * u) * (1 - v) + (d[0] + (c[0] - d[0]) * u) * v, (a[1] + (b[1] - a[1]) * u) * (1 - v) + (d[1] + (c[1] - d[1]) * u) * v)
    part(im, [at(.72, 0) + (1,), b + (1,), c + (1,), at(.86, 1) + (1,)], 'eee2e6', o)
    for i in range(lines):
        v = .25 + .6 * i / max(1, lines - 1); stroke(im, [at(.14, v), at(.86 - .2 * (i % 2), v)], '997d84', 1, 1, o)
    return at
