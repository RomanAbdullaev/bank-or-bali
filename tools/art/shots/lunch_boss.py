"""«Пиджак для Палыча»: телефон ползёт; пиджак трещит, рядом витрина; пуговица сошлась; рукава до локтей."""
from shots.food import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import palych_v
from shots.lunch_phone import clock

JK = {'classic': NAVY, 'motley': VIOL, 'white': WHITE}


def pal(im, x, y, k, jacket, tilt=0, mirror=False, **kw):
    palych_v.jacket = jacket
    m = Man(im, palych_v, x, y, k, JK.get(jacket, BLACK), tilt=tilt, mirror=mirror).draw(**kw); palych_v.jacket = None
    if jacket == 'motley':
        dots(im, [(x + 2 * k, y + 128 * k), (x + 126 * k, y + 128 * k), (x + 112 * k, H), (x + 10 * k, H)], k); palych_v.below(m)
    return m


def dots(im, pts, k, clip=None):
    o = mask(im, [p + (1,) for p in pts]); o = o if clip is None else o & clip
    x0, y0 = min(p[0] for p in o), min(p[1] for p in o)
    for i in range(170):
        x, y = x0 + (i % 10 * 13 + i // 10 % 2 * 6 + 3) * k, y0 + i // 10 * 9 * k + 3
        plane(im, [(x, y - 5 * k), (x + 4 * k, y), (x, y + 5 * k), (x - 4 * k, y)], ('c03a5b', 'debd52', '8fe3a0', '81b7e2', 'e3775c')[i % 5], o)


def s1(f=0):
    im = new(); top(im, 26, wall='3a1a16'); d = (0, 5, -2, -5)[f]
    dish(im, 108, 124, 78, .62); mash(im, 86, 112, 34, 20); patty(im, 132, 132, 32, 18)
    compote(im, 438, 160, 1.3, f)
    for i in range(3):
        for s in (-1, 1):
            stroke(im, [(284 + (72 + i * 11) * s, 84 - i * 8), (284 + (80 + i * 12) * s, 124), (284 + (72 + i * 11) * s, 164 + i * 8)], GOLD, 4, 2)
    part(im, [(230 + d, 236), (346 + d, 232), (350 + d, 246), (236 + d, 248)], '3a1a16')
    at = phone(im, 284 + d, 134, 112, 196, 4 + d * .4, '263b84')
    P(im, [at(0, 0), at(1, 0), at(1, .52), at(0, .52)], '456fa6'); a = at(.5, .02); palych_v.jacket = None; lay(im, layer(palych_v, a[0] - 48, a[1] - 2, .74, tilt=4, mood='angry'), mask(im, [p + (1,) for p in (at(0, 0), at(1, 0), at(1, .52), at(0, .52))]))
    a = at(.5, .58); say(im, 'ПАЛЫЧ', a[0], a[1], 4, 'ffffff', True, 4)
    for u, c in ((.24, 'c03a5b'), (.76, '919445')):
        a = at(u, .84); part(im, oval(a[0], a[1], 14, 14, 14), c); stroke(im, [(a[0] - 6, a[1] + 2), (a[0], a[1] - 3), (a[0] + 6, a[1] + 2)], 'ffffff', 4, 4)
    im.rect(0, 228, W, 10, 'cd8d59'); im.rect(0, 238, W, 62, '2a191c')
    return im


def suit(im, x, y, kind, k=1.0):
    c = JK[kind]
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    stroke(im, q((0, 60), (0, 156)), TAN[2], 5 * k); part(im, q((-26, 154), (26, 154), (30, 162), (-30, 162)), TAN[3]); part(im, q((-10, 0), (-8, -26), (0, -32), (8, -26), (10, 0)), TAN[1])
    o = part(im, q((-12, 0, 1), (12, 0, 1), (38, 10), (44, 88), (30, 92, 1), (30, 56), (30, 104, 1), (-30, 104, 1), (-30, 56), (-30, 92, 1), (-44, 88), (-38, 10)), c[1]); part(im, q((12, 0), (38, 10), (44, 88), (30, 92), (30, 104), (12, 104)), c[2], o)
    if kind == 'motley':
        dots(im, q((-44, 0), (44, 0), (44, 104), (-44, 104)), k, o)
    part(im, q((-10, 0), (10, 0), (0, 46)), 'ffffff', o); part(im, q((-3, 4), (3, 4), (4, 38), (0, 44), (-4, 38)), '9e1e26', o); stroke(im, q((-12, 0), (-16, 22), (0, 50)), c[0], 4 * k, 2 * k, o); stroke(im, q((12, 0), (16, 22), (0, 50)), c[0], 4 * k, 2 * k, o)


def s2(f=0):
    im = new(); im.rect(0, 0, 252, H, '80432e')
    for x in range(0, 252, 24):
        im.rect(x, 0, 2, H, '6c2418')
    m = pal(im, 14, 26, 1.42, None, -6, talk=f != 0, mood='shock')
    arm_(m, -1, (16, 290), (20, 350))
    # шов трещит у плеча
    for i, (x, y) in enumerate(((46, 176), (40, 188), (50, 198))):
        stroke(im, [(x - 7, y), (x, y - 6), (x + 7, y)], 'ffffff', 3, 2)
    for a, b in (((26, 164), (12, 152)), ((22, 182), (6, 182)), ((28, 198), (14, 210))):
        if f % 2:
            stroke(im, [a, b], GOLD, 4, 2)
    k = 1.35; h = (194, 108); w = hold_wrist(h, -112, k, 9); arm_(m, 1, (222, 268), w, k, ('ffffff', 'd6c0c7')); hold(im, h, -78, -112, k, m.sk, lambda: phone(im, 194, 100, 26, 66, 12), 9)
    P(im, [(258, 0), (512, 0), (512, 300), (226, 300)], '2a191c'); o = P(im, [(266, 0), (512, 0), (512, 300), (236, 300)], '415069'); P(im, [(280, 32), (512, 32), (512, 226), (262, 226)], '6f82a0', o)
    for i in range(9):
        P(im, [(262 + i * 30, 0), (292 + i * 30, 0), (292 + i * 30, 26), (262 + i * 30, 26)], ('ffecdb', '9e1e26')[i % 2], o); part(im, oval(277 + i * 30, 26, 15, 9, 12), ('ffecdb', '9e1e26')[i % 2], o)
    P(im, [(262, 222), (512, 222), (512, 300), (240, 300)], '8797b0', o); im.rect(262, 220, 250, 4, 'b9c4d4')
    for x, kd in ((312, 'classic'), (392, 'motley'), (470, 'white')):
        suit(im, x, 82, kd, .86)
    x = 300 + f * 50; stroke(im, [(x, 40), (x - 26, 210)], '8797b0', 3, 3)
    return im


def s3a(f, kind):
    im = new('80432e')
    for x in range(0, W, 28):
        im.rect(x, 0, 2, H, '6c2418')
    P(im, [(108, 0), (416, 0), (416, 300), (108, 300)], INK); P(im, [(112, 0), (412, 0), (412, 300), (112, 300)], 'debd52'); im.rect(112, 0, 6, H, 'fce497'); im.rect(402, 0, 10, H, 'ae6942'); o = P(im, [(124, 0), (398, 0), (398, 300), (124, 300)], 'b9d9f0'); part(im, [(300, 0, 1), (350, 0, 1), (230, 300, 1), (180, 300, 1)], 'd6e4ee', o); part(im, [(366, 0, 1), (380, 0, 1), (260, 300, 1), (246, 300, 1)], 'd6e4ee', o)
    m = pal(im, 160, 4, 1.46, kind, 6, talk=f in (1, 2), blink=f == 3)
    x, y = 272, 274; part(im, oval(x, y - 6, 8, 8, 12), GOLD); part(im, oval(x - 1, y - 7, 5, 5, 10), 'fce497'); glint(im, x + 5, y - 13, (0, 6, 10, 5)[f])
    k = 1.4; w = (356, 208); o = mask(im, [(124, 0, 1), (398, 0, 1), (398, 300, 1), (124, 300, 1)]); u = (arm_(m, -1, (162, 280), (170, 350), clip=o), arm_(m, 1, (374, 268), w, k, (JK[kind][0], JK[kind][2]), clip=o))
    if kind == 'motley':
        for a in u:
            dots(im, [(100, 170), (420, 170), (420, H), (100, H)], 1.4, a)
    k = 1.4; thumb_(im, place(*w, 186, k, 1), m.sk, k)
    for i, (x, y) in enumerate(((50, 60), (80, 160), (460, 50), (446, 200), (32, 216))):
        glint(im, x, y, (0, 5, 9, 5)[(f + i) % 4], 'fce497')
    return im


def s3b(f, kind):
    im = new('80432e')
    for x in range(0, W, 28):
        im.rect(x, 0, 2, H, '6c2418')
    clock(im, 82, 96, 46, 10, 9 + f * .3); a = math.radians(f * 6 + 100); stroke(im, [(82, 96), (82 + 36 * math.cos(a), 96 + 36 * math.sin(a))], '9e1e26', 2)
    m = pal(im, 176, 4, 1.5, kind, 0, mood='flat')
    # рукав кончился у локтя, дальше голая рука
    k = 1.4; h = (346, 116); w = hold_wrist(h, -116, k, 10); u = (arm_(m, -1, (180, 280), (190, 350)), arm_(m, 1, (412, 238), w, k, end=.62))
    if kind == 'motley':
        for a in u:
            dots(im, [(150, 170), (450, 170), (450, H), (150, H)], 1.4, a)
    k = 1.4; hold(im, h, -84, -116, k, m.sk, lambda: phone(im, 346, 108, 28, 68, 6), 10)
    table(im, 236)
    for i in range(3):
        im.rect(410 + i * 22, 82, 10, 4, 'cd8d59')
    return im


SHOTS = {'1': s1, '2': s2}
for _k in JK:
    SHOTS['3a-' + _k] = lambda f, k=_k: s3a(f, k)
    SHOTS['3b-' + _k] = lambda f, k=_k: s3b(f, k)
