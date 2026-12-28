"""«Всего на минутку»: кабинка сверху; две иконки; танцующие коты и часы; мэтч."""
from shots.wc import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403


def s1(f=0, skin=1):
    im = new(); floor(im, 0, 256); sk = SKINS[int(skin)]
    im.rect(0, 0, 58, H, STEEL[2]); im.rect(54, 0, 6, H, STEEL[0]); im.rect(454, 0, 58, H, STEEL[2]); im.rect(452, 0, 6, H, STEEL[1])
    g = ('6f55b8', '456fa6', '9a3f6b', '5e6c37')[f]
    for r, c in ((170, '2a3042'), (128, g)):
        part(im, [(256 + r * math.cos(i * math.tau / 20), 120 + r * .78 * math.sin(i * math.tau / 20)) for i in range(20)], c)
    for s in (-1, 1):                                      # ботинки носами вверх, колени к зрителю
        x = 256 + 78 * s
        o = part(im, [(x - 24, 76), (x - 24, 34), (x - 12, 14), (x + 12, 14), (x + 24, 34), (x + 24, 76)], '80432e'); part(im, [(x - 20, 50), (x - 12, 22), (x + 4, 18), (x - 2, 50)], 'b86640', o)
        for i in range(3):
            stroke(im, [(x - 10, 40 + i * 9), (x + 10, 40 + i * 9)], CREAM, 3)
        o = part(im, [(x - 28, 70, 1), (x + 28, 70, 1), (x + 40 + 6 * s, 150), (x + 44 + 14 * s, 300, 1), (x - 44 + 14 * s, 300, 1), (x - 40 + 6 * s, 150)], '415069'); part(im, [(x - 26, 76), (x - 6, 72), (x - 16, 160), (x - 20, 300), (x - 40, 300), (x - 36, 150)], '5b6d89', o)
        part(im, [(x - 30 + 6 * s, 176), (x + 6 * s, 158), (x + 30 + 6 * s, 176), (x + 26 + 6 * s, 210), (x - 26 + 6 * s, 210)], '6f82a0', o); stroke(im, [(x - 24 + 6 * s, 206), (x + 6 * s, 216), (x + 24 + 6 * s, 206)], '2f3749', 3, 2, o)
    k = 1.3; Q = []
    for s in (-1, 1):
        w = (256 + 66 * s, 196); sleeve_(im, (256 + 300 * s, 400), (256 + 176 * s, 284), w, k, HERO, CUFF, HERO[3]); q = place(*w, 222 if s > 0 else -42, k, s); edge_back(im, q, sk, k); Q.append(q)
    at = phone(im, 256, 128, 78, 128, 0, 'c9b4ff')
    for u0, v0, u1, v1, c in ((.1, .06, .9, .5, g), (.1, .56, .8, .62, 'ffffff'), (.1, .7, .6, .76, 'ffffff')):
        P(im, [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], c)
    for q in Q:
        edge_thumb(im, q, sk, k)
    return im


def s2(f=0):
    im = new(); tiles(im, c=('2f3749', '222838', '415069'))
    P(im, [(96, 0), (416, 0), (416, 300), (96, 300)], INK); im.rect(99, 0, 4, 300, '6a4d58'); o = P(im, [(110, 0), (402, 0), (402, 300), (110, 300)], '263b84'); part(im, [(110, 0, 1), (300, 0, 1), (180, 300, 1), (110, 300, 1)], '2f4a9a', o)
    im.rect(110, 0, 292, 22, '161a26'); say(im, '12:28', 122, 6, 2, CREAM); im.rect(366, 7, 22, 10, CREAM); im.rect(368, 9, 7, 6, 'c03a5b')
    for x, c, n, s in ((132, INK, '182', 'ТИКТАК'), (270, 'c03a5b', '32', 'СВАЙПЕР')):
        d = (0, -3, 0, 2)[(f + (x > 200) * 2) % 4]
        P(im, [(x + 4, 58 + d), (x + 110, 58 + d), (x + 110, 164 + d), (x + 4, 164 + d)], '161a26'); part(im, [(x + 6, 50 + d), (x + 100, 50 + d), (x + 106, 56 + d), (x + 106, 152 + d), (x + 100, 158 + d), (x + 6, 158 + d), (x, 152 + d), (x, 56 + d)], c)
        if x < 200:
            for dx, cc in ((-3, '81b7e2'), (3, 'c03a5b'), (0, 'ffffff')):
                stroke(im, [(x + 60 + dx, 76 + d), (x + 60 + dx, 124 + d)], cc, 8); part(im, [(x + 32 + dx, 126 + d), (x + 46 + dx, 114 + d), (x + 63 + dx, 124 + d), (x + 48 + dx, 138 + d)], cc); stroke(im, [(x + 60 + dx, 78 + d), (x + 70 + dx, 90 + d), (x + 82 + dx, 92 + d)], cc, 8, 7)
        else:
            heart(im, x + 53, 104 + d, 34, 'ffffff')
        cx = x + 104; part(im, [(cx + 24 * math.cos(i * .7), 54 + d + 17 * math.sin(i * .7)) for i in range(9)], '9e1e26'); say(im, n, cx + 1, 47 + d, 3, 'ffffff', True)
        say(im, s, x + 53, 172, 3, CREAM, True)
    # палец завис
    w = (292, 330); stroke(im, [(0, 0), (0, 0)], INK, 1)
    im.rect(130, 212, 252, 2, '456fa6')
    return im


