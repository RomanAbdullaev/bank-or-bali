"""«Сотка до зарплаты»: карманы наружу, монета на ладони, купюра среди расписок, два пустых кармана, спина «ОХРАНА»."""
from shots.kit import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_tolik
from shots.common import note
from shots.smoke import cap, stamp


def s1(f=0):
    im = porch(f, 330)
    m = Man(im, npc_tolik, 176, 18 + (0, 1, 2, 1)[f], 1.36, BLACK, tilt=-7).draw(talk=f in (1, 2), badge=False); cap(im, m.x, m.y, m.k, m.tilt, -2, 4, -6)
    for s in (-1, 1):                                      # вывернутые карманы: он тянет их за уголки
        k = 1.25; g = 176 if s > 0 else 4; w = aim((263 + 40 * s, 218), g, k, s, (54, 4)); sleeve_(im, (263 + 54 * s, 192), (263 + 134 * s, 242), w, k, BLACK); x = 263 + 28 * s

        def lining():
            o = part(im, [(x - 19 * s, 186, 1), (x + 19 * s, 186, 1), (x + 19 * s, 206), (x + 23 * s, 226, 1), (x - 2 * s, 224), (x - 16 * s, 208)], CREAM); part(im, [(x + 5, 186), (x + 19, 186), (x + 17, 210), (x + 10, 226), (x + 4, 212)], 'd6c0c7', o); stroke(im, [(x - 8, 190), (x + 2 * s, 208), (x + 16 * s, 222)], 'c0a6ae', 2, 1, o); stroke(im, [(x - 22, 185), (x + 22, 185)], INK, 5, 5)
        pinch_(im, place(*w, g, k, s), m.sk, k, lining)
    im.rect(0, 238, W, 62, '2f3749'); im.rect(0, 234, W, 6, 'b9c4d4')
    # всё богатство на перилах
    stroke(im, [(210, 228), (232, 231)], GOLD, 5); part(im, [(196, 227), (204, 220), (213, 226), (206, 234)], GOLD); part(im, [(201, 227), (205, 224), (209, 227), (205, 230)], '2f3749'); stroke(im, [(226, 231), (226, 236)], GOLD, 3)
    part(im, [(276, 230), (284, 222), (300, 224), (306, 232), (290, 235)], 'c03a5b'); part(im, [(270, 224, 1), (280, 228), (272, 234, 1)], 'f8a6b8'); part(im, [(302, 227), (314, 222, 1), (313, 235, 1)], 'f8a6b8')
    for i, (x, y) in enumerate(((244, 232), (252, 229), (262, 233), (324, 231), (332, 233), (186, 232))):
        part(im, [(x - 4, y), (x, y - 3), (x + 4, y), (x, y + 3)], CREAM); im.rect(x - 1, y - 1, 2, 1, INK)
    y = 150 + 22 * f; part(im, [(390 - 5, y), (390, y - 7), (395, y), (390, y + 7)], CREAM); im.rect(389, y - 3, 2, 6, INK)
    return im


def s2(f=0):
    im = porch(f, 360)
    m = Man(im, npc_tolik, 34, 16, 1.6, BLACK, tilt=9).draw(mood='sad', blink=f == 3, talk=f in (1, 2), badge=False); cap(im, m.x, m.y, m.k, m.tilt, 0, 4, 4)
    k = 1.5; w = (92, 250 + (0, 1, 2, 1)[f]); sleeve_(im, (74, 218), (30, 300), w, k, BLACK); rest(im, place(*w, -26, k, -1), m.sk, k)
    w = (322, 226); sleeve_(im, (196, 218), (250, 292), w, k, BLACK); open_(im, place(*w, -6, k, -1), m.sk, k)
    y = 204 + (0, -1, -2, -1)[f]; coin(im, 362, y, 20); glint(im, 352, y - 10, (0, 4, 7, 3)[f])
    return im


