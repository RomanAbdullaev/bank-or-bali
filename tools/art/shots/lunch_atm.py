"""«Голодный банкомат»: лицо из огоньков и щели; «было вкусно»; паутина на трубке; фонарик Толика; фонтан купюр; сытый прищур."""
from shots.street import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.common import note
from shots.smoke import cap
from chars import npc_tolik


def brick(im, c=('2f3749', '222838')):
    im.rect(0, 0, W, H, c[0])
    for i, v in enumerate(range(0, H, 20)):
        im.rect(0, v, W, 2, c[1])
        for x in range(-20 + i % 2 * 26, W, 52):
            im.rect(max(0, x), v, 2, 20, c[1])


def s1(f=0):
    im = new(); brick(im); atm(im, 176, 14, 1.06, f); rain(im, f, 250, 50, x1=160); rain(im, f, 250, 50, x0=350); return im


def s2(f=0):
    im = new(STEEL[2]); im.rect(0, 0, W, 6, STEEL[0]); P(im, [(36, 14), (476, 14), (476, 108), (36, 108)], INK); P(im, [(44, 22), (468, 22), (468, 100), (44, 100)], '222838'); say(im, 'СПАСИБО,', 256, 30, 6, '8fe3a0', True); say(im, 'БЫЛО ВКУСНО', 256, 68, 5, '8fe3a0', True)
    for x in (84, 428):
        part(im, oval(x, 168, 42, 38), INK); o = part(im, oval(x, 168, 36, 32), '8fe3a0'); part(im, oval(x + 4, 174, 15, 14), INK, o); part(im, oval(x - 12, 156, 9, 7), 'ffffff', o)
        if f == 2:
            part(im, oval(x, 168, 36, 32), STEEL[1]); stroke(im, [(x - 32, 168), (x, 180), (x + 32, 168)], INK, 6)
    P(im, [(142, 142), (370, 142), (370, 200), (142, 200)], INK); P(im, [(150, 154), (362, 154), (362, 182), (150, 182)], '3a1a16')
    d = (0, 8, 20, 8)[f]; part(im, [(200 + d, 180), (214 + d, 174), (250 + d, 174), (264 + d, 180), (260 + d, 206), (232 + d, 216), (204 + d, 206)], 'c03a5b'); stroke(im, [(232 + d, 180), (232 + d, 204)], '9e1e26', 3); im.rect(130, 226, 252, 4, STEEL[3]); return im


