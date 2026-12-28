"""Концовка «Сотрудник месяца». Фото на доске почёта снято со спины: другого у банка нет."""
from shots.ends import *  # noqa: F401, F403
from chars import palych_v, granny, npc_fil, npc_date_f, npc_friend, npc_friend2, valya


def s1(f=0, skin=1):
    im = new('c0a6ae'); im.rect(0, 210, W, 90, '80432e'); im.rect(0, 210, W, 5, 'b86640'); P(im, [(30, 8), (330, 8), (330, 226), (30, 226)], '6c2418'); P(im, [(40, 18), (320, 18), (320, 216), (40, 216)], '9e1e26'); say(im, 'ДОСКА ПОЧЕТА', 180, 32, 4, 'fce497', True)
    P(im, [(106, 56), (254, 56), (254, 206), (106, 206)], GOLD); o = P(im, [(114, 64), (246, 64), (246, 198), (114, 198)], 'b9d9f0'); t = Img(W, H); back(t, 180, 78, 1.0, SKINS[int(skin)]); lay(im, t, o)
    if f == 2:
        P(im, [(130, 64), (160, 64), (124, 198), (114, 198), (114, 130)], 'ffffff', o)
    star(im, 74, 110, 20, GOLD); star(im, 286, 110, 20, GOLD); q = rot(420, 116, 5); P(im, q((-64, -74), (68, -74), (68, 80), (-64, 80)), INK); P(im, q((-68, -78), (64, -78), (64, 76), (-68, 76)), 'ffffff'); a = q((-2, -62))[0]; say(im, 'ОТДЕЛ', a[0], a[1], 4, '9e1e26', True, 5); a = q((-2, -32))[0]; say(im, 'ЗАКРЫТ', a[0], a[1], 4, '9e1e26', True, 5)
    for i in range(5):
        stroke(im, q((-52, 4 + i * 13), (48 - i * 9 % 25, 4 + i * 13)), 'c0a6ae', 3, 3)
    a = q((0, -72))[0]; part(im, oval(a[0], a[1], 6, 6), 'c03a5b'); return im


def s2(f=0, skin=1):
    im = new(); office(im); win(im, 20, 20, 108, 116, f); m = Man(im, palych_v, 120, 4, 1.42, BLACK, tilt=-4).draw(talk=f in (1, 2), blink=f == 3); table(im, 222); d = (0, -5, 0, 5)[f]; m.arm(-1, (108, 260), (152, 242), 'flat', 2)
    reach(im, (560, 296), (410, 206 + d), 1.42, SKINS[int(skin)], 'grip', deg=190, up=-1); m.arm(1, (338, 262), (346, 208 + d), 'grip', 4)
    chef(im, 392, 30, 96, 66); say(im, 'ПЛАН', 440, 42, 4, '9e1e26', True); im.rect(404, 74, 72, 4, 'c0a6ae'); return im


def s3(f=0):
    im = new('d6c0c7'); im.rect(0, 0, W, 40, '5e6c37'); say(im, 'ОКНО 3', 256, 10, 4, 'ffecdb', True); u = [(0, -3, 0, 2)[(f + i) % 4] for i in range(3)]; Man(im, npc_date_f, 344, 66 + u[2], 1.06, SKY, tilt=-4).draw(blink=f == 1); Man(im, npc_fil, 26, 58 + u[1], 1.1, YELL, tilt=4).draw(); g = Man(im, granny, 170, 44 + u[0], 1.36, RED, tilt=-3).draw(props=False, talk=f in (1, 2)); im.rect(0, 218, W, 82, '94432e'); im.rect(0, 218, W, 6, 'cd8d59'); g.arm(-1, (184, 262), (210, 238), 'flat', 2); g.arm(1, (352, 262), (320, 234), 'flat', 182, -1); bill(im, 262, 240, -8, 1.3)
    for x in (0, 502):
        im.rect(x, 0, 10, 220, '3c4a31')
    return im


def warm(f=0, skin=1):
    im = new('d6c0c7'); im.rect(0, 0, W, 92, 'c0a6ae'); hang(im, 256, 14, 60, 'eee2e6', 210, 150); v = Man(im, valya, 206, 40, .92, GREY, tilt=3).draw(talk=f == 1); a = Man(im, npc_friend, 6, 30, 1.24, BLUE, tilt=5).draw(mood='laugh' if f % 2 else None); b = Man(im, npc_friend2, 346, 32, 1.22, ('81b7e2', '3d9a9a', '456fa6', '263b84'), tilt=-5).draw(mood='laugh'); table(im, 214, STEEL + ('222838',))
    d = (0, 3, 5, 3)[f]; mug(im, 216, 252 - d, 2.1); star(im, 214, 216 - d, 15, 'c03a5b'); a.arm(1, (196, 268), (172, 232 - d), 'grip', -8); a.arm(-1, (12, 258), (52, 242), 'flat', 2); b.arm(-1, (372, 222), (352, 140), 'grip', -112); P(im, [(318, 74), (348, 86), (354, 124), (338, 120)], 'c03a5b'); P(im, [(318, 74), (348, 86), (346, 92), (314, 82)], 'debd52'); confetti(im, f, 70, 230); return im


def sad(f=0, skin=1):
    im = new(); im.rect(0, 0, W, 214, '5b6d89')
    for x in range(0, W, 74):
        im.rect(x, 0, 3, 214, '415069')
    win(im, 24, 18, 140, 118, f); P(im, [(196, 22), (350, 22), (350, 132), (196, 132)], '80432e'); P(im, [(204, 30), (342, 30), (342, 124), (204, 124)], CREAM); say(im, 'ДИПЛОМ', 273, 42, 4, '9e1e26', True); star(im, 273, 88, 16, GOLD); stroke(im, [(222, 112), (324, 112)], 'c0a6ae', 3); table(im, 206); mug(im, 224, 252, 2.2); star(im, 222, 214, 15, 'c03a5b'); steam(im, 224, 172, f, 30)
    P(im, [(330, 236), (440, 230), (446, 252), (332, 260)], 'ffffff'); say(im, 'СНОВА?', 388, 238, 3, '456fa6', True, -3); cactus(im, 476, 236, .9); jar(im, 92, 246, 1.1, .1); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'warm': warm, 'sad': sad}
