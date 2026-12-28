"""«Долг за шаурму»: ларёк; тетрадь долгов; строчка вычеркнута; двойник с усами; лица в окнах банка."""
from shots.street import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_zaven, npc_kirill, npc_lesha, npc_masha, npc_rimma, npc_snezh, npc_tolik, valya, ilya


def nozh(im, w, deg, k):
    q = axis(w[0], w[1], deg, k)
    part(im, q((44, -6, 1), (118, -10), (134, 0), (118, 7, 1), (44, 6, 1)), STEEL[0]); part(im, q((44, 1), (118, 2), (118, 7), (44, 6)), STEEL[2]); part(im, q((18, -7, 1), (46, -8, 1), (46, 8, 1), (18, 7, 1)), INK)


def s1(f=0):
    im = new(); bank(im, f, 170, False); kiosk(im, 84, 428, f); steam(im, 150, 44, f, 26, 'ffffff')
    m = Man(im, npc_zaven, 196, 26, 1.26, WHITE, 2, tilt=(4, 5, 6, 5)[f]).draw(talk=f in (1, 2), mood='laugh' if f == 2 else None)
    im.rect(84, 210, 344, 10, 'b86640'); im.rect(84, 210, 344, 3, 'e3775c'); im.rect(84, 220, 344, 80, '9e1e26'); say(im, 'ШАУРМА', 356, 229, 4, 'fce497', True)
    a = (-78, -66, -58, -68)[f]; k = 1.2; h = (384, 116); w = hold_wrist(h, -128, k, 6); sleeve_(im, (326, 188), (424, 204), w, k, WHITE); r = math.radians(a)

    def blade():
        stroke(im, [(h[0] - 36 * math.cos(r), h[1] - 36 * math.sin(r)), (h[0] + 10 * math.cos(r), h[1] + 10 * math.sin(r))], INK, 15, 15); nozh(im, (h[0] - 30 * math.cos(r), h[1] - 30 * math.sin(r)), a, 1.2)
    hold(im, h, a, -128, k, m.sk, blade, 6); w = (226, 212); sleeve_(im, (228, 188), (182, 230), w, k, WHITE); rest(im, place(*w, 2, k, -1), m.sk, k)
    rain(im, f, 200, 30, x0=440); rain(im, f, 200, 24, x1=70)
    return im


def book(im, struck):
    top(im, 0); q = rot(230, 132, -4); P(im, q((-168, -140), (172, -140), (172, 170), (-168, 170)), '3a1a16'); P(im, q((-176, -146), (166, -146), (166, 164), (-176, 164)), '5e6c37'); o = P(im, q((-166, -140), (158, -140), (158, 158), (-166, 158)), CREAM)
    for i in range(10):
        stroke(im, q((-166, -96 + i * 26), (158, -96 + i * 26)), 'd6c0c7', 1, 1, o)
    stroke(im, q((-112, -140), (-112, 158)), 'c03a5b', 2, 2, o); p = q((10, -112))[0]; say(im, 'ДОЛГИ', p[0], p[1], 5, '9e1e26', True, -4)
    for i, (n, s) in enumerate((('ТОЛИК', '200'), ('ЛЕША', '80'), ('БАНК, В ПАЛЬТО', '...'), ('ФИЛ', '1 Т'))):
        v = -78 + i * 38; c = '9e1e26' if i == 2 else INK; p = q((-100, v))[0]; say(im, n, p[0], p[1], 3, c, False, -4); p = q((150 - wide(s, 3), v))[0]; say(im, s, p[0], p[1], 3, c, False, -4)
        if i < 2 or struck and i == 2:
            stroke(im, q((-106, v + 8), (150, v + 6)), '263b84', 4)
    part(im, oval(70, 206, 22, 18, 16, 1), 'cd8d59', o); part(im, oval(70, 206, 17, 13), CREAM, o)
    return q


def s2(f=0):
    im = new(); book(im, False); d = (0, 7, 0, -5)[f]
    k = 1.5; w = aim((384 + d, 150), 212, k, -1); sleeve_(im, (660, 360), (548, 268), w, k, WHITE); point2(im, place(*w, 212, k, -1), SKINS[2], k); return im


def s3a(f=0):
    im = new('debd52')
    for i in range(12):
        a = math.radians(i * 30 + f * 5); b = a + .26; P(im, [(104, 110), (104 + 620 * math.cos(a), 110 + 620 * math.sin(a)), (104 + 620 * math.cos(b), 110 + 620 * math.sin(b))], 'fce497')
    spit(im, 92, 44, 1.2, f)
    for i, (x, y) in enumerate(((36, 60), (150, 40), (30, 170), (160, 190))):
        glint(im, x, y, (4, 9, 5, 0)[(f + i) % 4])
    m = Man(im, npc_zaven, 186, 2, 1.46, WHITE, 2, tilt=-6).draw(mood='laugh', talk=f % 2 == 1); table(im, 232)
    q = rot(424, 176, 7); P(im, q((-62, -46), (66, -46), (66, 50), (-62, 50)), INK); P(im, q((-66, -50), (62, -50), (62, 46), (-66, 46)), CREAM); say(im, 'ПАЛЬТО', 424, 140, 3, '9e1e26', True, 7); say(im, 'ДОЛГ', 420, 164, 3, 'c0a6ae', True, 7); stroke(im, q((-56, -26), (54 - (0, 20, 8, 0)[f], -28)), '263b84', 6)
    k = 1.36; w = aim((474 - (0, 20, 8, 0)[f], 156), -52, k, 1, (62, 2)); sleeve_(im, (334, 190), (368, 274), w, k, WHITE); write(im, place(*w, -52, k, 1), m.sk, k, ('456fa6', '263b84', '222838')); w = (212, 230); sleeve_(im, (224, 190), (170, 254), w, k, WHITE); rest(im, place(*w, 2, k, -1), m.sk, k)
    return im


