"""Концовка «Сотрудник месяца». Фото на доске почёта снято со спины: другого у банка нет."""
from shots.friends import *  # noqa: F401, F403
from shots.ends import *  # noqa: F401, F403
from chars import palych_v, granny, npc_fil, npc_date_f, valya


def clasp(im, v, w, k, a, b):
    """Рукопожатие: ближняя к нам кисть Палыча — тылом, ладонь героя за ней, его пальцы огибают её снизу, большие — сверху крест-накрест."""
    p = place(*v, -4, k, -1); q = place(*w, 184, k, 1)
    mass(im, q((-4, 6.5), (7, 10), (20, 11), (34, 9), (44, 2), (42, -9), (24, -12), (9, -9.5), (-4, -6.5)), b, q((2, 5), (14, 8), (28, 8), (24, 2), (8, 1)), q((-4, -4), (9, -6), (26, -8), (24, -12), (9, -9.5), (-4, -6.5)))
    digit(im, [z[:2] for z in p((9, 6), (22, 13), (36, 12))], a, 4.8 * k, 3.6 * k)
    fan(im, p, a, k, (((22, -7), (31, -10), (39, -14)), ((23, -3.5), (35, -6), (45, -10)), ((23, 1), (37, -1), (48, -5)), ((22, 5), (36, 4), (46, 1))))   # пальцы Палыча лежат на чужой ладони
    mass(im, p(*PALM), a, p((2, 5), (12, 7), (22, 5), (20, 0), (6, 0)), ())
    for i in range(4):                                     # кончики пальцев героя из-под ладони
        digit(im, [z[:2] for z in p((20 - i * 6.4, -13.5), (19.4 - i * 6.4, -8.5), (18.6 - i * 6.4, -4.5 + i * .5))], b, 3.7 * k, 3 * k)
    digit(im, [z[:2] for z in q((10, 7), (26, 14), (42, 10))], b, 4.8 * k, 3.6 * k)


def s1(f=0, skin=1, lady=False):
    im = new('c0a6ae'); im.rect(0, 210, W, 90, '80432e'); im.rect(0, 210, W, 5, 'b86640'); P(im, [(30, 8), (330, 8), (330, 226), (30, 226)], '6c2418'); P(im, [(40, 18), (320, 18), (320, 216), (40, 216)], '9e1e26'); say(im, 'ДОСКА ПОЧЕТА', 180, 32, 4, 'fce497', True)
    P(im, [(106, 56), (254, 56), (254, 206), (106, 206)], GOLD); o = P(im, [(114, 64), (246, 64), (246, 198), (114, 198)], 'b9d9f0'); t = Img(W, H); hero_back(t, 180, 78, 1.0, SKINS[int(skin)], lady, 0); lay(im, t, o)
    if f == 2:
        P(im, [(130, 64), (160, 64), (124, 198), (114, 198), (114, 130)], 'ffffff', o)
    star(im, 74, 110, 20, GOLD); star(im, 286, 110, 20, GOLD); q = rot(420, 116, 5); P(im, q((-64, -74), (68, -74), (68, 80), (-64, 80)), INK); P(im, q((-68, -78), (64, -78), (64, 76), (-68, 76)), 'ffffff'); a = q((-2, -62))[0]; say(im, 'ОТДЕЛ', a[0], a[1], 4, '9e1e26', True, 5); a = q((-2, -32))[0]; say(im, 'ЗАКРЫТ', a[0], a[1], 4, '9e1e26', True, 5)
    for i in range(5):
        stroke(im, q((-52, 4 + i * 13), (48 - i * 9 % 25, 4 + i * 13)), 'c0a6ae', 3, 3)
    a = q((0, -72))[0]; part(im, oval(a[0], a[1], 6, 6), 'c03a5b'); return im


def s2(f=0, skin=1):
    im = new(); office(im); win(im, 20, 20, 108, 116, f); m = Man(im, palych_v, 120, 4, 1.42, BLACK, tilt=-4).draw(talk=f in (1, 2), blink=f == 3); k = 1.36; arm_(m, 1, (304, 262), (290, 340)); table(im, 222); d = (0, -4, 0, 4)[f]; sk = SKINS[int(skin)]; w = (414, 214 + d); sleeve_(im, (610, 350), (510, 262), w, k, HERO, CUFF); v = (304, 220 + d); arm_(m, -1, (172, 266), v, k, ('ffffff', 'd6c0c7')); clasp(im, v, w, k, m.sk, sk)
    chef(im, 392, 30, 96, 66); say(im, 'ПЛАН', 440, 42, 4, '9e1e26', True); im.rect(404, 74, 72, 4, 'c0a6ae'); return im


