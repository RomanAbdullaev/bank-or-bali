"""«Сообщество»: Лена чертит пирамиду; подписывает; зовёт вложиться; клетка «ТЫ» в самом низу; стирает доску."""
from shots.friends import *  # noqa: F401, F403


def s1(f=0):
    im = new(); room(im, 222); garland(im, f, ((0, 10), (140, 26), (300, 12), (512, 22))); board(im, 196, 44, 478, 212)
    for x in (222, 452):
        stroke(im, [(x, 220), (x + (12 if x > 300 else -12), 290)], STEEL[2], 7, 7)
    t = pyramid(im, 356, 58, 210, 136, 4, t=5, part_=(4.2, 4.38, 4.56, 4.72)[f] / 5); l = lena(im, 40, 26, 1.24, 'l', tilt=4); l.head(mood='smirk')
    q = axis(0, 0, -8, 1.24, 1)((33, -44))[0]; w = (t[0] - q[0], t[1] - q[1]); bare(l, 1, ((l.x + 128 + w[0]) / 2 + 2, max(w[1] + 34, 222)), w, 'grip', -8); marker(im, w, -8, 1.24); 
    t = Img(W, H); back(t, 452, 176, 1.0, SKINS[1]); lay(im, tint(t, ('161a26', '222838', '2a191c', '402b2f', '415069'))); return im


def s2(f=0):
    im = new(); room(im, W); board(im, 20, 10, 492, 256); say(im, 'ФИНАНСОВАЯ', 256, 26, 6, '263b84', True); say(im, 'СТАБИЛЬНОСТЬ', 256, 64, 5, '263b84', True); pyramid(im, 176, 132, 220, 104, 4, t=5)
    x = 96 + (120, 190, 260, 320)[f]; stroke(im, [(96, 102), (x, 100)], '9e1e26', 5, 5); k = 1.5; q = axis(0, 0, 222, k, -1)((34, -46))[0]; w = (x - q[0], 101 - q[1]); limb(im, (560, 330), (max(w[0] + 60, 470), 262), w, k, TEAL, SKINS[1], 'grip', 222, -1, 'c03a5b', size=.8, bare=True); marker(im, w, 222, k, -1); return im


def s3(f=0):
    im = new(); room(im, 230); board(im, 286, 26, 490, 190); pyramid(im, 388, 62, 150, 112, 4, t=4); say(im, 'СТАБИЛЬНОСТЬ', 388, 38, 2, '263b84', True); part(im, oval(170, 100, 150, 110), '94432e'); l = lena(im, 84, 6, 1.52, '', tilt=-3); l.head(talk=f in (1, 2), mood=None)
    for u in (54, 77):
        a = l.pt(u, 49); glint(im, int(a[0]) + 5, int(a[1]) - 4, (3, 5, 6, 4)[f], 'ffffff')
    im.rect(0, 258, W, 42, '94432e'); im.rect(0, 258, W, 3, 'cd8d59'); bare(l, -1, (92, 270), (160, 244), 'flat', -2); d = (0, 5, 8, 4)[f]; bare(l, 1, (296, 262), (330 + d, 212), 'cup', -12); return im


def s4a(f=0):
    im = new(); room(im, W); o = board(im, 16, 6, 496, 262); x, y, w, h = 226, 34, 400, 214; pyramid(im, x, y, w, h, 4, t=5); 
    # на вершине — человечек с чемоданом
    part(im, oval(x, 14, 7, 7), INK); P(im, [(x - 9, 22), (x + 9, 22), (x + 6, 40), (x - 6, 40)], INK); P(im, [(x + 11, 30), (x + 27, 30), (x + 27, 42), (x + 11, 42)], 'cd8d59'); stroke(im, [(x + 15, 30), (x + 15, 26), (x + 23, 26), (x + 23, 30)], INK, 2, 2)
    say(im, 'ШЕФ', x, 66, 3, '263b84', True); say(im, 'ЛЕНА', x, 114, 4, '263b84', True); say(im, 'ГОША', x, 166, 4, '263b84', True)
    for i in range(1, 5):
        a = x - w / 2 + i * w / 5; stroke(im, [(a, y + h * .75), (a, y + h)], '9e1e26', 4, 4)
    a = x - w * .2; c = P(im, [(a - 36, y + h * .75 + 6), (a + 36, y + h * .75 + 6), (a + 36, y + h - 6), (a - 36, y + h - 6)], 'fce497' if f % 2 == 0 else 'debd52'); say(im, 'ТЫ', a, y + h - 38, 5, '9e1e26', True)
    v = -f * 5; n = [(338, 112 + v), (420, 98 + v), (428, 142 + v), (346, 156 + v)]; w0 = (452, 178 + v); limb(im, (560, 330), (520, 262), w0, 1.45, TEAL, SKINS[1], 'flat', 214, -1, 'c03a5b', size=.8, bare=True); note(im, n); q = axis(w0[0], w0[1], 214, 1.45, -1); finger(im, *q((10, 9), (24, 10), (40, 4)), 14, SKINS[1], 'c03a5b'); return im


def s4b(f=0, skin=1):
    im = new(); room(im, 226); board(im, 176, 22, 486, 200); pyramid(im, 320, 40, 220, 146, 4, t=5); d = (0, 22, 40, 20)[f]
    part(im, [(286, 28), (410, 30), (424, 90), (396, 150), (300, 132), (270, 80)], 'eee2e6'); part(im, [(300, 40), (396, 42), (404, 96), (320, 118), (286, 80)], 'ffffff')
    l = lena(im, 354, 40, 1.3, 'r', tilt=-5, mirror=True); l.head(mood='angry', talk=f in (1, 2)); w = (346 - d * .5, 150 + d * .2); q = axis(w[0], w[1], 200, 1.3, -1); P(im, q((26, -24), (52, -24), (52, 22), (26, 22)), 'debd52'); P(im, q((46, -24), (52, -24), (52, 22), (46, 22)), '5e6c37'); bare(l, -1, (346, 256), w, 'flat', 200, -1)
    t = Img(W, H); back(t, 96, 84, 1.3, SKINS[int(skin)]); lay(im, t); return im


SHOTS = {'1': s1, '2': s2, '3': s3, '4a': s4a, '4b': s4b}
