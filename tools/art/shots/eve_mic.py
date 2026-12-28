"""«Открытый микрофон»: сцена из поддонов; Ведущий тянет микрофон; хохочущий зал; устрица на сцене."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_host, valya, npc_guest, npc_crunch, npc_friend, npc_friend2, npc_date_m, npc_match_f, npc_kassa, npc_scarf

TEAL = ('81b7e2', '3d9a9a', '456fa6', '263b84')


def bricks(im, y1=214, c=('402b2f', '2a191c')):
    im.rect(0, 0, W, y1, c[0])
    for i, v in enumerate(range(0, y1, 18)):
        im.rect(0, v, W, 2, c[1])
        for x in range(-20 + i % 2 * 24, W, 48):
            im.rect(max(0, x), v, 2, min(18, y1 - v), c[1])


def mike(im, x, y, k=1.0, deg=0):
    """Микрофон: (x, y) — середина сетки."""
    q = rot(x, y, deg, k); part(im, q((-7, 10, 1), (7, 10, 1), (5, 58, 1), (-5, 58, 1)), '161a26'); stroke(im, q((-3, 14), (-2, 54)), '5b6d89', 2 * k, 1); part(im, oval(x, y, 14 * k, 15 * k), STEEL[2]); part(im, oval(x - 3 * k, y - 3 * k, 9 * k, 9 * k), STEEL[1])
    for i in (-6, 0, 6):
        stroke(im, q((-12, i), (12, i)), STEEL[3], 1.4 * k, 1.4 * k)
    stroke(im, q((-9, 9), (9, 9)), GOLD, 4 * k, 4 * k)


def pallets(im, x0, x1, y):
    for v in (0, 20):
        P(im, [(x0, y + v), (x1, y + v), (x1, y + v + 8), (x0, y + v + 8)], 'cd8d59'); im.rect(x0, y + v, x1 - x0, 2, 'fce497')
        for i in range(5):
            x = x0 + i * (x1 - x0 - 16) / 4; P(im, [(x, y + v + 8), (x + 16, y + v + 8), (x + 16, y + v + 20), (x, y + v + 20)], '80432e')


def s1(f=0):
    im = new(); bricks(im, 200); P(im, [(228, 0), (284, 0), (350, 178), (162, 178)], '80432e'); P(im, [(240, 0), (272, 0), (316, 178), (196, 178)], 'ae6942'); im.rect(0, 198, W, 102, '161a26'); pallets(im, 156, 356, 170)
    x, y = 250, 172; 
    for s in (-1, 1):
        P(im, [(x + 9 * s - 6, y - 46), (x + 9 * s + 6, y - 46), (x + 10 * s + 6, y), (x + 10 * s - 6, y)], BLUE[2])
    m = Man(im, npc_scarf, x - 38, y - 150, .6, SLATE_, tilt=2, bottom=y - 40); m.torso(); lay(im, layer(npc_date_m, x - 38, y - 150, .6, blink=f == 3)); d = (0, 2, -2, 1)[f]; k = .6; C = (GREEN[0], GREEN[2]); w = (x - 34 + d, y - 42); limb2(im, (x - 22, y - 78), (x - 14, y - 38), w, k, GREEN, False, 0, C); edge_(im, place(*w, -104, k, -1), SKINS[1], k, lambda: paper(im, x - 42 + d, y - 72, 26, 34, d * 2, 4))
    w = (x + 30, y - 38); limb2(im, (x + 24, y - 78), (x + 34, y - 58), w, k, GREEN, False, 0, C); rest(im, place(*w, 96, k, 1), SKINS[1], k)
    stroke(im, [(300, 170), (300, 88)], STEEL[1], 4, 4); part(im, oval(300, 170, 18, 5), STEEL[3]); mike(im, 296, 82, .62, 40)
    for i, (a, c) in enumerate(((52, HAIR_[0]), (136, HAIR_[1]), (236, HAIR_[0]), (334, HAIR_[1]))):
        t = Img(W, H); back(t, a, 190 + i % 2 * 10, .84, SKINS[1], BLACK); lay(im, tint(t, ('161a26', '222838', '2a191c', '402b2f')))
    o = Img(W, H); back(o, 448, 150, 1.06, SKINS[1], GREY); lay(im, tint(o, ('222838', '2a191c', '402b2f', '6a4d58')))
    for a, b, r in ((414, 176, 17), (482, 176, 17), (448, 142, 24)):   # причёска тёти Вали
        part(im, oval(a, b, r, r), '6c2418'); part(im, oval(a - 4, b - 5, r * .6, r * .5), '94432e')
    return im


SLATE_ = ('8797b0', '5b6d89', '415069', '2f3749')
HAIR_ = ('2a191c', '402b2f')


def s2(f=0):
    im = new('222838'); 
    for i in range(12):
        a = math.radians(i * 30 + f * 3); P(im, [(452, 28), (452 + 620 * math.cos(a), 28 + 620 * math.sin(a)), (452 + 620 * math.cos(a + .24), 28 + 620 * math.sin(a + .24))], '2f3749')
    part(im, oval(452, 28, 54, 54), 'debd52'); part(im, oval(452, 28, 40, 40), 'fce497'); part(im, oval(452, 28, 24, 24), 'ffffff')
    m = Man(im, npc_host, 206, 8, 1.44, YELL, tilt=-6).draw(talk=f in (1, 2)).hang('r'); d = (0, 4, 7, 3)[f]; k = 1.4; c = (110 + d, 204); w = hold_wrist(c, 198, k, 10); limb2(im, (242, 200), (246, 272), w, k, YELL, False, 0, (YELL[0], YELL[2]))
    for i, (x, y) in enumerate(((236, 210), (330, 230), (372, 200), (290, 246))):
        glint(im, x, y, (0, 5, 9, 4)[(f + i) % 4])
    hold(im, c, -104, 198, k, m.sk, lambda: mike(im, 86 + d, 108, 2.5, -14), 10); return im


def s3a(f=0, lady=False):
    im = new(); panels(im, 210); night(im, 18, 12, 122, 78, f); hang(im, 422, 26, 60, '80432e', 210, 90); u = [(0, -5, 0, 4)[(f + i) % 4] for i in range(8)]
    for i, (c, x, y, k, cl, kw) in enumerate(((npc_friend2, 118, 52, .82, TEAL, {}), (npc_match_f, 222, 40, .84, YELL, {}), (npc_date_m, 318, 52, .82, GREEN, {}), (npc_guest, 24, 82, 1.0, RED, {}), (npc_crunch, 298, 96, .98, GREEN, {}))):
        Man(im, c, x, y + u[i], k, cl, 3 if c is npc_match_f else 1, tilt=(-8, 6, -6, 8, -7)[i]).draw(mood='laugh', talk=False)
    v = Man(im, valya, 414, 64, .76, GREY, tilt=0).draw(mood='solemn'); im.rect(0, 212, W, 88, '2a191c'); im.rect(0, 212, W, 4, '6c2418'); cupc(im, 462, 224, .7, f=f); ha(im, 146, 26 + u[1], 5, 'fce497', -8); ha(im, 292, 22 + u[2], 5, 'fce497', 8); ha(im, 6, 96 + u[3], 4, 'fce497', -8)
    t = Img(W, H); hero_back(t, 216, 100 + (0, 2, 0, 2)[f], 1.12, SKINS[1], lady, f); lay(im, tint(t, ('161a26', '161a26', '222838', '2f3749'))); stroke(im, [(290, 300), (290, 142)], STEEL[2], 5, 5); mike(im, 286, 130, .9, 30); return im


def s3b(f=0, skin=1):
    im = new(); bricks(im, 212); P(im, [(226, 0), (290, 0), (390, 190), (126, 190)], '80432e'); P(im, [(242, 0), (274, 0), (344, 190), (172, 190)], 'ae6942'); pallets(im, 120, 400, 170); P(im, [(212, 152), (326, 152), (320, 170), (218, 170)], '6c2418'); tank(im, 206, 62, 126, 86, f, (.1, .5, 1, .5)[f], k=.95)
    stroke(im, [(376, 170), (376, 34), (330, 30)], STEEL[1], 5, 5); part(im, oval(376, 170, 22, 5), STEEL[3]); mike(im, 318, 40, .9, 62); table(im, 214)
    cupc(im, 442, 248, 1.0, f=f); d = (0, 8, 0, 8)[f]; k = 1.5; w = (112, 250 - d); limb2(im, (-110, 350), (10, 296), w, k, HERO, False, 0, CUFF); rest(im, place(*w, -8, k, 1), SKINS[int(skin)], k, None, 2)
    for i in range(3):
        stroke(im, [(200 + i * 14, 226 - i * 7), (216 + i * 16, 218 - i * 9)], 'fce497', 4, 2) if d else None
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
