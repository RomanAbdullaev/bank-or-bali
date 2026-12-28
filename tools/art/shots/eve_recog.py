"""«Это же вы!»: глаза из-за стула; палец в зрителя; тост; рассказ на стуле и герой за меню."""
from shots.cafe import *  # noqa: F401, F403
from chars import npc_guest, npc_friend2, npc_date_m, npc_match_f, npc_crunch, npc_host

TEAL = ('81b7e2', '3d9a9a', '456fa6', '263b84')


def s1(f=0):
    im = new(); panels(im, 200); hang(im, 256, 28, 84, '94432e', 200, 190); y = (150, 128, 108, 96)[f]; t = Img(W, H); lay(t, layer(npc_guest, 176, y - 66, 1.26, mood='shock')); 
    for a in (24, 488):
        P(im, [(a - 108, 162), (a + 108, 162), (a + 108, 240), (a - 108, 240)], '5b1018')
    lay(im, t, {(x, v) for x in range(W) for v in range(160)}); P(im, [(148, 154), (364, 154), (364, 240), (148, 240)], '9e1e26'); P(im, [(148, 154), (364, 154), (364, 162), (148, 162)], 'c03a5b')
    for x in range(164, 360, 24):
        part(im, oval(x, 176, 4, 4, 8), GOLD)
    if f > 1:
        for s in (-1, 1):
            hx = 256 + 70 * s
            for i in range(4):
                finger(im, (hx - 15 + i * 10, 148), (hx - 15 + i * 10, 154), (hx - 15 + i * 10, 168), 10, SKINS[1])
    table(im, 206); dish(im, 176, 234, 76, .24); patty(im, 160, 230, 32, 11); part(im, oval(206, 230, 24, 9), 'ffffff'); part(im, oval(206, 229, 10, 5), 'debd52'); cupc(im, 372, 246, 1.1, f=f)
    stroke(im, [(66, 262), (76, 214)], INK, 7, 7); stroke(im, [(66, 260), (76, 212)], STEEL[0], 5, 5)
    for i in (-5, 0, 5):
        stroke(im, [(77 + i, 212), (80 + i, 194)], STEEL[0], 3, 2)
    return im


def crowd(im, f, mood=None):
    for i, (c, x, y, cl, sk) in enumerate(((npc_friend2, -8, 60, TEAL, 1), (npc_date_m, 76, 48, GREEN, 1), (npc_match_f, 330, 44, YELL, 3), (npc_crunch, 424, 62, GREEN, 1))):
        Man(im, c, x, y - ((0, 2, 0, 2)[(f + i) % 4] if mood else 0), .84, cl, sk, tilt=(5, 4, -4, -5)[i], mirror=x > 200).draw(mood=mood, blink=f == i)


def s2(f=0):
    im = new(); panels(im, 206); hang(im, 256, 4, 60, '80432e', 206, 200); crowd(im, f); m = Man(im, npc_guest, 168, 2, 1.4, RED, tilt=(4, 6, 7, 5)[f]).draw(talk=f != 0, mood='shock' if f == 3 else None); P(im, [(120, 214), (400, 214), (400, 300), (120, 300)], '820f0f'); im.rect(120, 214, 280, 7, 'c03a5b')
    for x in range(138, 396, 24):
        part(im, oval(x, 232, 4, 4, 8), GOLD)
    m.arm(-1, (176, 250), (214, 214), 'flat', 2); m.arm(1, (396, 214), (366 + (0, 2, 4, 2)[f], 158 + (0, 5, 9, 4)[f]), 'point', 112, -1)
    return im


