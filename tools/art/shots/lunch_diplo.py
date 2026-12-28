"""«Человек с дипломатом»: стоит слишком ровно; вывеска банка в очках; катушки диктофона; сухой прямоугольник."""
from shots.kit import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_diplo


def case(im, x, y, w, h):
    stroke(im, [(x + w * .36, y), (x + w * .38, y - 16), (x + w * .62, y - 16), (x + w * .64, y)], INK, 7, 7)
    o = P(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], '402b2f'); im.rect(x, y, w, 4, '6a4d58'); P(im, [(x + w * .86, y), (x + w, y), (x + w, y + h), (x + w * .8, y + h)], '2a191c', o); im.rect(x, int(y + h * .36), w, 3, NIGHT)
    for u in (.2, .74):
        im.rect(int(x + w * u), int(y + h * .3), 14, 14, GOLD); im.rect(int(x + w * u) + 4, int(y + h * .3) + 5, 6, 3, '80432e')


def s1(f=0):
    im = porch(f, 300); rain(im, f, 236, 60)
    m = Man(im, npc_diplo, 176, 14, 1.36, TAN, mirror=True).draw(talk=f in (1, 2), props=False)
    k = 1.36; w = (412, 230); sleeve_(im, (316, 188), (424, 262), w, k, TAN); sleeve_(im, (210, 188), (172, 270), (184, 352), k, TAN)
    case(im, 316, 236, 128, 70); rest(im, place(*w, 178, k, 1), m.sk, k)
    rain(im, f + 2, 236, 30, 'b9c4d4')
    for i in range(5):                                     # капли с полей
        x = 178 + i * 40; y = 60 + (f * 13 + i * 19) % 60; part(im, [(x, y - 5), (x + 3, y + 1), (x, y + 5), (x - 3, y + 1)], '81b7e2')
    return im


def s2(f=0):
    im = porch(f, 512, None)
    k = 2.3; m = Man(im, npc_diplo, 72, -58, k, TAN, tilt=-3).draw(props=False).hang('lr')
    for a, b in ((40, 57), (65, 84)):                      # вывеска банка в стёклах
        p = [m.pt(a, 48), m.pt(b, 48), m.pt(b - 2, 59), m.pt(a + 3, 59)]; P(im, p, NIGHT); x, y = p[0]
        n = 'БАНК'; im.rect(x + 2, y + 5, 36, 15, '3c4a31'); say(im, n, x + 21, y + 8, 2, '8fe3a0', True)
        for i in range(4):
            im.rect(x + 3 + i * 9, y + 22, 6, 4, GOLD if (i + f) % 3 else '5b6d89')
    case(im, 344, 196, 190, 110)
    stroke(im, [(372, 196), (362, 160), (386, 140), (380, 118), (398, 104)], '9e1e26', 4, 3); c = '9e1e26' if f % 2 else 'e3775c'; part(im, [(392, 104), (398, 96), (406, 102), (400, 110)], c)
    return im


def s3a(f=0):
    im = porch(f, 512, None)
    P(im, [(70, 0), (442, 0), (456, 60), (56, 60)], '402b2f'); P(im, [(86, 0), (426, 0), (438, 50), (74, 50)], '820f0f'); im.rect(56, 58, 400, 5, GOLD)
    P(im, [(56, 62), (456, 62), (482, 300), (30, 300)], '402b2f'); P(im, [(76, 74), (436, 74), (456, 300), (56, 300)], '9e1e26'); P(im, [(76, 74), (436, 74), (438, 92), (74, 92)], '5b1018')
    P(im, [(112, 98), (400, 98), (412, 240), (100, 240)], '5b6d89'); P(im, [(112, 98), (400, 98), (401, 104), (111, 104)], 'b9c4d4'); P(im, [(120, 110), (392, 110), (402, 232), (110, 232)], '415069')
    for x, d in ((186, 1), (326, 1)):
        def c(r, n=20):
            return [(x + r * math.cos(i * math.tau / n), 158 + r * .92 * math.sin(i * math.tau / n)) for i in range(n)]
        part(im, c(44), INK); part(im, c(40), '94432e'); part(im, c(36), '80432e'); part(im, c(22), 'b9c4d4')
        for i in range(3):
            a = math.radians(i * 120 + f * 30); part(im, [(x + 13 * math.cos(a) + 5 * math.cos(j), 158 + 12 * math.sin(a) + 5 * math.sin(j)) for j in range(6)], INK)
        part(im, c(5), INK)
    stroke(im, [(150, 180), (210, 214), (300, 214), (362, 180)], '2a191c', 3); P(im, [(238, 204), (274, 204), (274, 226), (238, 226)], '2a191c'); part(im, [(256 + 7 * math.cos(i), 126 + 7 * math.sin(i)) for i in range(6)], 'c03a5b' if f % 2 == 0 else '5b1018')
    im.rect(238, 144, 38, 22, '161a26'); im.rect(241, 147, 32, 16, '3c4a31'); stroke(im, [(256, 162), (246 + f * 6, 150)], '8fe3a0', 2)
    return im


def s3b(f=0):
    im = porch(f, 300); P(im, [(0, 176), (512, 176), (512, 300), (0, 300)], '2f3749')
    for i in range(16):
        x, y = (i * 83) % 500, 186 + (i * 37) % 100; stroke(im, [(x, y), (x + 14 + f * 2, y)], '5b6d89', 2)
    for px in (40, 170, 300, 430):
        P(im, [(px - 4, 120), (px + 4, 120), (px + 4, 180), (px - 4, 180)], '415069'); im.rect(px - 3, 120, 2, 60, '8797b0')
    im.rect(0, 112, W, 12, '415069'); im.rect(0, 110, W, 5, 'b9c4d4')
    P(im, [(198, 200), (328, 200), (346, 244), (186, 244)], '8797b0'); P(im, [(198, 200), (328, 200), (329, 204), (197, 204)], 'b9c4d4')
    for x in (232, 276):                                   # следы ботинок
        part(im, [(x - 8, 178), (x - 5, 168), (x + 6, 168), (x + 8, 180), (x + 4, 190), (x - 5, 190)], '8797b0')
    rain(im, f, 296, 110, '8797b0')
    for i in range(9):
        x, y = (i * 119 + f * 31) % 500, 192 + (i * 41 + f * 7) % 96
        if not (180 < x < 350 and 194 < y < 250):
            stroke(im, [(x - 6, y), (x, y - 2), (x + 6, y)], 'b9c4d4', 1)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