def s3b(f=0, skin=1, lady=False):
    im = new(); bank(im, f, 170, False); sk = SKINS[int(skin)]; P(im, [(0, 20), (214, 20), (214, 300), (0, 300)], '9e1e26'); P(im, [(0, 34), (200, 34), (200, 206), (0, 206)], 'fce497'); awning(im, 0, 232)
    m = Man(im, npc_zaven, 26, 36, 1.16, WHITE, 2, tilt=8).draw(talk=f in (1, 2), blink=True).hang('l'); im.rect(0, 212, 222, 9, 'b86640'); im.rect(0, 212, 222, 3, 'e3775c'); im.rect(0, 221, 214, 79, '9e1e26')
    k = 1.12; w = (152, 116 + (0, 6, 0, 0)[f]); sleeve_(im, (144, 182), (196, 208), w, k, WHITE); rest(im, place(*w, 206, k, -1), m.sk, k)
    x = 300 + f * 3; b = f % 2 * 2                          # двойник идёт мимо
    o = part(im, [(x - 36, 262, 1), (x - 42, 150), (x - 30, 126), (x, 116), (x + 30, 126), (x + 42, 150), (x + 38, 262, 1)], HERO[1]); part(im, [(x + 12, 120), (x + 30, 126), (x + 42, 150), (x + 38, 262), (x + 16, 262)], HERO[2], o); stroke(im, [(x + 6, 126), (x + 8, 258)], HERO[3], 2, 2, o)
    P(im, [(x - 10, 106), (x + 12, 106), (x + 14, 124), (x - 12, 124)], sk[2]); part(im, [(x - 18, 122), (x, 114), (x + 22, 122), (x + 4, 134)], 'eee2e6'); h = part(im, [(x - 24, 84), (x - 20, 60), (x, 52), (x + 22, 60), (x + 26, 78), (x + 34, 90), (x + 27, 94), (x + 24, 108), (x + 8, 116), (x - 14, 110)], sk[1]); part(im, [(x - 28, 92), (x - 28, 62), (x - 14, 46), (x + 12, 44), (x + 28, 58), (x + 26, 68), (x + 8, 64), (x + 2, 80), (x - 8, 98)], BLACK[1]); part(im, [(x + 34, 92), (x + 24, 90), (x + 10, 98), (x + 4, 108), (x + 18, 102), (x + 28, 104), (x + 42, 98)], '94432e'); part(im, oval(x + 17, 80, 3, 4, 8), INK); part(im, oval(x - 6, 86, 5, 7, 8), sk[2])
    w = (x + 16 + b * 3, 226); sleeve_(im, (x + 2, 146), (x - 8 + b * 3, 192), w, .85, HERO, CUFF); rest(im, place(*w, 62, .8, -1), sk, .8)
    hero_back(im, 446, 92 + b, .98, sk, lady, f)
    for i in range(3):
        stroke(im, [(240, 140 + i * 26), (258, 140 + i * 26)], '8797b0', 3, 1)
    return im


def s3c(f=0):
    im = new('2f3749')
    for v in range(8, 160, 16):
        im.rect(0, v, W, 1, '222838')
    L = ((npc_lesha, {'props': False}), (npc_rimma, {'props': False}), (npc_kirill, {'props': False}), (npc_snezh, {'props': False}), (valya, {}), (ilya, {}))
    for i, (c, kw) in enumerate(L):
        x = 8 + i * 85; P(im, [(x - 4, 6), (x + 74, 6), (x + 74, 116), (x - 4, 116)], '5b6d89'); g = P(im, [(x, 10), (x + 70, 10), (x + 70, 112), (x, 112)], 'fce497'); lay(im, layer(c, x - 11, 18 + (2 if (f + i) % 4 == 0 else 0), .72, tilt=(-7, 5, 8, -5, 6, -6)[i], mirror=i in (4,), **kw), g); im.rect(x - 7, 112, 84, 7, '8797b0')
    im.rect(0, 160, W, 140, '415069'); im.rect(0, 160, W, 3, '5b6d89'); part(im, oval(90, 220, 70, 9), '5b6d89'); part(im, oval(430, 210, 60, 8), '5b6d89')
    d = (0, -5, 0, 5)[f]; m = Man(im, npc_zaven, 206, 142, .8, WHITE, 2, tilt=d).draw(mood='angry', talk=f != 2)
    for s in (-1, 1):
        w = (257 + 72 * s, 184 + d * s); sleeve_(im, (257 + 34 * s, 242), (257 + 84 * s, 238), w, .82, WHITE); open_(im, place(*w, -90 + 10 * s, .8, -s), m.sk, .8)
    for i in range(3):
        for s in (-1, 1):
            stroke(im, [(257 + (104 + i * 12) * s, 168 + i * 14), (257 + (124 + i * 12) * s, 160 + i * 14)], 'e3775c', 4, 2)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