def s3(f=0):
    im = new('d6c0c7'); im.rect(0, 0, W, 40, '5e6c37'); say(im, 'ОКНО 3', 256, 10, 4, 'ffecdb', True); u = [(0, -3, 0, 2)[(f + i) % 4] for i in range(3)]; Man(im, npc_date_f, 344, 66 + u[2], 1.06, SKY, tilt=-4).draw(blink=f == 1).hang('lr'); Man(im, npc_fil, 26, 58 + u[1], 1.1, YELL, tilt=4).draw().hang('lr'); g = Man(im, granny, 170, 44 + u[0], 1.36, RED, tilt=-3).draw(props=False, talk=f in (1, 2)); im.rect(0, 218, W, 82, '94432e'); im.rect(0, 218, W, 6, 'cd8d59'); k = 1.3; Q = []
    for s in (-1, 1):
        w = (260 + 72 * s, 250); sleeve_(im, (257 + 52 * s, 196), (257 + 96 * s, 266), w, k, RED); q = place(*w, 190 if s > 0 else -10, k, s); edge_back(im, q, g.sk, k); Q.append(q)
    bill(im, 260, 244, (-4, -2, 0, -2)[f], 2.1)
    for q in Q:
        edge_thumb(im, q, g.sk, k)
    for x in (0, 502):
        im.rect(x, 0, 10, 220, '3c4a31')
    return im


def warm(f=0, skin=1):
    im = new('d6c0c7'); im.rect(0, 0, W, 92, 'c0a6ae'); hang(im, 256, 14, 60, 'eee2e6', 210, 150); v = Man(im, valya, 206, 40, .92, GREY, tilt=3).draw(talk=f == 1).hang('lr'); a = gosha(im, 6, 30, 1.24, tilt=5).head(mood='laugh' if f % 2 else None); b = lena(im, 346, 32, 1.22, 'r', tilt=-5).head(mood='laugh'); table(im, 214, STEEL + ('222838',))
    d = (0, 3, 5, 3)[f]; mug(im, 216, 252 - d, 2.1); k = 1.2; w = (54, 250); garm(a, -1, (14, 264), w); rest(im, place(*w, 4, k, -1), a.sk, k); w = (152, 240 - d); garm(a, 1, (150, 274), w); rest(im, place(*w, -10, k, -1), a.sk, k, a=2); star(im, 226, 216 - d, 13, 'c03a5b')

    def pop():                                             # хлопушка в кулаке
        P(im, [(290, 62), (328, 50), (338, 138), (328, 141)], 'c03a5b'); P(im, [(314, 54), (328, 50), (338, 138), (334, 139)], '9e1e26'); P(im, [(290, 62), (328, 50), (329, 58), (292, 70)], GOLD); stroke(im, [(333, 140), (335, 152), (331, 160)], 'ffffff', 2, 2)
    c = (328, 114); w = hold_wrist(c, 206, k, 7); larm(b, -1, (392, 226), w); hold(im, c, -106, 206, k, b.sk, pop, 7, 'c03a5b'); confetti(im, f, 70, 230); return im


def sad(f=0, skin=1):
    im = new(); im.rect(0, 0, W, 214, '5b6d89')
    for x in range(0, W, 74):
        im.rect(x, 0, 3, 214, '415069')
    win(im, 24, 18, 140, 118, f); P(im, [(196, 22), (350, 22), (350, 132), (196, 132)], '80432e'); P(im, [(204, 30), (342, 30), (342, 124), (204, 124)], CREAM); say(im, 'ДИПЛОМ', 273, 42, 4, '9e1e26', True); star(im, 273, 88, 16, GOLD); stroke(im, [(222, 112), (324, 112)], 'c0a6ae', 3); table(im, 206); mug(im, 224, 252, 2.2); star(im, 222, 214, 15, 'c03a5b'); steam(im, 224, 172, f, 30)
    P(im, [(330, 236), (440, 230), (446, 252), (332, 260)], 'ffffff'); say(im, 'СНОВА?', 388, 238, 3, '456fa6', True, -3); cactus(im, 476, 236, .9); jar(im, 92, 246, 1.1, .1); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'warm': warm, 'sad': sad}
