"""«Офшорный разговор»: пиджак на крючке, ухо к перегородке, тень-пальма, Палыч убегает без брюк."""
from shots.wc import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import palych_v


def jacket(im, x, y, k=1.0):
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    stroke(im, q((0, -14), (0, -4)), GOLD, 4 * k); o = part(im, q((-14, 0, 1), (14, 0, 1), (44, 12), (54, 96), (40, 100, 1), (36, 60), (34, 118, 1), (-34, 118, 1), (-36, 60), (-40, 100, 1), (-54, 96), (-44, 12)), BLACK[1])
    part(im, q((14, 0), (44, 12), (54, 96), (40, 100), (36, 60), (34, 118), (12, 118)), BLACK[2], o); part(im, q((-12, 0), (12, 0), (2, 60)), CREAM, o); part(im, q((-4, 6), (4, 6), (5, 50), (0, 58), (-5, 50)), '9e1e26', o); stroke(im, q((-14, 0), (-20, 26), (0, 64)), BLACK[0], 4 * k, 2 * k, o); stroke(im, q((14, 0), (20, 26), (0, 64)), BLACK[0], 4 * k, 2 * k, o)
    im.rect(int(x - 28 * k), int(y + 30 * k), int(9 * k), int(7 * k), GOLD); im.rect(int(x - 26 * k), int(y + 32 * k), int(5 * k), int(2 * k), CREAM)
    for b in (74, 92):
        im.rect(int(x - 1), int(y + b * k), int(5 * k), int(5 * k), GOLD)


def s1(f=0):
    im = new(); tiles(im, 0, 190); floor(im, 184); crack(im, 6, 40)
    for x in (22, 186, 350):
        door(im, x, 10, 140, 158, busy=x == 186)
    im.rect(186, 168, 140, 30, '222838')
    for x in (212, 262):
        boot(im, x, 210, .9, 1, BLACK, leg=NAVY, top=44)
    im.rect(181, 160, 150, 8, STEEL[2]); jacket(im, 256, 30, 1.0 + (0, .01, 0, -.01)[f])
    for i in range(3):
        if (f + i) % 4 != 3:
            stroke(im, [(334 + i * 9, 60 - i * 6), (340 + i * 9, 74), (334 + i * 9, 88 + i * 6)], 'fce497', 3, 2)
    return im


def shade(im, x, y, k, c, f=0, clip=None):
    """Тень Палыча с телефоном."""
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    part(im, q((-70, 150, 1), (-66, 92), (-30, 74), (-16, 66), (-34, 30), (-32, -2), (-14, -24), (14, -24), (32, -4), (34, 28), (20, 64), (34, 74), (66, 90), (72, 150, 1)), c, clip)
    stroke(im, q((58, 100), (84, 70), (50, 22 + f)), c, 30 * k, 20 * k, clip); P(im, q((32, -4 + f), (48, -8 + f), (54, 36 + f), (38, 40 + f)), c, clip); im.rect(int(x - 9 * k), int(y + 62 * k), int(18 * k), int(10 * k), c)


def listener(im, sk, x=108, lady=False, f=0):
    """Герой прижался к перегородке ухом — вид сзади сбоку."""
    hero_back(im, x, 74, 1.24, sk, lady, f); k = 1.18; w = (x + 78, 196); sleeve_(im, (x + 54, 212), (x + 96, 268), w, k, HERO, CUFF, HERO[3]); rest(im, place(*w, -84, k, -1), sk, k)


