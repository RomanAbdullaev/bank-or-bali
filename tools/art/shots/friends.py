"""У Гоши дома: тёплые обои, гирлянда, самокаты, подарки, колпак, Гоша и Лена с руками."""
from shots.home import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_friend, npc_friend2
from shots.common import note  # noqa: F401

TEAL = ('81b7e2', '3d9a9a', '456fa6', '263b84')
BULB = ('fce497', 'e3775c', '8fe3a0', '81b7e2')


def room(im, y=212, c=('80432e', '6c2418')):
    im.rect(0, 0, W, y, c[0])
    for x in range(8, W, 40):
        im.rect(x, 0, 14, y, c[1])
    im.rect(0, y - 8, W, 8, '3a1a16'); im.rect(0, y - 8, W, 2, '94432e'); im.rect(0, y, W, H - y, '3a1a16')


def garland(im, f=0, pts=((0, 20), (130, 46), (256, 26), (390, 48), (512, 18)), n=17):
    stroke(im, list(pts), INK, 2, 2)
    for i in range(n):
        x = (i + .5) * W / n; j = max(0, max(a for a in range(len(pts) - 1) if pts[a][0] <= x)); a, b = pts[j], pts[j + 1]; y = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); on = (i + f) % 4 != 0
        part(im, oval(x, y + 10, 8, 9, 12), ('94432e' if on else '5b1018')) if on else None
        im.rect(x - 2, y, 4, 4, INK); part(im, [(x - 4, y + 4), (x + 4, y + 4), (x + 5, y + 10), (x, y + 16), (x - 5, y + 10)], BULB[i % 4] if on else '6a4d58')


def scooter(im, x, y, k=1.0, d=1, c=GREEN, wrap=False, f=0, o=None):
    """Электросамокат: (x, y) — низ заднего колеса, d — куда смотрит."""
    def q(*p):
        return [(x + a * k * d, y + b * k) + tuple(h) for a, b, *h in p]
    for a in (0, 104):
        u = q((a, -13))[0]; part(im, oval(*u, 14 * k, 14 * k), INK, o); part(im, oval(*u, 8 * k, 8 * k), STEEL[1], o); part(im, oval(*u, 3 * k, 3 * k, 8), INK, o)
    part(im, q((-10, -26), (4, -32), (18, -24), (82, -22), (84, -12), (14, -12), (0, -24)), c[1], o); stroke(im, q((16, -23), (80, -21)), c[0], 4 * k, 4 * k, o); stroke(im, q((80, -17), (98, -30)), c[2], 9 * k, 9 * k, o)
    stroke(im, q((104, -14), (88, -118)), STEEL[2], 8 * k, 7 * k, o); stroke(im, q((101, -18), (86, -116)), STEEL[0], 2 * k, 2 * k, o); stroke(im, q((74, -122), (104, -118)), INK, 8 * k, 8 * k, o); part(im, q((92, -112), (102, -111), (103, -101), (93, -101)), 'fce497', o)


def gift(im, x, y, w, h, c, rib='fce497', bow=True):
    box3(im, x, y - h, w, h, w * .3, c); P(im, [(x + w * .42, y - h), (x + w * .58, y - h), (x + w * .58, y), (x + w * .42, y)], rib); P(im, [(x + w * .42, y - h), (x + w * .58, y - h), (x + w * .88, y - h - w * .15), (x + w * .72, y - h - w * .15)], rib)
    if bow:
        a, b = x + w * .65, y - h - w * .07
        for s in (-1, 1):
            part(im, [(a, b), (a + 16 * s, b - 13), (a + 20 * s, b - 3), (a + 9 * s, b + 2)], rib); stroke(im, [(a + 3 * s, b - 2), (a + 13 * s, b - 6)], 'cd8d59', 2, 1)


def hat(im, m, k=1.0, c=('81b7e2', '456fa6', '263b84'), dx=0):
    """Колпак на макушке человека m."""
    u = m.pt(46 + dx, 14); v = m.pt(84 + dx, 11); t = m.pt(68 + dx, -36); o = part(im, [u + (1,), t + (1,), v + (1,), m.pt(65 + dx, 18)], c[1]); part(im, [m.pt(70 + dx, 17), t, v], c[2], o)
    for a in (.25, .55):
        stroke(im, [(u[0] + (t[0] - u[0]) * a, u[1] + (t[1] - u[1]) * a), (v[0] + (t[0] - v[0]) * a, v[1] + (t[1] - v[1]) * a)], 'fce497', 5 * m.k, 5 * m.k, o)
    part(im, oval(t[0], t[1], 7 * m.k, 7 * m.k, 10), 'c03a5b')