def s3a(f=0, skin=1, lady=False):
    im = new(); sk = SKINS[int(skin)]; P(im, [(0, 0), (250, 0), (290, 300), (0, 300)], '81b7e2'); P(im, [(250, 0), (512, 0), (512, 300), (290, 300)], '263b84'); part(im, oval(74, 54, 32, 32), 'fce497'); part(im, oval(440, 52, 26, 26), CREAM); part(im, oval(428, 46, 24, 23), '263b84')
    for i, (x, y) in enumerate(((330, 30), (380, 74), (488, 96), (344, 120), (404, 20))):
        glint(im, x, y, 2 + (f + i) % 3)
    for x, h, c in ((0, 90, '5b6d89'), (60, 130, '6f82a0'), (118, 80, '5b6d89'), (340, 120, '161a26'), (398, 84, '222838'), (452, 134, '161a26')):
        P(im, [(x, 254 - h), (x + 56, 254 - h), (x + 56, 300), (x, 300)], c)
        for i in range(8):
            im.rect(x + 10 + i % 2 * 24, 264 - h + i // 2 * 24, 10, 12, ('8797b0' if x < 200 else 'debd52' if (i + x) % 3 else '2f3749'))
    hero_back(im, 236, 40, 1.32, sk, lady, f); k = 1.25; h = (293, 88); w = hold_wrist(h, -124, k, 9); sleeve_(im, (300, 196), (376, 226), w, k, HERO, CUFF); q = rot(290, 84, 14); hold(im, h, -76, -124, k, sk, lambda: part(im, q((-9, -40, 1), (12, -40, 1), (14, 44, 1), (-7, 44, 1)), '9e1e26'), 9, None, False)
    c = (128, 88)                                          # паутина
    for i in range(8):
        a = i * math.tau / 8; stroke(im, [c, (c[0] + 84 * math.cos(a), c[1] + 74 * math.sin(a))], 'ffffff', 1.4)
    for r in (.35, .65, .95):
        p = [(c[0] + 84 * r * math.cos(i * math.tau / 8) , c[1] + 74 * r * math.sin(i * math.tau / 8)) + (1,) for i in range(9)]; stroke(im, p, 'ffffff', 1.4)
    for a, b in (((200, 76), (214, 70)), ((290, 150), (380, 210)), ((200, 160), (120, 226)), ((300, 70), (360, 40))):
        stroke(im, [a, b], 'ffffff', 1.4)
    y = 124 + (0, 6, 12, 6)[f]; stroke(im, [(150, 88), (150, y)], 'ffffff', 1.4); part(im, oval(150, y + 5, 7, 8, 10), INK)
    for s in (-1, 1):
        for i in range(3):
            stroke(im, [(150, y + 2 + i * 3), (150 + 12 * s, y - 4 + i * 6), (150 + 16 * s, y + 4 + i * 6)], INK, 2, 1)
    return im


def s3b(f=0):
    im = new(); brick(im); atm(im, 24, 20, .98, 0, 'open', card=False); d = f * 5
    P(im, [(336, 198), (170, 40), (170, 226)], 'fce497'); q = rot(178 + d, 148 - d, -18); P(im, q((-36, -22), (36, -22), (36, 22), (-36, 22)), 'c03a5b'); P(im, q((-26, -8), (-12, -8), (-12, 3), (-26, 3)), GOLD); stroke(im, q((-26, 12), (20, 12)), 'ffc6b5', 3)
    for i in range(3):
        stroke(im, [(108 + i * 5, 138 + i * 9), (134 + d, 134 + i * 9 - d)], 'ffffff', 3, 1)
    m = Man(im, npc_tolik, 334, 20 + (0, 3, 0, 3)[f], 1.36, BLACK, tilt=-8).draw(mood='duty', talk=f != 0, badge=False); cap(im, m.x, m.y, m.k, m.tilt, 0, 4, -4)
    k = 1.36; h = (396, 200); w = hold_wrist(h, -122, k, 9); sleeve_(im, (468, 192), (478, 290), w, k, BLACK)

    def torch():
        P(im, [(354, 184), (446, 196), (443, 218), (358, 211)], INK); P(im, [(357, 187), (442, 198), (440, 215), (361, 208)], STEEL[2]); stroke(im, [(362, 191), (440, 201)], STEEL[0], 3); part(im, [(338, 182, 1), (358, 178, 1), (362, 216, 1), (344, 212, 1)], STEEL[1]); part(im, oval(340, 198, 7, 16, 12), 'ffffff')
    hold(im, h, 187, -122, k, m.sk, torch, 9)
    return im


def s3c(f=0):
    im = new(); brick(im); atm(im, 178, 24, 1.02, f, 'sorry', 'ПРОСТИ')
    for i in range(12):
        s = -1 if i % 2 else 1; t = (i * .37 + f * .06) % 1; x = 254 + s * (78 + t * 160); y = 150 - 190 * t * (1.25 - t) + i % 3 * 16; q = rot(x, y, (i * 47 + f * 20) % 90 - 45); note(im, q((-28, -13), (28, -13), (28, 13), (-28, 13)))
    return im


def s3d(f=0):
    im = new('161a26'); brick(im, ('161a26', '222838')); atm(im, 176, 14, 1.06, 1, 'sly', 'ЗЗЗ', True, False)
    for i in range(3):
        t = (f + i) % 4; say(im, 'УР', 366 + i * 40, 130 - i * 34 - t * 3, 3 + i, ('5e6c37', '919445', '8fe3a0')[i])
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c, '3d': s3d}
