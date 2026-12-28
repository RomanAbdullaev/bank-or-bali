"""«Огонёк для бухгалтерии»: Римма считает голубей; сигарета в камеру; огонь снизу; страница дробей."""
from shots.kit import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_rimma


def s1(f=0):
    im = porch(f, 300)
    m = Man(im, npc_rimma, 40, 22, 1.42, RED, tilt=8, nail='c03a5b').draw(talk=f in (1, 2))
    im.rect(0, 238, W, 62, '2f3749'); im.rect(0, 234, W, 6, 'b9c4d4')
    # счёты под мышкой
    P(im, [(60, 176), (120, 168), (128, 232), (66, 240)], '6c2418'); P(im, [(66, 183), (114, 176), (121, 226), (72, 233)], CREAM)
    for i in range(4):
        y = 190 + i * 11; stroke(im, [(68, y), (118, y - 6)], '5b6d89', 2)
        for j in range(4):
            u = 74 + j * 8 + (12 if (i + j + (f if i == 1 else 0)) % 3 == 0 else 0); part(im, [(u - 3, y - 1), (u, y - 6), (u + 3, y - 2), (u, y + 3)], ('9e1e26', '2a191c')[(i + j) % 2])
    k = 1.3; w = (72, 240); sleeve_(im, (76, 202), (30, 262), w, k, RED); rest(im, place(*w, -4, k, -1), m.sk, k, 'c03a5b')
    w = aim((296 + (0, 4, 9, 4)[f], 184), -14, k, 1); sleeve_(im, (184, 204), (212, 280), w, k, RED); point2(im, place(*w, -14, k, 1), m.sk, k, 'c03a5b')
    for i, x in enumerate((330, 396, 462)):
        bird(im, x, 234, 1.25, -1 if i != 1 else 1, peck=(f + i) % 4 == 1); n = ('11', '12', '18')[i]
        P(im, [(x - 14, 152), (x + 14, 152), (x + 14, 172), (x - 14, 172)], CREAM); say(im, n, x + 1, 155, 3, '9e1e26', True)
    return im


def s2(f=0):
    im = porch(f, 340)
    m = Man(im, npc_rimma, 98, 4, 1.72, RED, tilt=-8, nail='c03a5b').draw(mood='duel', blink=f == 3, props=False).hang('l')
    k = 1.5; w = aim((342, 188), -104, k, 1, (48, 4)); sleeve_(im, (270, 224), (356, 330), w, k, RED); q = place(*w, -104, k, 1)
    fan(im, q, m.sk, k, (((20, -8), (30, -10), (28, -3)), ((23, -4), (36, -6), (35, 1)), ((24, 0), (40, -3), (42, 3))), None); digit(im, [p[:2] for p in q((10, 7), (26, 13), (43, 9))], m.sk, 4.4 * k, 3.4 * k, 'c03a5b')
    # мундштук в камеру: чем ближе, тем толще
    a, b = (296, 178), (404 + (0, 2, 4, 2)[f], 206); part(im, [(a[0], a[1] - 5, 1), (380, 178), (380, 220), (a[0], a[1] + 5, 1)], INK); stroke(im, [(300, 176), (376, 184)], '6a4d58', 3, 5)
    part(im, [(376, 172), (432, 164), (432, 240), (376, 226)], 'eee2e6'); part(im, [(376, 206), (432, 208), (432, 240), (376, 226)], 'c0a6ae')
    c = [(432 + 24 * math.cos(i * math.tau / 16), 202 + 38 * math.sin(i * math.tau / 16)) for i in range(16)]; part(im, c, CREAM); o = part(im, [(432 + (x - 432) * .82, 202 + (y - 202) * .82) for x, y in c], '94432e')
    for i in range(22):
        u, v = 432 + ((i * 11) % 31 - 15), 202 + ((i * 17) % 53 - 26); stroke(im, [(u, v), (u + 5, v + 4)], ('b86640', '6c2418', 'cd8d59')[i % 3], 3, 2, o)
    mass(im, q((-4, 6.5), (7, 9), (18, 9), (26, 5), (27, -4), (21, -10), (9, -9.5), (-4, -6.5)), m.sk, q((2, -5), (12, -8), (24, -4), (24, 2), (10, 1)), ()); digit(im, [p[:2] for p in q((22, 3), (39, 0), (50, 4))], m.sk, 4 * k, 3 * k, 'c03a5b')
    return im