def gosha(im, x, y, k, **kw):
    m = Man(im, npc_friend, x, y, k, RED, **kw).torso(); a, b = extent(npc_friend)
    for i in range(6):                                    # клетка рубашки ниже портрета
        u = x + (a + 12 + i * 20) * k; stroke(im, [(u, y + 122 * k), (u, m.bottom)], INK, 3 * k, 3 * k) if y + 122 * k < m.bottom else None
    for j in range(5):
        v = y + (136 + j * 16) * k
        if v < m.bottom:
            stroke(im, [(x + (a + 6) * k, v), (x + (b - 6) * k, v)], INK, 3 * k, 3 * k)
    return m


def lena(im, x, y, k, arms='lr', **kw):
    """Корпус с талией. arms — какие руки просто опущены (l — левая в кадре, r — правая); остальные рисует сцена."""
    m = Man(im, npc_friend2, x, y, k, TEAL, **kw)
    def q(*p):
        return [(x + u * k, y + v * k) for u, v in p]
    o = part(im, [t + (1,) if i < 2 else t for i, t in enumerate(q((24, 120), (104, 120), (100, 146), (94, 172), (98, 230), (32, 230), (35, 172), (28, 146)))], TEAL[1]); part(im, q((86, 118), (106, 118), (100, 146), (94, 172), (100, 232), (80, 232), (80, 170)), TEAL[2], o)
    for p in (((40, 150), (48, 160), (60, 162)), ((90, 150), (80, 160), (72, 161)), ((44, 176), (42, 200), (46, 228))):
        stroke(im, q(*p), TEAL[2 if p[0][0] < 90 else 3], 2.4 * k, 1, o)
    for s in [v for n, v in (('l', -1), ('r', 1)) if n in arms]:
        limb2(im, *q((64 + 42 * s, 121), (64 + 54 * s, 176), (64 + 50 * s, 236)), k, m.sk, light=(-1, -.3))
    return m


def lsh(m, s):
    """Плечо Лены: внутри силуэта майки."""
    return (m.x + (64 + 37 * s) * m.k, m.y + 124 * m.k)


def gsh(m, s):
    """Плечо Гоши."""
    return (m.x + (64 + 46 * s) * m.k, m.y + 119 * m.k)


def larm(m, s, e, w):
    limb2(m.im, lsh(m, s), e, w, m.k, m.sk); return deg(e, w)


def garm(m, s, e, w, at=None):
    limb2(m.im, at or gsh(m, s), e, w, m.k, RED, False, 1, (RED[0], RED[1])); return deg(e, w)


def candle(im, x, y, h, f=0, lit=True, lean=0, c='81b7e2', k=1.0):
    P(im, [(x - 3 * k, y - h), (x + 3 * k, y - h), (x + 3 * k, y), (x - 3 * k, y)], c); P(im, [(x - 3 * k, y - h), (x - 1 * k, y - h), (x - 1 * k, y), (x - 3 * k, y)], 'ffffff'); stroke(im, [(x, y - h), (x, y - h - 4 * k)], INK, 1.6, 1.6)
    if lit:
        d = lean + (0, 2, 0, -2)[f % 4] * k; part(im, [(x - 5 * k, y - h - 6 * k), (x + d, y - h - 22 * k, 1), (x + 5 * k, y - h - 6 * k), (x, y - h - 1 * k)], 'e3775c'); part(im, [(x - 2.6 * k, y - h - 6 * k), (x + d * .7, y - h - 15 * k, 1), (x + 2.6 * k, y - h - 6 * k), (x, y - h - 2 * k)], 'fce497')


def board(im, x0, y0, x1, y1):
    P(im, [(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8)], STEEL[2]); P(im, [(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y0 - 5), (x0 - 8, y0 - 5)], STEEL[0]); o = P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'ffffff'); P(im, [(x0, y1 - 5), (x1, y1 - 5), (x1, y1), (x0, y1)], 'd6c0c7', o); return o


