"""«Рулон пуст»: втулка с клочком, ботинки соседа, торг под перегородкой, очередь на шаг дальше."""
from shots.wc import *  # noqa: F401, F403
from chars import granny, npc_masha, npc_zaven
SUIT = BLUE


def s1(f=0):
    im = new(); tiles(im); crack(im, 420, 20)
    P(im, [(116, 40), (396, 40), (396, 58), (116, 58)], INK); P(im, [(118, 42), (394, 42), (394, 55), (118, 55)], STEEL[1]); im.rect(118, 42, 276, 4, STEEL[0])
    for x in (118, 372):
        P(im, [(x, 46), (x + 22, 46), (x + 22, 138), (x, 138)], STEEL[1]); im.rect(x, 46, 5, 92, STEEL[0]); im.rect(x + 16, 46, 6, 92, STEEL[2])
    im.rect(140, 160, 236, 12, '415069')
    o = P(im, [(140, 96), (372, 96), (372, 146), (140, 146)], 'ae6942'); im.rect(140, 96, 232, 10, 'cd8d59'); im.rect(140, 134, 232, 12, '80432e')
    for x in range(150, 372, 26):
        stroke(im, [(x, 98), (x + 20, 144)], '94432e', 2, 2, o)
    d = (0, 5, 0, -5)[f]
    o = part(im, [(236, 142, 1), (286, 142, 1), (290 + d, 190, 1), (280 + d, 204, 1), (272 + d, 194, 1), (262 + d, 210, 1), (254 + d, 196, 1), (242 + d, 206, 1), (238 + d * .6, 180)], 'eee2e6'); part(im, [(274, 142), (286, 142), (290 + d, 190), (280 + d, 200), (276, 170)], 'd6c0c7', o); stroke(im, [(240, 160), (286, 160)], 'd6c0c7', 2, 2, o)
    return im


def wall(im):
    """Перегородка: всё, что выше её края, спрятано."""
    im.rect(0, 0, W, 76, STEEL[1])
    for x in (84, 256, 428):
        im.rect(x, 0, 3, 76, STEEL[2])
    im.rect(0, 76, W, 4, STEEL[0]); im.rect(0, 80, W, 16, STEEL[2])


def under(f):
    im = new(); floor(im, 122, 300); im.rect(0, 96, W, 26, '222838'); wall(im)
    return im


def s2(f=0):
    im = under(f)
    for x, d in ((150, 1), (262, 1)):
        boot(im, x, 206, 1.35, d, leg=SUIT, top=82)
    wall(im)
    u = (0, 0, 14, 5)[f]
    P(im, [(352, 96), (424, 96), (420, 190), (358, 182)], CREAM); P(im, [(424, 96), (500, 96), (496, 180), (420, 190)], 'd6c0c7'); say(im, 'НОВОСТИ', 362, 106, 2, INK); say(im, 'КУРС', 434, 106, 2, '9e1e26')
    for i in range(6):
        stroke(im, [(364, 126 + i * 9), (412, 127 + i * 9)], 'c0a6ae', 2); stroke(im, [(430, 127 + i * 8), (486 - i % 3 * 8, 125 + i * 8)], '997d84', 2)
    if u:
        part(im, [(424, 96, 1), (424 - u * 3, 100, 1), (416 - u * 3, 180), (420, 190, 1)], 'ffffff')
    return im


def s3a(f=0):
    im = under(f)
    limb(im, (150, 20), (138, 98), (146, 134), 1.35, SUIT, SKINS[2], None); limb(im, (404, 20), (404, 96), (376, 140), 1.35, SUIT, SKINS[2], 'cup', 152, -1)
    wall(im)
    x = 186 + (0, 3, 6, 3)[f]; roll(im, x, 196, 1.3, 0); hand(im, 'grip', (146 + (0, 3, 6, 3)[f], 140), 74, 1.3, SKINS[2]); body.cuff(im, (146 + (0, 3, 6, 3)[f], 140), 74, 1.35, SUIT[0], SUIT[2])
    P(im, [(286, 206), (346, 206), (346, 236), (286, 236)], INK); P(im, [(288, 208), (344, 208), (344, 234), (288, 234)], '919445'); say(im, '100', 317, 214, 3, CREAM, True)
    return im


def s3b(f=0):
    im = under(f); x = 330 + f * 8
    limb(im, (440, 20), (438, 96), (400 + f * 8, 140), 1.35, SUIT, SKINS[2], None)
    wall(im)
    roll(im, x, 186, 1.3); P(im, [(40, 220), (x + 4, 220), (x + 4, 229), (40, 229)], 'eee2e6'); im.rect(40, 227, x - 36, 3, 'd6c0c7')
    for i in range(7):
        im.rect(66 + i * 40, 221, 2, 6, 'c0a6ae')
    hand(im, 'grip', (400 + f * 8, 146), 136, 1.3, SKINS[2], -1); body.cuff(im, (400 + f * 8, 146), 136, 1.35, SUIT[0], SUIT[2])
    for i in range(3):
        stroke(im, [(200 - i * 14, 160 + i * 16), (276 - i * 10, 160 + i * 16)], '8797b0', 3, 1)
    return im


def bank(im, sign='ОКНО 1'):
    """Зал банка с рабочего места."""
    im.rect(0, 0, W, H, '415069')
    for x in range(0, W, 92):
        im.rect(x, 0, 60, 9, 'fce497')
    im.rect(0, 9, W, 5, '2f3749')
    for x in range(30, W, 120):
        im.rect(x, 14, 14, 190, '5b6d89'); im.rect(x, 14, 4, 190, '8797b0')
    im.rect(0, 196, W, 104, '2f3749')
    if sign:
        n = wide(sign, 3); im.rect(300, 24, n + 20, 30, INK); im.rect(302, 26, n + 16, 26, '161a26'); say(im, sign, 310, 32, 3, '8fe3a0')


def s3c(f=0):
    im = new(); bank(im)
    b = (0, 1, 0, 0)[f]
    for c, x, y, k, cl, sk, m in ((granny, 236, 62, 1.12, RED, 1, 'flat'), (npc_zaven, 330, 46, 1.14, WHITE, 2, 'side'), (npc_masha, 424, 56, 1.1, GREEN, 1, 'side')):
        Man(im, c, x, y + b, k, cl, sk, tilt=6, mirror=c is not npc_masha).draw(mood=m)
    # прищепка у бабушки не нужна: она держит нос
    P(im, [(176, 0), (206, 0), (206, 300), (176, 300)], '6c2418'); P(im, [(0, 0), (178, 0), (178, 300), (0, 300)], '94432e')
    for x in (50, 110):
        im.rect(x, 0, 3, 300, '80432e')
    im.rect(200, 236, 312, 8, '9e1e26'); im.rect(200, 236, 312, 3, 'c03a5b')
    for x in (222, 500):
        P(im, [(x - 4, 200), (x + 4, 200), (x + 4, 300), (x - 4, 300)], GOLD)
    for i in range(3):
        stroke(im, [(70 + i * 30 + (0, 4, -4, 4)[(f + i) % 4], 214), (62 + i * 30, 186), (76 + i * 30, 160), (66 + i * 30, 132)], '919445', 4, 1)
    im.rect(0, 220, 206, 80, '80432e'); im.rect(0, 218, 206, 5, 'b86640')
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
