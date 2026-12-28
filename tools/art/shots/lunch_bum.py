"""«Философ с лавочки»: голуби-ученики; вывеска в глазах; отражение без маски; небо из ячеек; сухое место."""
from shots.street import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_bum


def s1(f=0):
    im = new(); bank(im, f, 150, lit=(4,)); rain(im, f, 200, 60); bench(im, 96, 416, 190, seat=False)
    m = Man(im, npc_bum, 186, 36, 1.1, BROWN, tilt=-4).draw(blink=f == 3); bench(im, 96, 416, 204, back_=False); k = 1.05; w = (292, 214); sleeve_(im, (300, 174), (322, 222), w, k, BROWN); rest(im, place(*w, 176, k, 1), m.sk, k); w = (226, 212); sleeve_(im, (214, 174), (192, 222), w, k, BROWN); rest(im, place(*w, 4, k, -1), m.sk, k)
    for i, (x, y, k, d) in enumerate(((44, 226, 1.1, 1), (112, 242, 1.2, 1), (196, 250, 1.25, 1), (318, 250, 1.25, -1), (398, 242, 1.2, -1), (470, 226, 1.1, -1))):
        bird(im, x, y - (3 if f == i % 4 else 0), k, d)
    return im


def s2(f=0):
    im = new(); bank(im, f, 130, False); rain(im, f, 140, 40); im.rect(0, 150, W, 14, WOOD[1]); im.rect(0, 150, W, 3, WOOD[0]); im.rect(0, 178, W, 14, WOOD[1]); im.rect(0, 178, W, 3, WOOD[0])
    m = Man(im, npc_bum, 28, 2, 1.62, BROWN, tilt=5).draw(talk=f in (1, 2)).hang('l'); im.rect(0, 238, W, 62, WOOD[2]); im.rect(0, 236, W, 4, WOOD[0])
    for x in (50, 75):                                     # в глазах вывеска
        a, b = m.pt(x, 54); im.rect(int(a) - 6, int(b) - 3, 12, 5, '161a26'); im.rect(int(a) - 4, int(b) - 1, 8, 2, '8fe3a0')
    d = (0, 14, 28, 12)[f]; part(im, oval(424, 236, 66, 10), 'b86640'); k = 1.5; w = (316 + d, 224); sleeve_(im, (196, 206), (250 + d * .4, 284), w, k, BROWN); rest(im, place(*w, 2, k, 1), m.sk, k)
    for i in range(7):
        x, y = 400 + d + i * 13, 220 - (i * 17 + f * 9) % 40; part(im, [(x, y - 5), (x + 3, y), (x, y + 4), (x - 3, y)], '81b7e2')
    return im


def s3a(f=0):
    im = new('415069')
    for v in (60, 128, 206):
        im.rect(0, v, W, 2, '2f3749')
    for x in (60, 190, 330, 460):
        stroke(im, [(x, 0), (x * 1.2 - 50, 300)], '2f3749', 2)
    part(im, oval(330, 116, 166, 108), '5b6d89'); o = part(im, oval(330, 114, 158, 100), '8797b0'); part(im, oval(330, 116, 150, 92), '6f82a0', o)
    # отражение: шляпа, тёмная голова, лицо сползает, как маска
    part(im, [(230, 216), (244, 166), (300, 148), (350, 148), (406, 166), (424, 216)], '2f3749', o); part(im, [(290, 150), (282, 96), (294, 56), (326, 42), (358, 56), (368, 96), (360, 150), (326, 164)], '222838', o)
    d = (0, 4, 8, 4)[f]; q = rot(352 + d, 118 + d, 14); c = part(im, q((-32, -34), (0, -46), (32, -34), (34, 6), (20, 38), (0, 48), (-22, 36), (-34, 6)), 'f8a691', o); part(im, q((10, -44), (32, -34), (34, 6), (20, 38), (8, 44), (20, 0)), 'd78579', c)
    for s in (-1, 1):
        part(im, q((14 * s - 7, -10), (14 * s, -15), (14 * s + 7, -10), (14 * s, -5)), '222838', c); stroke(im, q((14 * s - 8, -20), (14 * s + 8, -21)), '80432e', 3, 2, c)
    stroke(im, q((-12, 20), (0, 25), (13, 18)), '94432e', 3, 2, c); stroke(im, q((0, -8), (4, 8), (-2, 9)), 'cb7053', 2, 2, c); stroke(im, q((-30, -30), (-46, -52)), 'd78579', 3, 1, o)
    for r in ((0, 40, 80, 120)[f],):
        if r:
            p = oval(330, 114, r, r * .62); stroke(im, p + p[:1], 'b9c4d4', 2, 2, o)
    k = 1.5; w = aim((140, 182), -26, k, 1, (52, 4)); sleeve_(im, (-90, 360), (-6, 286), w, k, BROWN); pinch_(im, place(*w, -26, k, 1), SKINS[1], k, lambda: coin(im, 148, 174, 18))
    return im


