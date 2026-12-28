"""«Это же вы!»: глаза из-за стула; палец в зрителя; тост; рассказ на стуле и герой за меню."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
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
                a = hx - 17 + i * 11.4; e = (166, 171, 170, 163)[i if s < 0 else 3 - i]; digit(im, [(a, 150), (a + .5, 157), (a, e)], SKINS[1], 5.4, 4.4)
    table(im, 206); dish(im, 176, 234, 76, .24); patty(im, 160, 230, 32, 11); part(im, oval(206, 230, 24, 9), 'ffffff'); part(im, oval(206, 229, 10, 5), 'debd52'); cupc(im, 372, 246, 1.1, f=f)
    stroke(im, [(66, 262), (76, 214)], INK, 7, 7); stroke(im, [(66, 260), (76, 212)], STEEL[0], 5, 5)
    for i in (-5, 0, 5):
        stroke(im, [(77 + i, 212), (80 + i, 194)], STEEL[0], 3, 2)
    return im


def crowd(im, f, mood=None):
    for i, (c, x, y, cl, sk) in enumerate(((npc_friend2, -8, 60, TEAL, 1), (npc_date_m, 76, 48, GREEN, 1), (npc_match_f, 330, 44, YELL, 3), (npc_crunch, 424, 62, GREEN, 1))):
        Man(im, c, x, y - ((0, 2, 0, 2)[(f + i) % 4] if mood else 0), .84, cl, sk, tilt=(5, 4, -4, -5)[i], mirror=x > 200).draw(mood=mood, blink=f == i).hang('' if c.__name__.endswith('friend2') else 'lr')


def s2(f=0):
    im = new(); panels(im, 206); hang(im, 256, 4, 60, '80432e', 206, 200); crowd(im, f); m = Man(im, npc_guest, 168, 2, 1.4, RED, tilt=(4, 6, 7, 5)[f]).draw(talk=f != 0, mood='shock' if f == 3 else None); P(im, [(120, 214), (400, 214), (400, 300), (120, 300)], '820f0f'); im.rect(120, 214, 280, 7, 'c03a5b')
    for x in range(138, 396, 24):
        part(im, oval(x, 232, 4, 4, 8), GOLD)
    k = 1.34; C = (RED[0], RED[2]); w = (212, 224); limb2(im, (208, 184), (168, 246), w, k, RED, False, 0, C); rest(im, place(*w, 2, k, -1), m.sk, k)
    g = 116; u = place(0, 0, g, k, 1)((56, 5))[0]; w = (330 - u[0], 226 - (0, 9, 14, 6)[f] - u[1]); limb2(im, (314, 184), (408, 222), w, k, RED, False, 0, C); point2(im, place(*w, g, k, 1), m.sk, k)
    return im


def s3a(f=0):
    im = new(); panels(im, 206); tank(im, 402, 78, 98, 84, f, 1, True, .74); hang(im, 256, 4, 60, '80432e', 206, 200)
    for i, (c, x, y, cl, sk) in enumerate(((npc_friend2, 4, 56, TEAL, 1), (npc_date_m, 310, 52, GREEN, 1))):
        n = Man(im, c, x, y, .88, cl, sk, tilt=4).draw(mood='laugh').hang('' if c.__name__.endswith('friend2') else 'l'); k = .84; e = (0, 3, 5, 2)[(f + i) % 4]; c = (x + 112, 86 - e); w = hold_wrist(c, -122, k, 13); limb2(im, (x + 96, 170), (x + 146, 186), w, k, cl, False, 0, (cl[0], cl[2])); hold(im, c, -90, -122, k, n.sk, lambda: mug(im, c[0], c[1] + 16, .86), 13, None, False)
    m = Man(im, npc_guest, 128, 8, 1.38, RED, tilt=-4).draw(mood='laugh' if f % 2 else None); table(im, 216); d = (0, 4, 7, 3)[f]; k = 1.34; c = (346, 92 - d); w = hold_wrist(c, -118, k, 18); limb2(im, (274, 192), (384, 244), w, k, RED, False, 0, (RED[0], RED[2])); steam(im, 346, 52 - d, f, 30); hold(im, c, -90, -118, k, m.sk, lambda: mug(im, 346, 122 - d, 1.7), 18, None, False)
    q = rot(112, 238, -6); P(im, q((-76, -30), (80, -30), (80, 34), (-76, 34)), INK); P(im, q((-80, -34), (76, -34), (76, 30), (-80, 30)), CREAM); stroke(im, q((-66, -10), (66, -10), (66, 20), (-66, 20), (-66, -10)), 'c03a5b', 3, 3); a = q((0, -2))[0]; say(im, 'ОПЛАЧЕНО', a[0], a[1], 3, 'c03a5b', True, -6); a = q((-70, -28))[0]; say(im, 'СЧЕТ', a[0], a[1], 2, '997d84', False, -6); return im


def s3b(f=0, skin=1, lady=False):
    im = new(); panels(im, 216); tank(im, 402, 84, 98, 86, f, 0, k=.74); m = Man(im, npc_guest, 214, 14, .92, RED, tilt=(5, -5, 6, -4)[f], bottom=200).draw(talk=f != 2, mood='shock' if f == 1 else None)
    for s in (-1, 1):
        k = .9; w = (273 + 88 * s, 58 + (0, 5, 0, -4)[f] * s); limb2(im, (273 + 38 * s, 128), (273 + 92 * s, 122), w, k, RED, False, 0, (RED[0], RED[2])); open_(im, place(*w, -90 + (14, -10, 20, 0)[f] * s, k, -s), m.sk, k)
    P(im, [(236, 198), (268, 198), (268, 262), (240, 262)], NAVY[2]); P(im, [(276, 198), (308, 198), (304, 262), (276, 262)], NAVY[1]); im.rect(214, 234, 118, 9, 'cd8d59')
    for i, x in enumerate((196, 268, 344, 420, 488)):
        t = Img(W, H); back(t, x, 188 + i % 2 * 8, .74, SKINS[1], BLACK); lay(im, tint(t, ('161a26', '222838', '2a191c', '402b2f')))
    sk = SKINS[int(skin)]; part(im, [(28, 104), (32, 66), (56, 44), (108, 42), (138, 64), (144, 104), (142, 132), (30, 132)], sk[2]); part(im, [(24, 102), (26, 62), (52, 34), (112, 32), (146, 60), (150, 102), (134, 82), (110, 70), (60, 72), (38, 84)], '402b2f'); part(im, [(30, 76), (52, 40), (92, 36), (62, 56)], '6a4d58')
    for s in (-1, 1):
        x = 87 + 25 * s; d = (4, 4, -3, 0)[f]; part(im, oval(x, 104, 15, 14), 'ffffff'); part(im, oval(x + d, 105, 7, 8), INK); part(im, oval(x + d - 2, 102, 2.4, 2.4, 6), 'ffffff'); stroke(im, [(x - 13, 84 - 3 * s), (x + 13, 84 + 3 * s)], '402b2f', 5, 4)
    if lady:                                               # хвост через плечо, серьги, ресницы
        part(im, [(144, 78), (158, 84), (166, 112), (162, 150), (150, 168, 1), (148, 130)], '402b2f'); stroke(im, [(152, 92), (158, 116), (155, 146)], '6a4d58', 4, 2); stroke(im, [(140, 82), (154, 78)], 'c03a5b', 6, 6); part(im, oval(27, 118, 3.4, 3.4, 8), GOLD)
        for s in (-1, 1):
            x = 87 + 25 * s; stroke(im, [(x + 11 * s, 95), (x + 19 * s, 89)], INK, 3, 2)
    for s in (-1, 1):                                      # рукава и ладони за меню
        w = (89 + 84 * s, 218); limb2(im, (89 + 60 * s, 320), (89 + 100 * s, 290), w, 1.1, HERO, False, 0, CUFF); mass(im, [(89 + a * s, b) for a, b in ((76, 222), (92, 220), (90, 196), (84, 170), (74, 160), (60, 170), (60, 220))], sk)
    P(im, [(22, 122), (156, 122), (162, 300), (16, 300)], '161a26'); P(im, [(26, 126), (152, 126), (158, 300), (20, 300)], '263b84'); P(im, [(34, 134), (144, 134), (148, 300), (30, 300)], CREAM); say(im, 'МЕНЮ', 89, 146, 5, '9e1e26', True)
    for i in range(4):
        im.rect(46, 186 + i * 18, 60 - i % 2 * 14, 4, 'c0a6ae'); im.rect(122, 186 + i * 18, 14, 4, 'debd52')
    for s in (-1, 1):
        for i in range(4):
            y = 166 + i * 12.4; x = 89 + 70 * s; digit(im, [(x + 12 * s, y + 2), (x + 3 * s, y - 1), (x - (13, 18, 16, 9)[i] * s, y + 1)], sk, 6.2, 4.8)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
