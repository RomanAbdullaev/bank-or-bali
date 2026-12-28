"""Кинотеатр «Дождливый сеанс»: зал, кресла, экран, занавес, попкорн, касса."""
from shots.home import *  # noqa: F401, F403

VEL = ('c03a5b', '9e1e26', '820f0f', '5b1018')


def drape(im, x0, x1, y1=210, c=VEL):
    n = max(2, int((x1 - x0) / 14)); w = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * w; P(im, [(x, 0), (x + w, 0), (x + w, y1), (x, y1)], c[1]); P(im, [(x, 0), (x + w * .3, 0), (x + w * .3, y1), (x, y1)], c[0] if i % 2 else c[1]); P(im, [(x + w * .7, 0), (x + w, 0), (x + w, y1), (x + w * .7, y1)], c[3])


def screen(im, x0, y0, x1, y1, c='222838'):
    P(im, [(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8)], '161a26'); return P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)


def seat(im, x, y, w=118, h=170, c=VEL):
    """Спинка кресла: середина x, верх y."""
    u = min(1, w / 96)
    def q(*p):
        return [(x + a * w / 2 + b * u, y + v * u) + tuple(n) for a, b, v, *n in p]
    d = h / u
    o = part(im, q((-1, 0, d, 1), (-1, 0, 26), (-1, 16, 5), (-.5, 0, 0), (.5, 0, 0), (1, -16, 5), (1, 0, 26), (1, 0, d, 1)), c[1]); part(im, q((1, -22, 4), (1, 0, 26), (1, 0, d), (1, -14, d)), c[2], o); stroke(im, q((-1, 7, 34), (-1, 18, 12), (-.33, 0, 6)), c[0], 5 * u, 3 * u, o); stroke(im, q((-1, 14, d), (-1, 14, 40), (-1, 28, 20), (1, -28, 20), (1, -14, 40), (1, -14, d)), c[3], 2 * u, 2 * u, o)


def rows(im, y, n=3, empty=(), c=('5b1018', '3a1a16'), heads=True, seed=1):
    """Ряды затылков и спинок спереди назад: y — верх дальнего ряда."""
    r = random.Random(seed)
    for j in range(n):
        s = 1 + j * .42; v = y + j * 40; w = 58 * s
        for i in range(-1, int(W / w) + 1):
            x = i * w + (j % 2) * w / 2 + w / 2
            if heads and (j, i) not in empty and r.random() < .8:
                part(im, oval(x + r.randint(-4, 4), v - 8 * s, 14 * s, 17 * s), '2a191c'); part(im, [(x - 22 * s, v + 20 * s), (x - 16 * s, v + 6 * s), (x + 16 * s, v + 6 * s), (x + 22 * s, v + 20 * s)], '2a191c')
            part(im, [(x - w * .46, H, 1), (x - w * .46, v + 16 * s), (x - w * .3, v + 8 * s), (x + w * .3, v + 8 * s), (x + w * .46, v + 16 * s), (x + w * .46, H, 1)], c[0]); stroke(im, [(x - w * .4, v + 20 * s), (x - w * .28, v + 11 * s), (x + w * .28, v + 11 * s)], VEL[2], 3, 2)
        im.rect(0, int(v + 40 * s), W, 2, c[1])


def corn(im, x, y, k=1.0, c=('ffffff', 'ffecdb', 'fce497')):
    q = rot(x, y, 0, k); part(im, q((-8, 2), (-7, -5), (-1, -8), (4, -6), (8, -1), (6, 6), (0, 7), (-5, 7)), c[1]); part(im, q((-6, 0), (-5, -5), (0, -7), (2, -3), (-2, 1)), c[0]); part(im, q((0, 3), (5, 0), (5, 5), (1, 6)), c[2])


def heap(im, x, y, a, b, k=1.0, seed=1, sharp=False):
    """Гора попкорна: середина низа (x, y), полуширина a, высота b."""
    r = random.Random(seed); pts = [(x - a, y, 1)] + [(x - a + 2 * a * t / 8, y - b * (math.sin(math.pi * t / 8) if not sharp else 1 - abs(t - 4) / 4 * .96)) for t in range(1, 8)] + [(x + a, y, 1)]; o = part(im, pts, 'fce497'); L = []
    for i in range(int(a * b / 46 / k / k)):
        u, v = x + r.uniform(-a, a), y - r.uniform(0, b)
        if (int(u), int(v)) in o:
            L.append((v, u))
    for v, u in sorted(L):
        corn(im, u, v, k * r.uniform(.85, 1.15))
    return o


def bucket(im, x, y, w, h, stripes=5, tag=None):
    """Полосатое ведро: середина низа."""
    o = P(im, [(x - w * .5, y - h), (x + w * .5, y - h), (x + w * .4, y), (x - w * .4, y)], 'ffffff')
    for i in range(stripes):
        a, b = -.5 + (i * 2 + .5) / (stripes * 2), -.5 + (i * 2 + 1.5) / (stripes * 2); P(im, [(x + w * a, y - h), (x + w * b, y - h), (x + w * b * .8, y), (x + w * a * .8, y)], '9e1e26', o)
    P(im, [(x + w * .34, y - h), (x + w * .5, y - h), (x + w * .4, y), (x + w * .28, y)], '820f0f', o); P(im, [(x - w * .53, y - h - 4), (x + w * .53, y - h - 4), (x + w * .53, y - h + 5), (x - w * .53, y - h + 5)], 'eee2e6')
    if tag:
        P(im, [(x - 28, y - h * .62), (x + 28, y - h * .62), (x + 28, y - h * .62 + 30), (x - 28, y - h * .62 + 30)], GOLD); say(im, tag, x, y - h * .62 + 8, 3, INK, True)


def beams(im, x, y, c, f=0, n=14, R=620, o=None):
    for i in range(n):
        a = i * math.tau / n + f * .06; P(im, [(x, y), (x + R * math.cos(a), y + R * math.sin(a)), (x + R * math.cos(a + math.pi / n), y + R * math.sin(a + math.pi / n))], c, o)


def shade(o, c=('161a26', '222838', '2f3749', '415069')):
    return tint(o, c)
