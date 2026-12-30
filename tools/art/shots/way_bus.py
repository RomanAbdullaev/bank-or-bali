"""Дорога на работу: герой выходит из подъезда, садится в автобус, заходит в банк. У каждой сцены восемь шагов: a — первые
четыре кадра, b — последние. Герой идёт от зрителя, поэтому виден целиком: ноги, руки, портфель.

Кадр собирает игра из трёх слоёв, чтобы каждый день дорога была другой:
  фон                way-bus-1a, way-bus-2a-c<цвет>, way-bus-3a
  то, что меняется   way-bus-car-1a-c<цвет> (автобус вдали), way-bus-ride-r<набор> (пассажиры), way-bus-crowd-p<набор> (люди у банка)
  герой              way-bus-hero-1a … 3b, свой для тона кожи и героини
Дождь и створки — на фоне: из верхних слоёв вырезаны их точки (cut)."""
import functools
import math
import os

from shots.street import *  # noqa: F401, F403
from shots.home import city

TROUSERS = ('415069', '2f3749', '222838', '161a26')
CASE = ('b86640', '94432e', '80432e', '3a1a16')
# автобус: блик, борт, низ, створки, полоса
BUSES = [('c03a5b', '9e1e26', '5b1018', '820f0f', 'ffecdb'), ('81b7e2', '456fa6', '263b84', '2f4f86', 'ffecdb'), ('919445', '5e6c37', '3c4a31', '4a5730', 'ffecdb'),
         ('fce497', 'debd52', 'ae6942', 'b8863a', '9e1e26'), ('ffffff', 'eee2e6', '997d84', 'c0a6ae', '456fa6')]
FEET = 338                                                  # высота фигуры при k = 1