def pyramid(im, x, y, w, h, tiers=4, c='9e1e26', t=4, part_=1.0):
    """Пирамида маркером: (x, y) — вершина; part_ — сколько проведено."""
    A, B, C = (x, y), (x + w / 2, y + h), (x - w / 2, y + h); segs = [(A, B), (B, C)] + [((x - w / 2 * i / tiers, int(y + h * i / tiers)), (x + w / 2 * i / tiers, int(y + h * i / tiers))) for i in range(1, tiers)] + [(C, A)]; n = part_ * len(segs); tip = A
    for i, (p, q) in enumerate(segs):
        u = max(0, min(1, n - i))
        if u:
            tip = (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            if p[1] == q[1]:
                im.rect(int(min(p[0], tip[0])), int(p[1] - t / 2), int(abs(tip[0] - p[0])) + 1, t, c)
            else:
                stroke(im, [p, tip], c, t, t)
    return tip


def marker(im, w, deg, k, up=1, c='9e1e26'):
    """Маркер поверх кисти grip."""
    q = axis(w[0], w[1], deg, k, up); stroke(im, q((20, 16), (32, -36)), 'eee2e6', 10 * k, 10 * k); stroke(im, q((32, -36), (34, -46)), c, 8 * k, 5 * k)


FUR = ('b86640', '94432e', '6c2418')
BLOND = ('fce497', 'debd52', 'ae6942')


def gosha_back(im, x, y, k, shirt=True):
    """Гоша со спины: крупнее героя, рубашка в клетку."""
    def q(*p):
        return [(x + a * k, y + b * k) for a, b in p]
    back(im, x, y, k, SKINS[1], RED if shirt else WHITE, FUR, collar='820f0f' if shirt else 'd6c0c7')
    if shirt:
        o = mask(im, [p + (1,) for p in q((-70, 300), (-68, 150), (-58, 114), (-36, 98), (0, 102), (36, 98), (58, 114), (68, 150), (70, 300))])
        for a in range(-54, 70, 27):
            stroke(im, q((a, 90), (a * 1.1, 300)), INK, 3 * k, 3 * k, o)
        for b in range(120, 300, 26):
            stroke(im, q((-72, b), (72, b)), INK, 3 * k, 3 * k, o)


def lena_back(im, x, y, k):
    """Лена со спины: хвост фонтаном, голые плечи."""
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    for s in (-1, 1):
        limb2(im, q((41 * s, 113))[0], q((54 * s, 164))[0], q((44 * s, 218))[0], k, SKINS[1], light=(-1, -.3))
    b = part(im, q((-44, 300, 1), (-46, 150), (-52, 112), (-30, 96), (0, 90), (30, 96), (52, 112), (46, 150), (44, 300, 1)), SKINS[1][1]); o = part(im, q((-44, 300, 1), (-46, 150), (-42, 122), (-32, 98, 1), (-22, 96, 1), (-14, 124), (14, 124), (22, 96, 1), (32, 98, 1), (42, 122), (46, 150), (44, 300, 1)), TEAL[1]); part(im, q((24, 120), (42, 122), (46, 150), (44, 300), (26, 300)), TEAL[2], o); stroke(im, q((-34, 130), (-36, 260)), TEAL[0], 4 * k, 2 * k, o)
    part(im, q((-12, 56), (12, 56), (15, 94), (0, 98), (-15, 94)), SKINS[1][2])
    h = part(im, q((-25, 38), (-24, 18), (0, 2), (24, 18), (25, 38), (17, 64), (0, 70), (-17, 64)), BLOND[1]); part(im, q((-25, 38), (-22, 18), (-4, 4), (-10, 30), (-12, 62)), BLOND[0], h); part(im, q((14, 8), (24, 18), (25, 38), (17, 64), (8, 66), (15, 38)), BLOND[2], h)
    for p in (((0, 4), (-26, -14), (-42, 10), (-38, 34)), ((0, 4), (-10, -22), (-30, -14)), ((0, 4), (10, -22), (32, -14), (40, 12)), ((0, 4), (26, -8), (44, 14), (42, 38)), ((0, 4), (0, 20), (-6, 52))):
        stroke(im, q(*p), BLOND[2], 12 * k, 3 * k); stroke(im, [(a - 1, b - 1) for a, b in q(*p)], BLOND[1], 9 * k, 2 * k); stroke(im, [(a - 2, b - 2) for a, b in q(*p)], BLOND[0], 3 * k, 1)
    part(im, q((-8, 0), (8, 0), (7, 9), (-7, 9)), 'c03a5b')
