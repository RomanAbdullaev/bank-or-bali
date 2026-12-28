"""«Свидание вслепую»: билет и «ЗАНЯТО»; пара и силуэт; один зонт; ноги из окошка и Толик с мороженым."""
from shots.kino import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.eve_block import brolly
from shots.smoke import cap
from chars import npc_date_f, npc_date_m, npc_tolik


def s1(f=0, skin=1):
    im = new(); P(im, [(140, 0), (300, 0), (512, 170), (512, 90)], '222838')
    for x in (30, 260, 490):
        seat(im, x, 104, 214, 210)
    d = (0, 2, 0, -2)[f]; q = rot(270, 164, d); stroke(im, q((-44, -22), (0, -52), (44, -22)), 'debd52', 3, 3); P(im, q((-62, -24), (62, -24), (62, 24), (-62, 24)), INK); P(im, q((-65, -27), (59, -27), (59, 21), (-65, 21)), CREAM); say(im, 'ЗАНЯТО', 268, 154, 4, '9e1e26', True)
    q = rot(116, 72, -6); k = 1.5; w = (62, 162); limb2(im, (-60, 370), (14, 262), w, k, HERO, False, 0, CUFF)

    def ticket():
        z = [(-96, -52, 1), (84, -52, 1)] + [(84 + (8 if i % 2 else 0), -44 + i * 11, 1) for i in range(9)] + [(84, 54, 1), (-96, 54, 1)]; part(im, q(*[(a + 4, b + 5, h) for a, b, h in z]), INK); part(im, q(*z), CREAM); stroke(im, q((-84, -42), (74, -42)), 'c03a5b', 3, 3)
        for i, s in enumerate(('РЯД 5', 'МЕСТО 6')):
            a = q((-80, -30 + i * 30))[0]; say(im, s, a[0], a[1], 4, '263b84', False, -6)
        a = q((22, 32))[0]; say(im, '№ 6/5', a[0], a[1], 2, '997d84', False, -6)
    edge_(im, place(*w, -66, k, -1), SKINS[int(skin)], k, ticket); return im


def s2(f, who, lady=False):
    im = new('263b84'); part(im, oval(256, 40, 260, 150), '2f4a9a'); 
    for x in (56, 154, 256, 358, 456):
        im.rect(x - 1, 0, 2, 70, '263b84')
    seat(im, 150, 70, 250, 240); seat(im, 390, 70, 230, 240, ('6f55b8', '5b1018', '3a1a16', '2a191c')); c, cl = (npc_date_f, SKY) if who == 'f' else (npc_date_m, GREEN)
    t = Img(W, H); hero_back(t, 386, 44, 1.24, SKINS[1], lady, f); lay(im, tint(t, ('161a26', '222838', '2a191c', '3a1a16'))); P(im, [(256, 210), (296, 210), (302, 300), (250, 300)], WOOD[1]); P(im, [(250, 204), (302, 204), (302, 216), (250, 216)], WOOD[0])
    m = Man(im, c, 62, 14, 1.4, cl, tilt=(4, 5, 6, 5)[f]).draw(talk=f in (1, 2), blink=f == 3).hang('l'); limb2(im, (338 if lady else 328, 196), (344, 262), (296, 224), 1.24, ('2f3749', '222838', '161a26'), False)
    k = 1.36; w = (250, 214); limb2(im, (222, 190), (206, 258), w, k, cl, False, 0, (cl[0], cl[2])); rest(im, place(*w, -2, k, 1), SKINS[1], k, None, (0, 1, 2, 1)[f]); return im