def walker(im, x, feet, k, t, sk, lady=False, clip=None, still=False):
    """Герой со спины в полный рост: (x, feet) — точка между ступнями, t — шаг."""
    from shots.arms import hero_back
    y = feet - FEET * k + (0 if still else (0, -2)[t % 2] * k)
    s = 0 if still else (1, 0, -1, 0)[t % 4]
    w = .84 if lady else 1

    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    g = Img(W, H)
    # ноги: поднятая ступня видна подошвой и выше, опорная — на земле
    for side in (-1, 1):
        up = 15 if s == side else 0
        a, b = 21 * side * w, 24 * side * w
        o = part(g, q((a - 20, 180, 1), (a + 20, 180, 1), (b + 15, 262 - up * .4), (b + 13, 320 - up, 1), (b - 13, 320 - up, 1), (b - 15, 262 - up * .4)), TROUSERS[1])
        part(g, q((a - 20, 180), (a - 8, 180), (b - 7, 320 - up), (b - 13, 320 - up), (b - 15, 262)), TROUSERS[0], o)
        part(g, q((a + 10, 180), (a + 20, 180), (b + 15, 262), (b + 13, 320 - up), (b + 6, 320 - up)), TROUSERS[2], o)
        part(g, q((b - 14, 316 - up), (b + 14, 316 - up), (b + 16, 332 - up), (b + 10, 338 - up), (b - 10, 338 - up), (b - 16, 332 - up)), '2a191c')
        stroke(g, q((b - 11, 335 - up), (b + 11, 335 - up)), '94432e' if up else '402b2f', 3 * k, 3 * k)
    # портфель — у правой ноги, за кистью
    c = q((69 * w, 214))[0]; d = s * 5
    z = rot(c[0] + d * k, c[1], s * 3, k)
    stroke(g, z((-9, 6), (-8, -6), (8, -6), (9, 6)), CASE[3], 4 * k, 4 * k)
    o = P(g, z((-27, 4), (27, 4), (29, 44), (-29, 44)), CASE[1]); P(g, z((14, 4), (27, 4), (29, 44), (15, 44)), CASE[2], o); stroke(g, z((-26, 6), (26, 6)), CASE[0], 3 * k, 3 * k, o)
    stroke(g, z((-28, 21), (28, 21)), CASE[3], 2 * k, 2 * k, o); P(g, z((-4, 17), (4, 17), (4, 26), (-4, 26)), GOLD, o)
    # пиджак с рукавами: рисунок спины до подола
    b = Img(W, H); hero_back(b, x, y, k, sk, lady, t)
    hem = y + 196 * k
    for v in range(max(0, int(hem)), H):
        for u in range(W):
            b.px[v * W + u] = None
    m = {(i % W, i // W) for i, c_ in enumerate(b.px) if c_}
    for side in (-1, 1):                                    # рукав отделён от спины складкой, снизу — кисть
        e = 47 * side * w
        stroke(b, q((e * .98, 128), (e, 160), (e * .98, 197)), HERO[3], 3 * k, 2 * k, m)
        h = q((58 * side * w + (d if side > 0 else -d), 196))[0]
        n = rot(h[0], h[1], -4 * side, k)
        o = part(g, n((-9, -4), (9, -4), (11, 10), (8, 22), (0, 25), (-8, 22), (-11, 10)), sk[1])
        part(g, n((3, -4), (9, -4), (11, 10), (8, 22), (2, 24)), sk[2], o)
        for i in (-4, 1, 6):
            stroke(g, n((i, 11), (i, 22)), sk[2], 2 * k, 1, o)
        P(g, n((-11, -6), (11, -6), (10, 2), (-10, 2)), 'eee2e6')
    stroke(b, q((-46 * w, 194), (46 * w, 194)), HERO[3], 3 * k, 3 * k, m)
    lay(g, b)
    lay(im, g, clip)


def shade(im, x, y, r):
    part(im, oval(x, y, r, r * .16), '222838')


def morning(im, x0, y0, x1, y1, seed=4):
    """Утро в проёме: серо-синее небо со светлой полосой у горизонта и дома с редкими окнами."""
    o = P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '5b6d89'); h = y1 - y0
    P(im, [(x0, y0 + h * .3), (x1, y0 + h * .3), (x1, y1), (x0, y1)], '8797b0', o); P(im, [(x0, y0 + h * .52), (x1, y0 + h * .52), (x1, y1), (x0, y1)], 'e0a377', o)
    r = random.Random(seed)
    for c, hh in (('5b6d89', .52), ('415069', .36)):
        x = x0 - 8
        while x < x1:
            w = r.randint(24, 40); v = y1 - h * (hh + r.uniform(-.1, .12)); P(im, [(x, v), (x + w, v), (x + w, y1), (x, y1)], c, o)
            for a in range(int(x) + 5, int(x + w) - 6, 10):
                for b in range(int(v) + 7, int(y1) - 4, 13):
                    if r.random() < .22:
                        P(im, [(a, b), (a + 4, b), (a + 4, b + 6), (a, b + 6)], 'fce497', o)
            x += w + r.randint(0, 4)
    return o


def bus(im, x, y, k=1.0, clip=None, c=BUSES[0]):
    """Автобус издалека, мордой к нам: (x, y) — середина низа."""
    def r(a, b, w, h, c):
        P(im, [(x + a * k, y + b * k), (x + (a + w) * k, y + b * k), (x + (a + w) * k, y + (b + h) * k), (x + a * k, y + (b + h) * k)], c, clip)
    r(-26, -8, 10, 10, INK); r(16, -8, 10, 10, INK); r(-30, -66, 60, 60, c[1]); r(20, -66, 10, 60, c[2]); r(-30, -66, 60, 3, c[0]); r(-25, -50, 50, 24, '81b7e2'); r(-25, -50, 16, 24, 'b9d9f0'); r(-1, -50, 2, 24, c[2]); r(-14, -63, 28, 9, INK); r(-9, -61, 18, 5, '8fe3a0'); r(-26, -18, 9, 6, 'fce497'); r(17, -18, 9, 6, 'fce497')


def cut(im, *front):
    """Убрать из слоя точки, которые на фоне закрыты передним планом: дождём, столбом, створками."""
    for draw in front:
        g = Img(W, H); draw(g)
        for i, c in enumerate(g.px):
            if c:
                im.px[i] = None
    return im


def box(x0, y0, x1, y1):
    return {(x, y) for x in range(int(x0), int(x1)) for y in range(int(y0), int(y1))}


# ---------- люди: лица толпы из Faces/big_*.png ----------
FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Game', 'Assets', 'Art', 'Gen', 'Faces')


@functools.lru_cache(None)
def face(name):
    from pix import load_png
    return load_png(os.path.join(FACES, 'big_' + name + '.png'))


@functools.lru_cache(None)
def cloth(name):
    """Свет, основной, тень, складка одежды — из нижних строк портрета."""
    p = face(name); n = {}
    for i in range(120 * 128, 128 * 128):
        c = p.px[i]
        if c:
            n[c] = n.get(c, 0) + 1
    main = max(n, key=n.get)

    def mul(q):
        return '%02x%02x%02x' % tuple(max(0, min(255, int(v * q))) for v in main[:3])
    return mul(1.18), mul(1), mul(.78), mul(.58)


def bust(im, name, x, y, k, mirror=False, clip=None):
    """Портрет по центру x от строки y в масштабе k: каждая точка — самый частый цвет своего участка."""
    p = face(name); n = int(128 * k)
    for v in range(n):
        for u in range(n):
            a = {}
            for j in range(3):
                for i in range(3):
                    m = int((u + (i + .5) / 3) / k); m = 127 - m if mirror else m
                    c = p.px[min(127, int((v + (j + .5) / 3) / k)) * 128 + max(0, min(127, m))]; a[c] = a.get(c, 0) + 1
            c = max(a, key=a.get); q = (int(x - 64 * k) + u, int(y) + v)
            if c and (clip is None or q in clip):
                im.set(q[0], q[1], c)


def passer(im, x, feet, k, name, pose='pockets', f=0, mirror=False, brolly='9e1e26', trousers=TROUSERS):
    """Прохожий лицом к нам в полный рост. pose: pockets — руки в карманах, brolly — в одной зонт, bag — в одной сумка."""
    y = feet - FEET * k; b = (0, 0, 1, 1)[f]; c = cloth(name); sk = skin_of(name); d = -1 if mirror else 1

    def q(*p, dy=0):
        return [(x + a * d * k, y + (v + dy) * k) + tuple(h) for a, v, *h in p]
    part(im, oval(x, feet, 60 * k, 9 * k), '222838')
    for s in (-1, 1):                                       # ноги и ботинки
        o = part(im, q((s * 22 - 17, 215, 1), (s * 22 + 17, 215, 1), (s * 23 + 12, 322, 1), (s * 23 - 12, 322, 1)), trousers[1]); part(im, q((s * 22 + 5, 215), (s * 22 + 17, 215), (s * 23 + 12, 322), (s * 23 + 3, 322)), trousers[2], o)
        part(im, q((s * 23 - 14, 318), (s * 23 + 14, 318), (s * 27 + 16, 334), (s * 27 + 12, 339), (s * 27 - 14, 339), (s * 27 - 17, 333)), '2a191c')
    if pose == 'brolly':                                    # купол за головой, ручка — сбоку от лица
        q0, q = q, lambda *p, dy=0: q0(*[(a + 20,) + tuple(r) for a, *r in p], dy=dy)
        o = part(im, q((-92, 6), (-70, -34), (-22, -58), (30, -58), (78, -34), (100, 6), (68, -2), (36, 6), (4, -2), (-28, 6), (-60, -2), dy=b), brolly)
        part(im, q((40, -54), (78, -34), (100, 6), (68, -2), (60, -30), dy=b), INK2(brolly), o); stroke(im, q((4, -56), (4, -2), dy=b), INK2(brolly), 2, 1, o); stroke(im, q((-22, -56), (-28, 4), dy=b), INK2(brolly), 2, 1, o)
        stroke(im, q((4, -68), (4, -56), dy=b), INK, 3, 3)
        q = q0
    # пальто: продолжает плечи портрета
    o = part(im, q((-56, 122), (56, 122), (53, 170), (56, 234, 1), (-56, 234, 1), (-53, 170)), c[1]); part(im, q((26, 122), (56, 122), (53, 170), (56, 234), (34, 234)), c[2], o); part(im, q((-56, 122), (-44, 122), (-42, 234), (-56, 234)), c[0], o)
    stroke(im, q((0, 124), (0, 234)), c[3], 2, 2, o); stroke(im, q((-55, 231), (55, 231)), c[3], 2, 2, o)
    bust(im, name, x, y + b * k, k, mirror)
    for s in (-1, 1):
        if s == 1 and pose != 'pockets':
            continue
        arm = [(s * 44, 124), (s * 60, 160), (s * 40, 200)]    # локоть в сторону, кисть в кармане
        limb_(im, q(*arm), k, c, s * d); stroke(im, q((s * 24, 198), (s * 46, 208)), c[3], 3 * k, 3 * k)
    if pose == 'bag':
        P(im, q((36, 222), (84, 222), (90, 282), (30, 282)), CASE[1]); P(im, q((70, 222), (84, 222), (90, 282), (74, 282)), CASE[2]); stroke(im, q((44, 222), (48, 204), (72, 204), (76, 222)), CASE[3], 4 * k, 4 * k)
        limb_(im, q((44, 124), (59, 156), (60, 192)), k, c, d); fist(im, q, 60, 200, k, sk)
    if pose == 'brolly':
        stroke(im, q((46, -4), (46, 150), dy=b), INK, 4 * k, 4 * k)
        limb_(im, q((44, 124), (68, 168), (54, 142), dy=b), k, c, d); fist(im, q, 47, 128 + b, k, sk)


def INK2(c):
    return '%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * .68) for i in (0, 2, 4))


def skin_of(name):
    """Тон кисти — по лицу: самый частый цвет в середине портрета, подобранный к рампам."""
    p = face(name); n = {}
    for v in range(62, 84):
        for u in range(48, 80):
            c = p.px[v * 128 + u]
            if c:
                n[c] = n.get(c, 0) + 1
    m = max(n, key=n.get)
    return min(SKINS.values(), key=lambda s: sum(abs(int(s[1][i * 2:i * 2 + 2], 16) - m[i]) for i in range(3)))


def limb_(im, pts, k, c, side):
    """Рукав: плечо, локоть, запястье; сужается к манжете, снаружи тень или свет."""
    s, e, w = pts; t = c[1] if side < 0 else c[2]
    low = (s[0] + (e[0] - s[0]) * .2, s[1] + (e[1] - s[1]) * .2)   # складка у тела — ниже плеча, сам верх рукава круглый
    stroke(im, [low, e], c[3], 30 * k, 27 * k); stroke(im, [e, w], c[3], 27 * k, 21 * k); part(im, oval(e[0], e[1], 13.5 * k, 13.5 * k), c[3])
    part(im, oval(s[0], s[1], 13.5 * k, 15 * k), t); stroke(im, [s, e], t, 27 * k, 23 * k); part(im, oval(e[0], e[1], 11.5 * k, 11.5 * k), t); stroke(im, [e, w], t, 23 * k, 17 * k)
    if side < 0:
        stroke(im, [(s[0] - 8 * k, s[1]), (e[0] - 6 * k, e[1])], c[0], 5 * k, 3 * k)


def fist(im, q, x, y, k, sk):
    """Кулак вокруг ручки: четыре пальца спереди, большой сверху."""
    o = part(im, q((x - 11, y - 9), (x + 9, y - 11), (x + 12, y + 6), (x + 6, y + 12), (x - 9, y + 11)), sk[1]); part(im, q((x + 3, y - 10), (x + 12, y + 6), (x + 6, y + 12), (x, y + 11)), sk[2], o)
    for i in (-3, 3):
        stroke(im, q((x - 10, y + i), (x + 4, y + i)), sk[3], 1, 1, o)
    stroke(im, q((x - 8, y - 8), (x + 5, y - 9)), sk[0], 4 * k, 3 * k)


def stop(im):
    im.rect(312, 96, 4, 90, STEEL[2]); P(im, [(300, 84), (328, 84), (328, 112), (300, 112)], '456fa6'); say(im, 'А', 314, 91, 3, 'ffffff', True)


def home_rain(im, f):
    rain(im, f, 226, 34, 'd6c0c7', 176, 336, 12)


def home(t):
    """Изнутри подъезда: двери распахнуты в утро."""
    im = new('3a1a16'); f = t % 4
    im.rect(0, 0, W, 226, '5e6c37'); im.rect(0, 0, W, 92, '919445'); im.rect(0, 92, W, 4, '3c4a31')
    P(im, [(0, 226), (W, 226), (W, H), (0, H)], '6a4d58')
    for i in range(-6, 7):                                  # плитка сходится к двери
        stroke(im, [(256 + i * 26, 226), (256 + i * 74, 300)], '402b2f', 2, 2)
    for v in (238, 256, 280):
        im.rect(0, v, W, 2, '402b2f')
    x0, x1, y0, y1 = 176, 336, 12, 230
    P(im, [(x0 - 12, 0), (x1 + 12, 0), (x1 + 12, y1), (x0 - 12, y1)], '80432e'); P(im, [(x0 - 12, 0), (x0 - 6, 0), (x0 - 6, y1), (x0 - 12, y1)], 'b86640')
    o = morning(im, x0, y0, x1, 170); g = P(im, [(x0, 164), (x1, 164), (x1, y1), (x0, y1)], '5b6d89'); im.rect(x0, 164, x1 - x0, 4, '8797b0'); im.rect(x0, 184, x1 - x0, 2, '415069')
    part(im, oval(290, 212, 34, 5), '8797b0', g)
    stop(im); home_rain(im, f)
    for s, a, b in ((-1, x0, 128), (1, x1, 384)):            # створки внутрь
        d = P(im, [(a, y0), (b, y0 - 12), (b, y1 + 22), (a, y1)], '94432e' if s < 0 else '80432e'); P(im, [(a + (b - a) * .2, 34), (a + (b - a) * .8, 28), (a + (b - a) * .8, 122), (a + (b - a) * .2, 120)], '8797b0', d); stroke(im, [(a + (b - a) * .3, 104), (a + (b - a) * .6, 46)], 'b9d9f0', 4, 2, d); stroke(im, [(a + (b - a) * .78, 142), (a + (b - a) * .78, 168)], GOLD, 5, 5, d)
    for i in range(6):                                      # почтовые ящики
        a, b = 14 + i % 3 * 34, 58 + i // 3 * 44; P(im, [(a, b), (a + 30, b), (a + 30, b + 38), (a, b + 38)], STEEL[1]); P(im, [(a + 24, b), (a + 30, b), (a + 30, b + 38), (a + 24, b + 38)], STEEL[2]); im.rect(a + 5, b + 8, 18, 4, INK); im.rect(a + 12, b + 24, 5, 5, GOLD)
    P(im, [(33, 60), (52, 55), (55, 69), (36, 74)], CREAM); stroke(im, [(38, 66), (50, 63)], 'c0a6ae', 2)
    for i in range(6):                                      # батарея
        P(im, [(408 + i * 15, 158), (419 + i * 15, 158), (419 + i * 15, 214), (408 + i * 15, 214)], 'eee2e6'); im.rect(415 + i * 15, 158, 4, 56, 'c0a6ae')
    im.rect(402, 164, 98, 4, 'd6c0c7'); im.rect(402, 204, 98, 4, 'd6c0c7'); P(im, [(424, 36), (488, 36), (488, 82), (424, 82)], CREAM); say(im, 'ДОМ 3', 456, 46, 2, '9e1e26', True)
    for i in range(2):
        im.rect(432, 66 + i * 7, 46 - i * 12, 2, 'c0a6ae')
    part(im, [(196, 232, 1), (316, 232, 1), (346, 262, 1), (166, 262, 1)], '9e1e26'); im.rect(168, 259, 176, 3, '5b1018')
    return im


def home_bus(t, c):
    """К остановке подъезжает автобус."""
    im = Img(W, H); bus(im, 210, 172 + t * 2.4, .42 + t * .055, box(176, 12, 336, 230), BUSES[c]); return cut(im, stop, lambda g: home_rain(g, t % 4))


def home_hero(t, sk, lady):
    im = Img(W, H); u = t / 7; k = .86 - .32 * u; y = 294 - 74 * u; shade(im, 256, y, 62 * k); walker(im, 256, y, k, t, sk, lady); return im


WINDOWS = (8, 100, 356, 448)
# пассажиры: (окно, сдвиг, лицо, отражён)
RIDERS = [((0, 22, 'f13', 0), (0, 62, 'm03', 1), (1, 46, 'm12', 0), (2, 24, 'f17', 1), (3, 28, 'm07', 0)),
          ((0, 44, 'm21', 0), (1, 22, 'f06', 0), (1, 62, 'f19', 1), (2, 48, 'm04', 1), (3, 26, 'f02', 0)),
          ((0, 20, 'm15', 1), (1, 50, 'f09', 1), (2, 22, 'm16', 0), (2, 62, 'f22', 1)),
          ((0, 24, 'f15', 0), (0, 62, 'f20', 0), (1, 24, 'm02', 1), (1, 62, 'm22', 0), (2, 42, 'm10', 0), (3, 28, 'f11', 1)),
          ((1, 40, 'm05', 0), (2, 22, 'f03', 0), (2, 62, 'm13', 1), (3, 26, 'm06', 1)),
          ((0, 38, 'f08', 1), (1, 24, 'm23', 0), (1, 62, 'f14', 1), (2, 40, 'm00', 0), (3, 28, 'f18', 0))]


def board_rain(im, f):
    rain(im, f, 236, 60, 'd6c0c7')


def riders(f, n):
    """Пассажиры в окнах: видны голова и плечи."""
    im = Img(W, H); b = (0, 1, 0, 1)[f]
    for i, a, name, m in RIDERS[n]:
        x = WINDOWS[i]; w = 82 if x < 440 else 54; bust(im, name, x + a, 66 + (a % 3) * 3 + b, .55, m, box(x, 50 + b, x + w, 132 + b))
    return cut(im, lambda g: board_rain(g, f))


def board(t, c):
    """Автобус бортом к нам, дверь открыта; на последнем шаге створки закрываются."""
    c = BUSES[c]; im = new(); f = t % 4; morning(im, 0, 0, W, 90, 8); im.rect(0, 90, W, 160, '415069')
    P(im, [(0, 236), (W, 236), (W, H), (0, H)], '6a4d58'); im.rect(0, 236, W, 5, '997d84')
    for i in range(9):
        stroke(im, [(i * 74 - 40, 241), (i * 96 - 130, 300)], '402b2f', 2, 2)
    im.rect(0, 266, W, 2, '402b2f')
    b = (0, 1, 0, 1)[f]                                     # мотор: кузов дрожит на пиксель
    P(im, [(-4, 10 + b), (500, 10 + b), (508, 30 + b), (508, 214 + b), (-4, 214 + b)], c[1]); im.rect(0, 10 + b, 500, 5, c[0]); im.rect(0, 186 + b, 508, 28, c[2]); im.rect(0, 146 + b, 508, 5, c[4])
    for x in (70, 436):
        part(im, oval(x, 214, 35, 32), c[2]); part(im, oval(x, 220, 28, 28), INK); part(im, oval(x, 220, 13, 13), STEEL[1]); part(im, oval(x, 220, 5, 5), STEEL[3])
    for i, x in enumerate(WINDOWS):
        w = 82 if x < 440 else 54; o = P(im, [(x, 50 + b), (x + w, 50 + b), (x + w, 132 + b), (x, 132 + b)], 'debd52'); P(im, [(x, 50 + b), (x + w * .5, 50 + b), (x + w * .2, 132 + b), (x, 132 + b)], 'fce497', o)
        for a, v, m, n in ((x - 3, 47, w + 6, 3), (x - 3, 132, w + 6, 3), (x - 3, 47, 3, 88), (x + w, 47, 3, 88)):
            im.rect(a, v + b, m, n, INK)
    P(im, [(22, 20 + b), (170, 20 + b), (170, 42 + b), (22, 42 + b)], INK); say(im, '3', 38, 24 + b, 3, 'fce497', True); say(im, 'БАНК', 104, 24 + b, 3, '8fe3a0', True)
    x0, x1 = 200, 328                                       # проём двери
    P(im, [(x0 - 6, 18 + b), (x1 + 6, 18 + b), (x1 + 6, 220 + b), (x0 - 6, 220 + b)], INK); d = P(im, [(x0, 24 + b), (x1, 24 + b), (x1, 214 + b), (x0, 214 + b)], 'cd8d59'); P(im, [(x0, 24 + b), (x1, 24 + b), (x1, 70 + b), (x0, 70 + b)], 'debd52', d)
    im.rect(x0, 180 + b, x1 - x0, 34, '80432e'); im.rect(x0, 180 + b, x1 - x0, 3, 'b86640'); im.rect(x0, 197 + b, x1 - x0, 3, 'b86640'); im.rect(x1 - 18, 40 + b, 4, 142, GOLD); im.rect(x0 + 14, 40 + b, 4, 142, GOLD)

    def leaf(a, w):
        P(im, [(a, 24 + b), (a + w, 24 + b), (a + w, 214 + b), (a, 214 + b)], c[3]); g = P(im, [(a + 5, 32 + b), (a + w - 5, 32 + b), (a + w - 5, 168 + b), (a + 5, 168 + b)], '81b7e2')
        stroke(im, [(a + w * .3, 150 + b), (a + w * .7, 60 + b)], 'b9d9f0', max(2, w * .1), 2, g)
    if t < 7:
        leaf(x0, 14); leaf(x1 - 14, 14)
    else:
        w = (x1 - x0) // 2
        for a in (x0, x0 + w):                              # стекло прозрачное: герой виден в просвет
            for v0, v1, a0, a1 in ((24, 32, 0, w), (168, 214, 0, w), (32, 168, 0, 7), (32, 168, w - 7, w)):
                im.rect(a + a0, v0 + b, a1 - a0, v1 - v0, c[3])
            stroke(im, [(a + 14, 150 + b), (a + 26, 118 + b)], 'b9d9f0', 4, 2); im.rect(a + w - 1, 24 + b, 2, 190, INK)
    im.rect(338, 160 + b, 16, 8, 'debd52'); im.rect(338, 160 + b, 16, 2, 'fce497')
    for i in range(3):                                      # выхлоп
        part(im, oval(4 + i * 9, 226 - i * 7 - f * 2, 9 - i * 2, 7 - i), '997d84')
    board_rain(im, f); return im


def board_hero(t, sk, lady):
    """Герой поднимается в дверь; за закрытыми створками виден сквозь стекло."""
    im = Img(W, H); f = t % 4; b = (0, 1, 0, 1)[f]; u = t / 6
    if t < 7:
        k = .86 - .36 * u; y = 296 - 98 * u + (0 if t < 5 else b)
        shade(im, 264, y, 62 * k) if t < 4 else None
        walker(im, 264, y, k, t, sk, lady, box(200, 24 + b, 328, 214 + b) if t > 4 else None)
    else:
        walker(im, 234, 198 + b, .5, 0, sk, lady, box(207, 32 + b, 257, 168 + b) | box(271, 32 + b, 321, 168 + b), True)
        cut(im, lambda g: [stroke(g, [(a + 14, 150 + b), (a + 26, 118 + b)], 'b9d9f0', 4, 2) for a in (200, 264)])
    return cut(im, lambda g: board_rain(g, f))


# люди у банка: (x, ступни, масштаб, лицо, поза, отражён, зонт); птицы — ('bird', x, y, сторона)
CROWD = [((48, 262, .54, 'f06', 'brolly', 0, '9e1e26'), (452, 258, .53, 'm17', 'bag', 0, None)),
         ((60, 258, .53, 'm12', 'pockets', 0, None), (420, 246, .5, 'f17', 'brolly', 1, '456fa6'), (472, 264, .54, 'm20', 'pockets', 0, None)),
         (('bird', 60, 250, 1), ('bird', 92, 262, -1), ('bird', 30, 268, 1), (450, 260, .54, 'f04', 'bag', 1, None)),
         ((42, 264, .54, 'm19', 'pockets', 1, None), (94, 246, .5, 'f13', 'bag', 0, None), (456, 260, .53, 'm03', 'brolly', 1, '5e6c37')),
         ((54, 260, .54, 'm01', 'bag', 1, None), ('bird', 420, 256, -1), ('bird', 462, 266, 1)),
         ((40, 262, .54, 'f23', 'brolly', 0, 'debd52'), (418, 248, .5, 'm09', 'pockets', 0, None), (470, 266, .54, 'f15', 'pockets', 1, None)),
         ((66, 258, .53, 'f12', 'pockets', 0, None), (456, 262, .54, 'm08', 'brolly', 1, '9e1e26'))]


def work_rain(im, f):
    rain(im, f, H, 70, '8797b0')


def crowd(f, n):
    """Прохожие по сторонам крыльца."""
    im = Img(W, H)
    for p in sorted(CROWD[n], key=lambda p: p[2] if p[0] == 'bird' else p[1]):
        if p[0] == 'bird':
            bird(im, p[1], p[2], .8, p[3], peck=f % 2 if p[1] % 4 else 0)
        else:
            x, y, k, name, pose, m, c = p; passer(im, x, y, k, name, pose, (f + x) % 4, m, c)
    return cut(im, lambda g: work_rain(g, f))


def work(t):
    """Крыльцо банка: вывеска, двери разъезжаются, внутри тёплый свет."""
    im = new(); f = t % 4; bank(im, f, 206, sign=False, lit=(0, 5))
    for x0, x1 in ((150, 362),):
        P(im, [(x0, 44), (x1, 44), (x1, 206), (x0, 206)], '415069'); im.rect(x0, 44, 6, 162, '5b6d89'); im.rect(x1 - 6, 44, 6, 162, '222838')
    P(im, [(108, 2), (404, 2), (404, 44), (108, 44)], INK); P(im, [(111, 5), (401, 5), (401, 41), (111, 41)], '161a26'); shake(im, 146, 23, .9); say(im, 'ЧЕСТНОБАНК', 286, 13, 4, '8fe3a0', True)
    x0, x1 = 178, 334; d = P(im, [(x0, 54), (x1, 54), (x1, 206), (x0, 206)], 'debd52'); P(im, [(x0, 54), (x1, 54), (x1, 92), (x0, 92)], 'fce497', d); im.rect(x0, 180, x1 - x0, 26, 'ae6942')
    P(im, [(214, 112), (298, 112), (298, 180), (214, 180)], '94432e', d); im.rect(208, 108, 96, 6, 'b86640'); P(im, [(228, 76), (284, 76), (284, 106), (228, 106)], '5e6c37', d); say(im, 'ОКНО 3', 256, 86, 2, 'ffffff', True)
    w = int(78 - min(1, t / 3) * 58)                         # створки уходят в стороны
    for s in (0, 1):
        a = x0 if s == 0 else x1 - w; P(im, [(a, 54), (a + w, 54), (a + w, 206), (a, 206)], '5b6d89'); g = P(im, [(a + 4, 58), (a + w - 4, 58), (a + w - 4, 202), (a + 4, 202)], '81b7e2'); stroke(im, [(a + w * .3, 180), (a + w * .7, 80)], 'b9d9f0', max(2, w * .1), 2, g)
    for i in range(3):                                      # ступени
        a, v = 128 - i * 14, 206 + i * 9; im.rect(a, v, W - a * 2, 9, ('8797b0', '5b6d89', '5b6d89')[i]); im.rect(a, v, W - a * 2, 2, 'b9c4d4'); im.rect(a, v + 7, W - a * 2, 2, '2f3749')
    if t > 1:
        part(im, [(200, 234, 1), (312, 234, 1), (350, 300, 1), (162, 300, 1)], '6a4d58')      # свет из дверей на плитке
    work_rain(im, f); return im


def work_hero(t, sk, lady):
    im = Img(W, H); u = t / 7; k = .86 - .38 * u; y = 297 - 91 * u; shade(im, 256, y, 62 * k) if t < 6 else None
    walker(im, 256, y, k, t, sk, lady); return cut(im, lambda g: work_rain(g, t % 4))


def _bg(draw, t0, *a):
    return lambda f=0: draw(t0 + f, *a)


def _hero(draw, t0):
    return lambda f=0, skin=1, lady=False: draw(t0 + f, SKINS[int(skin)], lady)


SHOTS = {}
for i, p in enumerate('ab'):
    SHOTS['1' + p] = _bg(home, i * 4); SHOTS['3' + p] = _bg(work, i * 4)
    for c in range(len(BUSES)):
        SHOTS['2%s-c%d' % (p, c)] = _bg(board, i * 4, c); SHOTS['car-1%s-c%d' % (p, c)] = _bg(home_bus, i * 4, c)
    for n, d in (('1', home_hero), ('2', board_hero), ('3', work_hero)):
        SHOTS['hero-' + n + p] = _hero(d, i * 4)
for n in range(len(RIDERS)):
    SHOTS['ride-r%d' % n] = _bg(riders, 0, n)
for n in range(len(CROWD)):
    SHOTS['crowd-p%d' % n] = _bg(crowd, 0, n)