def heart(im, x, y, r, c, clip=None):
    return part(im, [(x, y + r, 1), (x - r * .9, y + r * .1), (x - r, y - r * .4), (x - r * .5, y - r * .8), (x, y - r * .4, 1), (x + r * .5, y - r * .8), (x + r, y - r * .4), (x + r * .9, y + r * .1)], c, clip)


def clock(im, x, y, r, h, m, lines=False):
    def c(q):
        return [(x + q * math.cos(i * math.tau / 24), y + q * math.sin(i * math.tau / 24)) for i in range(24)]
    part(im, c(r + 5), INK); part(im, c(r + 3), 'c0a6ae'); part(im, c(r), CREAM)
    for i in range(12):
        a = i * math.tau / 12; stroke(im, [(x + r * .82 * math.cos(a), y + r * .82 * math.sin(a)), (x + r * .93 * math.cos(a), y + r * .93 * math.sin(a))], INK, 3)
    for a, l, w in ((h * 30 + m / 2, .5, 6), (m * 6, .76, 4)):
        a = math.radians(a - 90); stroke(im, [(x, y), (x + r * l * math.cos(a), y + r * l * math.sin(a))], INK, w, 2)
    part(im, c(4), '9e1e26')


def s3a(f=0):
    im = new(); tiles(im, c=('2f3749', '222838', '415069'))
    clock(im, 92, 102, 60, 12 + f * .4, f * 22)
    for i in range(3):
        stroke(im, [(160 + i * 9, 74 + i * 4), (166 + i * 9, 102), (160 + i * 9, 130 - i * 4)], 'fce497', 3, 1)
    P(im, [(196, 0), (462, 0), (462, 300), (196, 300)], INK); o = P(im, [(208, 0), (450, 0), (450, 300), (208, 300)], ('9b7bff', 'c0588a', '456fa6', 'c0588a')[f])
    for i in range(6):
        a = i * 60 + f * 15; q = [(329, 110), (329 + 300 * math.cos(math.radians(a)), 110 + 300 * math.sin(math.radians(a))), (329 + 300 * math.cos(math.radians(a + 26)), 110 + 300 * math.sin(math.radians(a + 26)))]; P(im, q, ('c9b4ff', 'f8a6b8', '81b7e2', 'f8a6b8')[f], o)
    for x, c, m, t in ((270, ('fce497', 'debd52', 'cd8d59'), 1, 0), (386, ('b9c4d4', '8797b0', '5b6d89'), -1, 1)):
        y = 216 - (0, 12, 0, 12)[(f + t) % 4]; u = (6, -6)[(f + t) % 2]
        for s in (-1, 1):
            stroke(im, [(x + 14 * s, y - 40), (x + 40 * s, y - 60 - u * s), (x + 44 * s, y - 96 - u * s * 2)], c[1], 15, 11); part(im, [(x + 44 * s + 9 * math.cos(i), y - 98 - u * s * 2 + 9 * math.sin(i)) for i in range(7)], CREAM)
            stroke(im, [(x + 10 * s, y - 8), (x + (18 + u) * s, y + 14)], c[2], 13, 11)
        cat(im, x + u, y, 1.35, c, f, mirror=m)
    return im


def s3b(f=0):
    im = new(); tiles(im, c=('f8a6b8', 'e58aa0', 'ffe5ce'))
    r = (106, 112, 120, 112)[f]
    heart(im, 258, 122, r + 7, '5b1018'); o = heart(im, 256, 118, r, 'c03a5b'); heart(im, 238, 104, r * .72, 'e0587a', o); stroke(im, [(180, 96), (188, 66), (212, 52)], 'ffffff', 9, 4, o)
    say(im, 'МЭТЧ!', 258, 94, 8, '5b1018', True); say(im, 'МЭТЧ!', 256, 90, 8, 'ffffff', True)
    for i, (x, y, k) in enumerate(((60, 60, 18), (106, 160, 13), (44, 210, 11), (420, 50, 15), (466, 120, 20), (412, 200, 13), (90, 24, 9), (480, 214, 10))):
        heart(im, x, y - (f * 4 + i) % 12, k, '9e1e26')
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