def s3a(f=0):
    """Нутро кармана: купюра уходит к чужим распискам."""
    im = new('222838')
    P(im, [(0, 0), (150, 0), (96, 300), (0, 300)], '2a191c'); P(im, [(404, 0), (512, 0), (512, 300), (448, 300)], '2a191c'); stroke(im, [(150, 0), (96, 300)], '6a4d58', 6); stroke(im, [(404, 0), (448, 300)], '402b2f', 6)
    for i in range(9):
        stroke(im, [(150 + i * 34, 0), (128 + i * 36, 300)], '2f3749', 2)
    for x, y, d, s, c in ((214, 30, -4, 'ЧЕСТНО', '94432e'), (160, 74, -14, 'ДОЛГ', '9e1e26'), (356, 84, 13, 'ВЕРНУ', '263b84')):
        paper(im, x, y + 40, 84, 116, d, 0); say(im, s, x + 2, y - 4, 2, c, True, d)
        for i in range(3):
            stroke(im, rot(x, y + 40, d)((-30, -22 + i * 11), (28, -22 + i * 11)), 'c0a6ae', 2)
    y = (18, 26, 34, 26)[f]
    note(im, [(258, y), (318, y + 6), (306, y + 126), (246, y + 120)])
    # пальцы Толика заталкивают сотню: рука сверху, со стороны хозяина куртки
    k = 1.5; w = aim((286, y + 56), 146, k, 1); sleeve_(im, (560, -150), (450, -36), w, k, BLACK); point2(im, place(*w, 146, k, 1), SKINS[1], k)
    o = P(im, [(118, 148), (402, 148), (418, 300), (102, 300)], '402b2f'); P(im, [(118, 148), (402, 148), (403, 164), (117, 164)], '6a4d58', o)
    for i in range(24):
        im.rect(124 + i * 12, 170, 7, 2, 'debd52')
    stamp(im, 260, 196, 4, BLACK, 3)
    return im


def s3b(f=0, skin=1, lady=False):
    """Двое с пустыми карманами, как в зеркале."""
    im = porch(f, 512, None); sk = SKINS[int(skin)]
    im.rect(0, 238, W, 62, '222838')
    m = Man(im, npc_tolik, 34, 26, 1.24, BLACK, tilt=6).draw(mood='sad', talk=f == 2, badge=False); cap(im, m.x, m.y, m.k, m.tilt, 0, 4, 5)
    hero_back(im, 400, 34, 1.2, sk, lady, f)
    for x0, c, h in ((113, BLACK, SKINS[1]), (400, HERO, sk)):
        for s in (-1, 1):
            d = (0, 2, 0, -2)[(f + (x0 > 200)) % 4]; k = 1.02; g = 176 if s > 0 else 4; w = aim((x0 + 36 * s, 230), g, k, s, (54, 4)); sleeve_(im, (x0 + 46 * s, 186), (x0 + 100 * s, 244), w, 1.08, c, CUFF if c is HERO else None)
            x = x0 + 26 * s; o = part(im, [(x - 17 * s, 200, 1), (x + 17 * s, 200, 1), (x + 17 * s, 220), (x + 19 * s, 238, 1), (x - 2 * s, 237 + d), (x - 15 * s, 222)], CREAM); part(im, [(x + 5, 200), (x + 17, 200), (x + 15, 222), (x + 9, 238), (x + 4, 226)], 'd6c0c7', o); stroke(im, [(x - 20, 199), (x + 20, 199)], c[3], 5, 5)
            pinch_(im, place(*w, g, k, s), h, k, lambda: None)
    for y in range(6, 236, 16):
        im.rect(255, y, 3, 9, 'fce497')
    return im


def s3c(f=0):
    im = porch(f, 340)
    back(im, 236, 34, 1.5, SKINS[1], BLACK, cap=NAVY, collar=BLACK[2])
    stamp(im, 236, 190, 3, BLACK, 6)
    puff(im, 372, 90 - f * 2, 40 + f); puff(im, 446, 50 - f * 3, 30 + f, ('8797b0', '6f82a0', '5b6d89'))
    stroke(im, [(286, 116), (306, 120), (330, 108)], 'b9c4d4', 6, 14)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
