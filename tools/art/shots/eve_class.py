"""«Одноклассник Влад»: через мокрое окно; салфетка и дрон; башня чашек; очки во весь экран."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.lunch_desk import shaw
from shots.lunch_phone import clock
from chars import npc_classmate


def drone(im, x, y, k=1.0, f=0, bag=True):
    q = rot(x, y, (0, 3, 0, -3)[f], k)
    for s in (-1, 1):
        stroke(im, q((0, 0), (40 * s, -8)), STEEL[3], 5 * k); w = (26, 14, 26, 8)[f]; stroke(im, q((40 * s - w, -15), (40 * s + w, -15)), 'b9c4d4', 3 * k, 2 * k); im.rect(*q((40 * s, -14))[0], 3, 6 * k, INK)
    part(im, q((-20, -8), (-12, -14), (12, -14), (20, -8), (16, 8), (-16, 8)), STEEL[1]); part(im, q((4, -14), (12, -14), (20, -8), (16, 8), (6, 8)), STEEL[2]); part(im, oval(*q((-4, -2))[0], 5 * k, 5 * k), '9e1e26'); part(im, oval(*q((-5, -3))[0], 2 * k, 2 * k, 6), 'ffc6b5')
    if bag:
        stroke(im, q((-10, 8), (0, 20), (10, 8)), INK, 2, 2); P(im, q((-15, 20), (15, 20), (13, 48), (-13, 48)), 'cd8d59'); P(im, q((5, 20), (15, 20), (13, 48), (5, 48)), 'ae6942')


def s1(f=0, lady=False):
    im = new(); panels(im, 214, ('80432e', '6c2418')); hang(im, 256, 20, 70, '94432e', 214, 170); m = Man(im, npc_classmate, 172, 18, 1.32, WHITE, tilt=(0, 4, 0, -4)[f]).draw(talk=f in (1, 3)); 
    for s in (-1, 1):
        k = 1.28; w = (256 + 120 * s + (0, 6, 0, -6)[f], 116); limb2(im, (256 + 58 * s, 184), (256 + 134 * s, 204), w, k, WHITE, False, 0, (WHITE[0], WHITE[2])); open_(im, place(*w, -90 + (6, -8, 6, 18)[f] * s, k, -s), m.sk, k)
    table(im, 214); cupc(im, 82, 246, .9, f=f)
    # отражение героя и капли на стекле
    t = Img(W, H); hero_back(t, 446, 96, 1.2, SKINS[1], lady, f, False); g = {(x, y) for (x, y) in ((x, y) for x in range(W) for y in range(H)) if (x + y) % 3 == 0}; lay(im, tint(t, ('415069', '5b6d89', '5b6d89', '6f82a0')), {(x, y) for x in range(W) for y in range(H) if y % 3 != 0})
    for i in range(34):
        x, y = (i * 83) % W, (i * 47 + f * (3 + i % 3)) % 240; part(im, [(x, y - 7), (x + 3, y), (x, y + 4), (x - 3, y)], 'b9d9f0' if i % 3 else '81b7e2'); stroke(im, [(x, y - 7), (x, y - 20 - i % 4 * 6)], '6f82a0', 1.4, 1)
    for x in (0, 504):
        im.rect(x, 0, 8, H, '161a26')
    im.rect(0, 0, W, 6, '161a26'); return im


def s2(f=0):
    im = new(); panels(im, 210); m = Man(im, npc_classmate, 300, 14, 1.42, WHITE, tilt=-5, mirror=True).draw(talk=f in (1, 2)); table(im, 214)
    q = rot(142, 116, -3); P(im, q((-128, -74), (136, -74), (136, 82), (-128, 82)), INK); P(im, q((-132, -78), (132, -78), (132, 78), (-132, 78)), 'ffffff'); stroke(im, q((-124, -70, 1), (124, -70, 1), (124, 70, 1), (-124, 70, 1), (-124, -70, 1)), 'd6c0c7', 1.4, 1.4)
    def w_(s, u, v, k, c):
        a = q((u, v))[0]; say(im, s, a[0], a[1], k, c, True, -3)
    w_('ИИ', -92, -46, 6, '456fa6'); w_('ШАУРМА', 42, -48, 4, '9e1e26'); w_('ДРОН', -72, 26, 5, '456fa6'); w_('$', 70, 6, 9, '5e6c37')
    for a, b in (((-66, -32), (-26, -32)), ((40, -12), (-54, 16)), ((-22, 40), (44, 40))):
        stroke(im, q(a, b), INK, 3, 3); d = math.atan2(b[1] - a[1], b[0] - a[0])
        for e in (2.6, -2.6):
            stroke(im, q(b, (b[0] + 12 * math.cos(d + e), b[1] + 12 * math.sin(d + e))), INK, 3, 3)
    drone(im, 244, 30 + (0, 4, 7, 3)[f], .8, f); k = 1.36; g = 200; u = place(0, 0, g, k, 1)((56, 5))[0]; w = (240 - u[0], 146 - u[1] + (0, 2, 4, 2)[f]); limb2(im, (346, 192), (318, 262), w, k, WHITE, False, 0, (WHITE[0], WHITE[2])); point2(im, place(*w, g, k, 1), m.sk, k); return im


def s3a(f=0, lady=False):
    im = new(); panels(im, 196); night(im, 178, 14, 278, 84, f); 
    clock(im, 336, 50, 34, 9 + f * .3, f * 5); im.rect(0, 196, W, 104, '94432e'); im.rect(0, 196, W, 5, 'cd8d59')
    for i in range(7):
        y = 246 - i * 26; d = (0, 2, -2, 3, -1, 2, 0)[i] + (0, 1, 0, -1)[f] * i * .4; x = 452 + d; part(im, [(x - 22, y - 24, 1), (x + 22, y - 24, 1), (x + 17, y - 4), (x + 8, y), (x - 8, y), (x - 17, y - 4)], 'ffffff'); part(im, [(x + 6, y - 24), (x + 22, y - 24), (x + 17, y - 4), (x + 8, y)], 'd6c0c7'); stroke(im, [(x + 20, y - 19), (x + 31, y - 17), (x + 28, y - 8), (x + 17, y - 7)], 'd6c0c7', 4, 3); im.rect(x - 22, y - 25, 44, 2, 'c0a6ae')
    for x, y, d in ((212, 222, -8), (272, 236, 5), (344, 228, -4), (386, 244, 7), (300, 210, 3)):
        paper(im, x, y, 74, 40, d, 0, 'ffffff'); q = rot(x, y, d); stroke(im, q((-28, -6), (-4, -6)), '456fa6', 4, 4); stroke(im, q((2, -6), (16, -4)), INK, 2, 2); stroke(im, q((-20, 8), (24, 7)), '9e1e26', 4, 4)
    t = Img(W, H); shaw(t, 292, 190, .84, -6); lay(im, t); drone(im, 338, 158, .8, 0, False); t = Img(W, H); hero_back(t, 98, 72, 1.2, SKINS[1], lady, f); w = (152, 172); limb2(t, (148, 212), (206, 262), w, 1.2, HERO, False, 0, CUFF); rest(t, place(*w, -112, 1.2, 1), SKINS[1], 1.2, None, 0, 10); lay(im, tint(t, ('161a26', '222838', '2a191c', '402b2f', '415069'))); return im


def s3b(f=0):
    im = new('f8a691'); P(im, [(0, 0), (W, 0), (W, 26), (0, 26)], '94432e'); 
    for s in (-1, 1):
        stroke(im, [(256 + 60 * s, 26), (256 + 140 * s, 14), (256 + 236 * s, 30)], '6c2418', 16, 9)
    part(im, [(236, 90), (276, 90), (290, 180), (312, 226), (290, 250), (222, 250), (200, 226), (222, 180)], 'ffc6b5'); part(im, [(268, 90), (276, 90), (290, 180), (312, 226), (290, 250), (268, 250), (282, 220)], 'd78579'); part(im, oval(236, 242, 12, 6), '94432e'); part(im, oval(278, 242, 12, 6), '94432e')
    A = [(8, 56, 1), (232, 56, 1), (232, 110), (212, 166), (164, 196), (76, 192), (26, 160), (8, 110)]; B = [(W - x, y) + tuple(h) for x, y, *h in A]
    for e in (A, B):
        c = sum(p[0] for p in e) / 8; part(im, [(c + (p[0] - c) * 1.06, 122 + (p[1] - 122) * 1.1) + tuple(p[2:]) for p in e], '161a26')
    P(im, [(226, 56), (286, 56), (286, 76), (226, 76)], '161a26'); a = mask(im, A); b = mask(im, B); t = Img(W, H); bali(t, 0, 40, 240, 200, f); lay(im, t, a); part(im, B, '222838', b); t = Img(W, H); part(t, oval(390, 130, 86, 74), '2f3749'); jar(t, 390, 188, 1.18, .12); lay(im, t, b)
    x = -40 + f * 70
    for u, m in ((0, a), (268, b)):
        part(im, [(x + u + 30, 40, 1), (x + u + 52, 40, 1), (x + u + 6, 200, 1), (x + u - 16, 200, 1)], 'd6e4ee', m)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