def s3a(f=0, skin=1):
    im = new(NIGHT); sk = SKINS[int(skin)]
    for r, c in ((210, '1c1a24'), (160, '2a191c'), (112, '3a1a16')):
        part(im, [(268 + r * 1.15 * math.cos(i * math.tau / 24), 166 + r * .86 * math.sin(i * math.tau / 24)) for i in range(24)], c)
    im.rect(0, 0, W, 1, NIGHT)
    m = Man(im, npc_rimma, 104, 10, 1.62, RED, tilt=6)
    lay(im, tint(layer(npc_rimma, 104, 10, 1.62, tilt=6, props=False, mood='count' if f == 2 else None), ('2a191c', '3a1a16', '5b1018', '80432e', 'ae6942', 'cd8d59', 'e0a377', 'fce497', 'ffecdb')))
    x, y = m.pt(98, 92); x, y = 300, 168; j = (0, 3, -2, 2)[f]
    cig(im, (252, 140), (292, 152), 6)
    part(im, [(300, 172), (290, 156), (298, 140), (302 + j, 118 - j), (310, 142), (314, 158), (308, 172)], 'e3775c'); part(im, [(302, 171), (296, 158), (302 + j, 134), (308, 156), (306, 170)], 'fce497'); part(im, [(301, 170), (302, 156), (306, 168)], 'ffffff')
    k = 1.5; h = (302, 222); w = hold_wrist(h, 204, k, 9); sleeve_(im, (590, 380), (470, 300), w, k, HERO, CUFF)

    def fire():
        P(im, [(288, 172), (316, 172), (316, 250), (288, 250)], '9e1e26'); im.rect(288, 172, 28, 8, 'b9c4d4'); im.rect(291, 184, 4, 60, 'c03a5b')
    hold(im, h, -90, 204, k, sk, fire, 9)
    return im


def s3b(f=0):
    im = new('9e1e26')
    for x in range(0, W, 34):
        im.rect(x, 0, 12, H, '820f0f')
    q = rot(228, 142, -4); P(im, q((-150, -124), (156, -124), (156, 176), (-150, 176)), INK); o = P(im, q((-156, -130), (150, -130), (150, 170), (-156, 170)), CREAM)
    for i in range(15):
        a, b = q((-144 + i * 20, -130))[0]; stroke(im, [(a, b + 8), (a - 3, b - 6), (a + 4, b - 8), (a + 5, b + 4)], '5b6d89', 3)
    for i in range(9):
        stroke(im, q((-150, -96 + i * 26), (146, -96 + i * 26)), 'f8c6b5', 1, 1, o)
    F = (('1', '18'), ('2', '7'), ('8', '3'), ('5', '12'), ('9', '4'), ('3', '11'), ('6', '17'), ('4', '9'), ('7', '15'), ('2', '18'), ('1', '3'), ('8', '13'), ('5', '6'), ('3', '14'), ('9', '16'))
    for i, (a, b) in enumerate(F[:13 + (f > 1)]):
        u, v = -140 + i % 5 * 58, -112 + i // 5 * 52; c = '9e1e26' if i in (4, 8, 13) else '263b84'
        for s, dy in ((a, 0), (b, 21)):
            p = q((u + 16, v + dy))[0]; say(im, s, p[0], p[1], 3, c, True, -4)
        stroke(im, q((u + 2, v + 18), (u + 30, v + 18)), c, 2); stroke(im, q((u + 40, v + 18), (u + 50, v + 18)), c, 2); stroke(im, q((u + 45, v + 13), (u + 45, v + 23)), c, 2)
    w = (378 + (0, 4, 0, -4)[f], 206 + (0, 3, 6, 3)[f]); k = 1.45; w = aim((w[0] - 80, w[1] - 40), 208, k, -1, (62, 2)); sleeve_(im, (620, 370), (500, 290), w, k, RED, None, RED[3]); write(im, place(*w, 208, k, -1), SKINS[1], k, ('9e1e26', '2a191c', '5b1018'), 'c03a5b')
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
