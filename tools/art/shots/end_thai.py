"""Концовка «Таиланд»."""
from shots.friends import *  # noqa: F401, F403
from shots.ends import *  # noqa: F401, F403
from shots.food import dish, mash, patty
from chars import npc_match_f


def s1(f=0):
    im = new('161a26'); part(im, oval(440, 44, 20, 20), 'fce497'); part(im, oval(432, 40, 18, 18), '161a26'); palm(im, 40, 236, 1.5, '222838', f); palm(im, 486, 232, 1.2, '222838', f); P(im, [(120, 20), (400, 20), (400, 230), (120, 230)], '6f55b8'); P(im, [(366, 20), (400, 20), (400, 230), (366, 230)], '3f3170')
    for r in range(3):
        for i in range(4):
            x, y = 142 + i * 56, 92 + r * 44; P(im, [(x, y), (x + 34, y), (x + 34, y + 28), (x, y + 28)], 'fce497' if (r * 4 + i + (f == 2)) % 5 == 0 else '222838')
    P(im, [(110, 30), (410, 30), (410, 76), (110, 76)], '5b1018'); say(im, 'ALCAZAR INN', 206, 45, 3, 'fce497' if f != 3 else 'debd52', True)
    for i in range(3):
        x = 314 + i * 34
        if i == 0:
            star(im, x, 53, 14, GOLD)
        else:
            p = [(x + (14 if j % 2 == 0 else 6) * math.sin(j * math.pi / 5), 53 - (14 if j % 2 == 0 else 6) * math.cos(j * math.pi / 5)) for j in range(11)]; stroke(im, [(a + (j * 7 % 3) - 1, b + (j * 5 % 3) - 1) for j, (a, b) in enumerate(p)], 'ffffff', 2, 2)
    im.rect(0, 230, W, 70, '2f3749'); d = (0, 1, 0, 1)[f]; P(im, [(150, 168 + d), (366, 168 + d), (380, 196 + d), (380, 246 + d), (150, 246 + d)], 'debd52'); P(im, [(150, 224 + d), (380, 224 + d), (380, 246 + d), (150, 246 + d)], 'cd8d59')
    for i in range(4):
        P(im, [(162 + i * 48, 178 + d), (200 + i * 48, 178 + d), (200 + i * 48, 206 + d), (162 + i * 48, 206 + d)], '263b84')
    for x in (196, 336):
        part(im, oval(x, 248, 17, 17), INK); part(im, oval(x, 248, 7, 7), STEEL[1])
    P(im, [(384, 214), (512, 190), (512, 262), (384, 232)], '415069'); return im


def s2(f=0, skin=1):
    im = new('5b1018'); 
    for i in range(9):
        P(im, [(i * 64 - 20, 0), (i * 64 + 16, 0), (i * 64 + 6, 214), (i * 64 - 10, 214)], '820f0f')
    P(im, [(330, 0), (390, 0), (510, 214), (260, 214)], '9e1e26'); P(im, [(340, 30), (500, 30), (500, 122), (340, 122)], INK); P(im, [(346, 36), (494, 36), (494, 116), (346, 116)], '6f55b8'); say(im, 'ШОУ', 420, 46, 8, 'fce497', True); say(im, 'УНИКАЛЬНО', 420, 96, 3, 'f8a6b8', True)
    for i in range(12):
        part(im, oval(340 + i * 14.4, (30, 122)[i % 2], 4, 4, 8), 'ffffff' if (i + f) % 3 else 'debd52')
    m = Man(im, npc_match_f, 92, 6, 1.4, YELL, 3, tilt=(3, 5, 3, 1)[f]).draw(talk=f in (1, 2)); table(im, 220, VIOL + ('3f3170',)); k = 1.34; w = (142, 250); sleeve_(im, (128, 194), (96, 264), w, k, YELL); rest(im, place(*w, 4, k, -1), m.sk, k, '9e1e26'); w = aim((378, 168), -24, k, -1, (52, 4)); sleeve_(im, (230, 194), (268, 270), w, k, YELL)

    def rings():
        for i, c in enumerate(('f8a6b8', 'debd52', '8fe3a0')):
            p = oval(388 + i * 12, 184 + i * 7, 18, 13); stroke(im, p + p[:1], c, 6, 6)
    pinch_(im, place(*w, -24, k, -1), m.sk, k, rings, '9e1e26'); w = (474, 248); sleeve_(im, (640, 390), (556, 308), w, k, HERO, CUFF); open_(im, place(*w, 192, k, 1), SKINS[int(skin)], k); return im


def s3(f=0):
    im = new(); shore(im, f, y=104); im.rect(0, 196, W, 104, 'cd8d59'); im.rect(0, 196, W, 6, 'fce497'); part(im, oval(60, 180, 30, 5), 'debd52')
    P(im, [(384, 74), (392, 74), (392, 200), (384, 200)], '80432e'); P(im, [(316, 74), (478, 74), (496, 92), (478, 110), (316, 110)], CREAM); say(im, 'ПЛЯЖ 5 КМ', 398, 84, 3, '263b84', True)
    dish(im, 196, 226, 124, .3); mash(im, 160, 222, 40, 15); patty(im, 240, 224, 26, 9); part(im, oval(200, 236, 16, 5), '5e6c37'); compote(im, 360, 254, .9, f); stroke(im, [(46, 262), (60, 208)], STEEL[1], 6, 6)
    y = 190 - (0, 8, 14, 8)[f]; part(im, oval(268 + f * 8, y, 4, 3), INK); stroke(im, [(262 + f * 8, y - 5), (268 + f * 8, y), (274 + f * 8, y - 5)], 'b9c4d4', 3, 2); return im


def s4(f=0):
    im = new(); paperwall(im, ('222838', '1c2130')); win(im, 60, 26, 218, 150, f); table(im, 206); jar(im, 330, 236, 2.0, 0); y = (92, 140, 212, 218)[f]; coin(im, 330, y, 10)
    if f == 3:
        for s in (-1, 1):
            stroke(im, [(330 + 58 * s, 170), (330 + 72 * s, 160)], 'fce497', 4, 2); stroke(im, [(330 + 60 * s, 190), (330 + 76 * s, 190)], 'fce497', 4, 2)
    P(im, [(110, 196), (210, 190), (216, 214), (116, 222)], CREAM); return im


SHOTS = {'1': s1, '2': s2, '3': s3, '4': s4}
