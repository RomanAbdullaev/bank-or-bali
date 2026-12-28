"""Еда и посуда для столовой и рабочего стола: вид сверху и почти сверху."""
from shots.kit import *  # noqa: F401, F403


def oval(x, y, a, b, n=24, wob=0, seed=1):
    r = random.Random(seed)
    return [(x + (a + r.uniform(-wob, wob)) * math.cos(i * math.tau / n), y + (b + r.uniform(-wob, wob)) * math.sin(i * math.tau / n)) for i in range(n)]


def dish(im, x, y, r, t=.8):
    """Тарелка: r — радиус, t — сплюснутость."""
    part(im, oval(x + 5, y + 9, r * 1.02, r * t * 1.02), '3a1a16'); part(im, oval(x, y, r, r * t), 'd6c0c7'); o = part(im, oval(x, y - 2, r * .98, r * t * .97), 'ffffff'); part(im, oval(x + r * .12, y + r * .1, r * .9, r * t * .88), 'eee2e6', o)
    part(im, oval(x, y, r * .74, r * t * .73), 'c0a6ae'); return part(im, oval(x, y + 2, r * .72, r * t * .7), 'eee2e6')


def patty(im, x, y, a, b, seed=3):
    part(im, oval(x + 3, y + 5, a, b, 14, 1.5, seed), '3a1a16'); o = part(im, oval(x, y, a, b, 14, 2, seed), '94432e'); part(im, oval(x - a * .16, y - b * .2, a * .72, b * .62, 12, 2, seed), 'b86640', o); part(im, oval(x - a * .3, y - b * .36, a * .34, b * .26, 9, 1), 'e3775c', o)
    r = random.Random(seed)
    for i in range(12):
        u, v = r.uniform(-.7, .7), r.uniform(-.6, .7); q = (x + a * u, y + b * v); part(im, [(q[0] - 3, q[1]), (q[0], q[1] - 2), (q[0] + 3, q[1]), (q[0], q[1] + 2)], ('6c2418', '80432e', 'cd8d59')[i % 3], o)


def mash(im, x, y, a, b):
    part(im, oval(x + 2, y + 5, a, b, 16, 2), 'c0a6ae'); o = part(im, oval(x, y, a, b, 16, 2.5, 5), 'debd52'); part(im, oval(x - a * .08, y - b * .1, a * .88, b * .84, 16, 2, 6), 'fce497', o); return o


def compote(im, x, y, k=1.0, f=0):
    """Стакан компота сверху-сбоку: (x, y) — середина дна."""
    P(im, [(x - 20 * k, y - 62 * k), (x + 20 * k, y - 62 * k), (x + 16 * k, y), (x - 16 * k, y)], 'b9c4d4'); o = P(im, [(x - 17 * k, y - 46 * k), (x + 17 * k, y - 46 * k), (x + 14 * k, y - 3 * k), (x - 14 * k, y - 3 * k)], '9e1e26'); P(im, [(x + 4 * k, y - 46 * k), (x + 17 * k, y - 46 * k), (x + 14 * k, y - 3 * k), (x + 4 * k, y - 3 * k)], '5b1018', o)
    part(im, oval(x, y - 46 * k + (0, 1, 0, -1)[f % 4], 17 * k, 5 * k, 14), 'c03a5b'); part(im, oval(x - 4 * k, y - 14 * k, 6 * k, 4 * k, 8), 'e3775c', o); stroke(im, [(x - 14 * k, y - 56 * k), (x - 11 * k, y - 8 * k)], 'ffffff', 4 * k, 2 * k); stroke(im, [(x - 20 * k, y - 62 * k), (x + 20 * k, y - 62 * k)], 'ffffff', 3 * k)


def forkv(im, x, y, h, deg=0):
    q = rot(x, y, deg)
    for c, d in ((INK, 3), (STEEL[0], 0)):
        stroke(im, q((d, h), (d, 40)), c, 8, 7)
        for u in (-10, -3, 4, 11):
            stroke(im, q((u + d, 26), (u + d, 0)), c, 4, 3)
        part(im, q((-13 + d, 22, 1), (14 + d, 22, 1), (10 + d, 38), (d, 46), (-9 + d, 38)), c)
    stroke(im, q((-2, h - 4), (-2, 46)), 'ffffff', 2)