def s3b(f=0, lady=False):
    im = new('161a26'); C = ('263b84', '2f4a9a', '456fa6', '6f55b8')
    for i in range(9):
        for j in range(5):
            x, y = i * 58 - 4, j * 40 - 4; c = C[(i * 5 + j * 3) % 4 if (i + j) % 4 == 0 else (i + j) % 2]; P(im, [(x + 2, y + 2), (x + 56, y + 2), (x + 56, y + 38), (x + 2, y + 38)], c); im.rect(x + 2, y + 2, 54, 2, '81b7e2'); im.rect(x + 14, y + 14, 22, 9, '161a26'); part(im, oval(x + 46, y + 20, 3, 3, 6), GOLD)
    x, y = 344, 36; r = (0, 4, 8, 4)[f]
    for i in range(10):
        a = math.radians(i * 36 + f * 9); P(im, [(x + 24, y + 18), (x + 24 + (96 + r) * math.cos(a), y + 18 + (74 + r) * math.sin(a)), (x + 24 + (96 + r) * math.cos(a + .2), y + 18 + (74 + r) * math.sin(a + .2))], 'debd52')
    part(im, oval(x + 24, y + 18, 46 + r, 34 + r * .7), 'fce497'); P(im, [(x, y), (x + 48, y), (x + 48, y + 36), (x, y + 36)], 'ffffff'); P(im, [(x + 48, y), (x + 76, y - 10), (x + 76, y + 42), (x + 48, y + 36)], '456fa6')
    im.rect(0, 206, W, 94, '161a26'); 
    for a, k, hat in ((198, 1.0, True), (310, .96, False)):
        o = Img(W, H); hero_back(o, a, 108, k * .86, SKINS[1], lady and not hat, f, coat=BROWN if hat else HERO)
        if hat:
            part(o, [(a - 32, 132, 1), (a - 26, 106), (a, 88), (a + 26, 106), (a + 32, 132, 1)], RED[1]); part(o, oval(a, 88, 8, 8, 10), CREAM); im_ = part(o, [(a - 34, 126, 1), (a, 120), (a + 34, 126, 1), (a + 34, 138, 1), (a, 132), (a - 34, 138, 1)], CREAM)
        lay(im, tint(o, ('161a26', '222838', '2a3042', '2f3749', '415069', '5b6d89')))
    bench(im, 120, 392, 226); return im


def s3c(f=0, lady=False):
    im = new(); bank(im, f, 158, sx=300); P(im, [(330, 50), (398, 50), (398, 160), (330, 160)], '5b6d89'); g = P(im, [(336, 56), (392, 56), (392, 160), (336, 160)], 'fce497'); x = 364 - f; b = f % 2
    part(im, [(x - 16, 146 - b), (x - 18, 104 - b), (x - 8, 96 - b), (x + 8, 96 - b), (x + 18, 104 - b), (x + 16, 146 - b)], '415069'); part(im, oval(x, 84 - b, 10, 13, 12), '402b2f')
    if lady:
        part(im, [(x - 3, 94 - b), (x + 3, 94 - b), (x + 4 + f % 2 * 2, 108 - b), (x + f % 2 * 2, 118 - b), (x - 4 + f % 2, 108 - b)], '6a4d58'); im.rect(int(x) - 3, 95 - b, 6, 2, 'c03a5b')
    for s in (-1, 1):
        stroke(im, [(x + 7 * s, 144 - b), (x + 8 * s, 164 - (4 if (f % 2) == (s > 0) else 0))], '222838', 9, 7)
    P(im, [(336, 160), (392, 160), (420, 214), (308, 214)], 'debd52'); rain(im, f, 180, 60)
    k = 1.42; back(im, 150, 28, k, SKINS[1], BROWN, hair=('eee2e6', 'd6c0c7', 'c0a6ae'))
    o = part(im, [(100, 86, 1), (106, 44), (126, 14), (150, 4), (176, 14), (196, 44), (202, 86, 1), (150, 74)], RED[1]); part(im, [(176, 14), (196, 44), (202, 86), (176, 80)], RED[2], o); part(im, [(97, 72, 1), (150, 60), (205, 72, 1), (205, 92, 1), (150, 80), (97, 92, 1)], CREAM); part(im, oval(150, 4, 13, 12), CREAM)
    for u in (122, 150, 176):
        im.rect(u - 6, 40, 11, 4, CREAM); im.rect(u + 5, 34, 3, 7, CREAM); im.rect(u - 6, 43, 2, 5, CREAM); im.rect(u + 2, 43, 2, 5, CREAM)
    for v in (200, 226):
        P(im, [(0, v), (W, v), (W, v + 18), (0, v + 18)], WOOD[1]); im.rect(0, v, W, 3, WOOD[0]); im.rect(0, v + 16, W, 3, WOOD[3])
    P(im, [(292, 200), (424, 200), (424, 218), (292, 218)], 'cd8d59'); im.rect(292, 200, 132, 3, 'fce497'); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