def s2(f=0, skin=1, lady=False):
    im = new(); tiles(im); sk = SKINS[int(skin)]
    o = part(im, [(376 + 150 * math.cos(i * math.tau / 24), 116 + 128 * math.sin(i * math.tau / 24)) for i in range(24)], 'debd52'); part(im, [(376 + 132 * math.cos(i * math.tau / 24), 116 + 112 * math.sin(i * math.tau / 24)) for i in range(24)], 'fce497')
    for x in range(8, W, 26):
        for y in range(0, H):
            if (x, y) in o:
                im.set(x, y, 'debd52'); im.set(x + 1, y, 'debd52')
    shade(im, 376, 88, 1.0, '415069', (0, 3, 0, -3)[f], o)
    im.rect(196, 0, 16, H, STEEL[1]); im.rect(196, 0, 4, H, STEEL[0]); im.rect(208, 0, 5, H, STEEL[2])
    listener(im, sk, 104, lady, f)
    for i in range(3):
        if (f + i) % 4:
            stroke(im, [(222 + i * 9, 88 - i * 6), (229 + i * 9, 104), (222 + i * 9, 120 + i * 6)], '80432e', 3, 2)
    return im


def palm(im, x, y, k, c, f=0, clip=None):
    d = (0, 3, 6, 3)[f]
    stroke(im, [(x, y), (x - 8 * k, y - 50 * k), (x + 4 * k, y - 104 * k)], c, 15 * k, 9 * k, clip)
    for a, b, e, g in ((-34, -128, -74, -96), (-20, -146, -56, -146), (14, -150, 34, -150), (36, -134, 78, -112), (30, -112, 58, -76), (-26, -110, -46, -74)):
        part(im, [(x + 4 * k, y - 108 * k), (x + a * k, y + b * k), (x + e * k + d, y + g * k, 1), (x + a * .8 * k, y + (b + 13) * k)], c, clip)


def s3a(f=0, skin=1, lady=False):
    im = new(); tiles(im); sk = SKINS[int(skin)]
    def e(r):
        return [(350 + 160 * r * math.cos(i * math.tau / 24), 118 + 124 * r * math.sin(i * math.tau / 24)) for i in range(24)]
    part(im, e(1.08), GOLD); o = part(im, e(1), 'f0c43a'); P(im, [(180, 118), (512, 118), (512, 184), (180, 184)], '81b7e2', o); P(im, [(180, 184), (512, 184), (512, 300), (180, 300)], 'fce497', o); part(im, [(434 + 22 * math.cos(i * .4), 66 + 22 * math.sin(i * .4)) for i in range(16)], 'ffffff', o)
    for i in range(6):
        stroke(im, [(210 + i * 47 + f * 4, 134 + i % 3 * 16), (240 + i * 47 + f * 4, 134 + i % 3 * 16)], 'ffffff', 3, 1, o)
    palm(im, 320, 214, 1.15, '2f3749', f, o); P(im, [(384, 176), (448, 176), (448, 218), (384, 218)], '2f3749', o); stroke(im, [(402, 176), (404, 162), (428, 162), (430, 176)], '2f3749', 6, 6, o); im.rect(384, 192, 64, 3, '415069')
    im.rect(178, 0, 14, H, STEEL[1]); im.rect(178, 0, 4, H, STEEL[0]); im.rect(188, 0, 5, H, STEEL[2]); listener(im, sk, 86, lady, f)
    return im