def s3a(f=0):
    im = new(); panels(im, 206); tank(im, 402, 78, 98, 84, f, 1, True, .74); hang(im, 256, 4, 60, '80432e', 206, 200)
    for i, (c, x, y, cl, sk) in enumerate(((npc_friend2, 4, 56, TEAL, 1), (npc_date_m, 310, 52, GREEN, 1))):
        n = Man(im, c, x, y, .88, cl, sk, tilt=4).draw(mood='laugh'); w = (x + 112, 104 - (0, 3, 5, 2)[(f + i) % 4]); mug(im, w[0] + 2, w[1] - 6, .8); n.arm(1, (x + 126, 176), w, 'grip', -90, -1)
    m = Man(im, npc_guest, 128, 8, 1.38, RED, tilt=-4).draw(mood='laugh' if f % 2 else None); table(im, 216); d = (0, 4, 7, 3)[f]; w = (346, 120 - d); mug(im, 346, 116 - d, 1.7); steam(im, 346, 52 - d, f, 30); m.arm(1, (354, 236), w, 'grip', -92, -1)
    q = rot(112, 238, -6); P(im, q((-76, -30), (80, -30), (80, 34), (-76, 34)), INK); P(im, q((-80, -34), (76, -34), (76, 30), (-80, 30)), CREAM); stroke(im, q((-66, -10), (66, -10), (66, 20), (-66, 20), (-66, -10)), 'c03a5b', 3, 3); a = q((0, -2))[0]; say(im, 'ОПЛАЧЕНО', a[0], a[1], 3, 'c03a5b', True, -6); a = q((-70, -28))[0]; say(im, 'СЧЕТ', a[0], a[1], 2, '997d84', False, -6); return im


def s3b(f=0, skin=1):
    im = new(); panels(im, 216); tank(im, 402, 84, 98, 86, f, 0, k=.74); m = Man(im, npc_guest, 214, 14, .92, RED, tilt=(5, -5, 6, -4)[f], bottom=200).draw(talk=f != 2, mood='shock' if f == 1 else None)
    for s in (-1, 1):
        m.arm(s, (273 + 78 * s, 92 + (0, 6, 0, -4)[f] * s), (273 + 92 * s, 44), 'flat', -90 + (14, -10, 20, 0)[f] * s, s)
    P(im, [(236, 198), (268, 198), (268, 262), (240, 262)], NAVY[2]); P(im, [(276, 198), (308, 198), (304, 262), (276, 262)], NAVY[1]); im.rect(214, 234, 118, 9, 'cd8d59')
    for i, x in enumerate((196, 268, 344, 420, 488)):
        t = Img(W, H); back(t, x, 188 + i % 2 * 8, .74, SKINS[1], BLACK); lay(im, tint(t, ('161a26', '222838', '2a191c', '402b2f')))
    sk = SKINS[int(skin)]; part(im, [(28, 104), (32, 66), (56, 44), (108, 42), (138, 64), (144, 104), (142, 132), (30, 132)], sk[2]); part(im, [(24, 102), (26, 62), (52, 34), (112, 32), (146, 60), (150, 102), (134, 82), (110, 70), (60, 72), (38, 84)], '402b2f'); part(im, [(30, 76), (52, 40), (92, 36), (62, 56)], '6a4d58')
    for s in (-1, 1):
        x = 87 + 25 * s; d = (4, 4, -3, 0)[f]; part(im, oval(x, 104, 15, 14), 'ffffff'); part(im, oval(x + d, 105, 7, 8), INK); part(im, oval(x + d - 2, 102, 2.4, 2.4, 6), 'ffffff'); stroke(im, [(x - 13, 84 - 3 * s), (x + 13, 84 + 3 * s)], '402b2f', 5, 4)
    P(im, [(22, 122), (156, 122), (162, 300), (16, 300)], '161a26'); P(im, [(26, 126), (152, 126), (158, 300), (20, 300)], '263b84'); P(im, [(34, 134), (144, 134), (148, 300), (30, 300)], CREAM); say(im, 'МЕНЮ', 89, 146, 5, '9e1e26', True)
    for i in range(4):
        im.rect(46, 186 + i * 18, 60 - i % 2 * 14, 4, 'c0a6ae'); im.rect(122, 186 + i * 18, 14, 4, 'debd52')
    for s in (-1, 1):
        for i in range(4):
            y = 164 + i * 13; x = 89 + 70 * s; finger(im, (x + 10 * s, y), (x, y), (x - 16 * s, y), 12, sk)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