def s3a(f=0, lady=False):
    im = new('222838'); city(im, 0, 0, W, 140, f, True, seed=9); P(im, [(214, 14), (512, 14), (512, 150), (214, 150)], '80432e'); P(im, [(206, 20), (512, 20), (512, 62), (206, 62)], '820f0f'); say(im, 'ДОЖДЛИВЫЙ СЕАНС', 362, 33, 3, 'fce497', True)
    for i in range(22):
        part(im, oval(212 + i * 14, (24, 58)[i % 2], 2.6, 2.6, 6), 'ffffff' if (i + f) % 3 else 'debd52')
    P(im, [(268, 76), (456, 76), (456, 150), (268, 150)], 'fce497'); im.rect(360, 76, 4, 74, '80432e'); im.rect(268, 76, 188, 5, '80432e')
    im.rect(0, 150, W, 150, '2f3749'); im.rect(0, 150, W, 3, '5b6d89'); part(im, oval(256, 222, 236, 58), '222838'); o = part(im, oval(256, 222, 228, 52), '263b84'); 
    for i in range(7):
        w = 8 + i * 7; a = 362 + (0, 4, 0, -4)[(f + i) % 4]; P(im, [(a - w, 186 + i * 11), (a + w, 186 + i * 11), (a + w, 191 + i * 11), (a - w, 191 + i * 11)], ('c03a5b', 'debd52')[i % 2], o)
    x, y = 128, 178
    def pair(t, x, y, s, ref=False):
        for d, c, sk in ((-20, HERO, 1), (20, YELL, -1)):
            for u in (-6, 6):
                P(t, [(x + d + u - 4, y - 34 * s), (x + d + u + 4, y - 34 * s), (x + d + u + 4, y), (x + d + u - 4, y)], INK)
            if lady and sk > 0:                            # хвост героини
                stroke(t, [(x + d - 8, y - 104 * s), (x + d - 17, y - 92 * s), (x + d - 16, y - 74 * s)], HAIRS[0], 8, 4)
            o = part(t, [(x + d - 18, y - 30 * s, 1), (x + d - 17, y - 72 * s), (x + d - 10, y - 88 * s), (x + d + 10, y - 88 * s), (x + d + 17, y - 72 * s), (x + d + 18, y - 30 * s, 1)], c[1]); P(t, [(x + d + 6, y - 92 * s), (x + d + 18, y - 92 * s), (x + d + 18, y - 30 * s), (x + d + 8, y - 30 * s)], c[2], o); part(t, oval(x + d, y - 100 * s, 12, 14, 14), HAIRS[0 if sk > 0 else 1])
        if ref:
            stroke(t, [(x - 34, y - 70 * s), (x, y - 46 * s), (x + 34, y - 70 * s)], 'f8a691', 4, 4)
        else:
            stroke(t, [(x, y - 76 * s), (x, y - 128 * s)], INK, 4); stroke(t, [(x - 28, y - 72), (x - 12, y - 58), (x, y - 76)], HERO[2], 8, 7)
    HAIRS = ('402b2f', '94432e'); pair(im, x, y, 1); brolly(im, x, y - 118, .98, hold=False)
    t = Img(W, H); pair(t, x + (0, 2, 0, -2)[f], y + 6, -.8, True); lay(im, tint(t, ('161a26', '222838', '456fa6', '6f82a0', '81b7e2')), o); rain(im, f, 296, 90, '8797b0')
    for i, (a, b) in enumerate(((70, 210), (300, 240), (420, 214), (210, 252))):
        r = 6 + (f + i) % 4 * 5; p = oval(a, b, r, r * .3); stroke(im, p + p[:1], '81b7e2', 1.6, 1.6)
    return im


def s3b(f=0):
    im = new('94432e')
    for i, v in enumerate(range(0, 210, 18)):
        im.rect(0, v, W, 2, '6c2418')
        for x in range(-20 + i % 2 * 22, W, 44):
            im.rect(max(0, x), v, 2, 18, '6c2418')
    im.rect(0, 206, W, 94, '222838'); im.rect(0, 206, W, 3, '415069'); P(im, [(84, 22), (228, 22), (228, 92), (84, 92)], '6f82a0'); o = P(im, [(92, 30), (220, 30), (220, 92), (92, 92)], 'fce497')
    d = (0, 9, 0, -9)[f]; part(im, [(112, 92, 1), (116, 52), (136, 38), (176, 38), (196, 52), (200, 92, 1)], '2f3749', o); P(im, [(112, 84), (200, 84), (200, 100), (112, 100)], '3a1a16')
    for s, e in ((-1, d), (1, -d)):
        x = 156 + 22 * s; k = [(x, 96), (x + 5 * s + e, 140), (x + 12 * s + e * 2, 172)]; stroke(im, k, HERO[2], 34, 24); stroke(im, [(a - 6, b) for a, b in k], HERO[1], 18, 12); a, b = k[-1]; part(im, [(a - 13, b, 1), (a + 13, b, 1), (a + 14 + 10 * (s > 0), b + 18), (a + 4, b + 25), (a - 14 - 10 * (s < 0), b + 20)], '80432e'); stroke(im, [(a - 14, b + 22), (a + 14, b + 22)], INK, 4, 4)
    im.rect(78, 92, 156, 7, 'b9c4d4'); P(im, [(76, 206), (236, 206), (226, 286), (86, 286)], '5e6c37'); P(im, [(196, 206), (236, 206), (226, 286), (190, 286)], '3c4a31'); im.rect(68, 198, 176, 11, '919445')
    for x in (104, 134, 164):
        im.rect(x, 214, 4, 66, '3c4a31')
    P(im, [(322, 0), (512, 0), (512, 300), (322, 300)], '222838'); im.rect(322, 0, 5, 300, 'cd8d59'); city(im, 327, 0, W, 130, f, seed=4)
    m = Man(im, npc_tolik, 338, 40, 1.26, BLACK, tilt=-5).draw(blink=f == 2); cap(im, m.x, m.y, m.k, m.tilt, 0, 4, 2); t = Img(W, H); k = 1.2; c = (349, 172); w = hold_wrist(c, -78, k, 5); limb2(t, (392, 206), (358, 276), w, k, BLACK, False, 0, (BLACK[0], BLACK[2]))

    def cone(im=t):
        part(im, [(330, 134, 1), (366, 134, 1), (349, 184, 1)], 'cd8d59'); stroke(im, [(336, 142), (354, 168)], 'ae6942', 2, 2); stroke(im, [(360, 142), (344, 168)], 'ae6942', 2, 2); part(im, oval(348, 124, 21, 18), 'ffffff'); part(im, oval(343, 118, 10, 8), 'ffecdb'); part(im, oval(348, 105, 6, 6), 'c03a5b')
    hold(t, c, -90, -78, k, m.sk, cone, 5); lay(im, t, {(x, y) for x in range(327, W) for y in range(H)}); return im


SHOTS = {'1': s1, '2-f': lambda f, lady=False: s2(f, 'f', lady), '2-m': lambda f, lady=False: s2(f, 'm', lady), '3a': s3a, '3b': s3b}