def s3b(f=0):
    im = new(); tiles(im)
    P(im, [(150, 0), (470, 0), (470, 236), (150, 236)], '80432e'); P(im, [(162, 0), (458, 0), (458, 236), (162, 236)], 'ffecdb'); P(im, [(162, 0), (230, 0), (230, 150), (162, 236)], 'd6c0c7'); P(im, [(458, 0), (396, 0), (396, 150), (458, 236)], 'c0a6ae'); P(im, [(230, 150), (396, 150), (458, 236), (162, 236)], 'c0a6ae'); P(im, [(270, 150), (356, 150), (400, 236), (222, 236)], '9e1e26')
    for x in (244, 344):
        P(im, [(x, 40), (x + 38, 40), (x + 38, 150), (x, 150)], '94432e'); im.rect(x + 30, 94, 4, 6, GOLD)
    floor(im, 236)
    # брюки на крючке остались
    im.rect(66, 18, 8, 18, GOLD); d = (0, 4, 0, -4)[f]
    o = P(im, [(36, 40), (104, 40), (110 + d, 214), (80 + d, 216), (70, 92), (58 + d, 216), (28 + d, 214)], BLACK[1]); P(im, [(84, 40), (104, 40), (110 + d, 214), (94 + d, 215)], BLACK[2], o); im.rect(36, 38, 69, 9, '80432e'); im.rect(64, 37, 12, 11, GOLD); stroke(im, [(48, 52), (44 + d, 208)], BLACK[0], 3, 2, o)
    # Палыч бежит спиной к нам
    b = (0, -6, 0, -6)[f]; s = 1 if f < 2 else -1; x, y = 312, 60 + b
    for t in (-1, 1):
        up = 16 if t == s else 0; stroke(im, [(x + 13 * t, y + 100), (x + 20 * t, y + 128 - up), (x + 15 * t, y + 156 - up * 1.6)], 'f8a691', 17, 11); stroke(im, [(x + 15 * t, y + 142 - up * 1.5), (x + 15 * t, y + 154 - up * 1.6)], '456fa6', 12, 11); part(im, [(x + 15 * t - 10, y + 152 - up * 1.6), (x + 15 * t + 10, y + 152 - up * 1.6), (x + 15 * t + 12, y + 164 - up * 1.6), (x + 15 * t - 12, y + 164 - up * 1.6)], INK)
    o = P(im, [(x - 32, y + 82), (x + 32, y + 82), (x + 36, y + 114), (x + 3, y + 114), (x, y + 104), (x - 3, y + 114), (x - 36, y + 114)], 'ffffff')
    for i in range(12):
        part(im, [(x - 28 + i * 11 % 60 + 3 * math.cos(j), y + 90 + i * 7 % 20 + 3 * math.sin(j)) for j in range(6)], 'c03a5b', o)
    k = .72; w = (x + 54, y + 88 + 4 * s); sleeve_(im, (x + 32, y + 42), (x + 62, y + 66), w, k, BLACK); rest(im, place(*w, 92, k, 1), SKINS[1], k); w = (x - 64, y + 28 - 4 * s); sleeve_(im, (x - 32, y + 42), (x - 72, y + 64), w, k, BLACK); rest(im, place(*w, -98, k, 1), SKINS[1], k, None, 3)
    P(im, [(x + 28, y + 114 + 4 * s), (x + 82, y + 114 + 4 * s), (x + 82, y + 150 + 4 * s), (x + 28, y + 150 + 4 * s)], '80432e'); im.rect(x + 28, y + 128 + 4 * s, 54, 3, '3a1a16'); im.rect(x + 51, y + 125 + 4 * s, 8, 8, GOLD)
    o = part(im, [(x - 36, y + 86, 1), (x - 42, y + 40), (x - 22, y + 28), (x + 22, y + 28), (x + 42, y + 40), (x + 36, y + 86, 1)], BLACK[1]); part(im, [(x + 20, y + 28), (x + 42, y + 40), (x + 36, y + 86), (x + 18, y + 86)], BLACK[2], o); stroke(im, [(x, y + 32), (x, y + 84)], BLACK[3], 2, 2, o)
    im.rect(x - 11, y + 18, 22, 13, 'd78579')
    for t in (-1, 1):
        part(im, [(x + 22 * t, y - 4), (x + 30 * t, y - 6), (x + 29 * t, y + 8), (x + 22 * t, y + 9)], 'f8a691')
    h = part(im, [(x - 24, y + 4), (x - 22, y - 20), (x, y - 30), (x + 22, y - 20), (x + 24, y + 4), (x + 15, y + 23), (x - 15, y + 23)], 'f8a691'); part(im, [(x - 26, y - 6), (x - 14, y - 2), (x + 14, y - 2), (x + 26, y - 6), (x + 16, y + 24), (x - 16, y + 24)], 'd6c0c7', h); stroke(im, [(x - 16, y - 16), (x - 4, y - 24)], 'ffecdb', 5, 3, h)
    for i in range(3):
        stroke(im, [(x - 96 + i * 5, y + 60 + i * 22), (x - 72 + i * 5, y + 60 + i * 22)], '80432e', 3, 1)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
