"""«Мэтч»: фото в телефоне и силуэт у окна; машет рукой; двое, одна чашка, фотообои."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_match_f, npc_match_m


def s1(f, skin, who):
    c = npc_match_f if who == 'f' else npc_match_m; im = new(); panels(im, 210); night(im, 296, 20, 494, 160, f); t = Img(W, H); Man(t, c, 336, 58, .96, YELL, 3, tilt=(0, 2, 3, 1)[f]).draw(); lay(im, tint(t, ('161a26', '222838', '222838', '2f3749', '415069'))); table(im, 210); cupc(im, 432, 240, .8, f=f)
    k = 1.6; h = (56, 214); limb2(im, (-90, 420), (-10, 306), h, k, HERO, False, 0, CUFF)

    def mob():
        at = phone(im, 172, 128, 156, 246, -4, 'ffffff'); g = P(im, [at(0, 0), at(1, 0), at(1, .72), at(0, .72)], 'e3775c'); t = Img(W, H); bali(t, 90, 0, 260, 190, 0); lay(im, t, g); a = at(.5, .2); lay(im, layer(c, a[0] - 60, a[1] - 14, .96, tilt=-8, mirror=True, mood='laugh'), g)
        a = at(.5, .86); k = (1, 1.12, 1.25, 1.1)[f]; part(im, [(a[0], a[1] + 15 * k, 1), (a[0] - 18 * k, a[1] - 3 * k), (a[0] - 10 * k, a[1] - 14 * k), (a[0], a[1] - 6 * k), (a[0] + 10 * k, a[1] - 14 * k), (a[0] + 18 * k, a[1] - 3 * k)], 'c03a5b')
    edge_(im, place(*h, -24, k, -1), SKINS[int(skin)], k, mob); return im


def roll(im, x, y, h):
    P(im, [(x - 28, y), (x + 28, y), (x + 28, y + h), (x - 28, y + h)], '81b7e2'); o = P(im, [(x - 28, y), (x + 28, y), (x + 28, y + h), (x - 28, y + h)], '9b7bff')
    for i, c in enumerate(('9b7bff', 'e3775c', 'c03a5b', '3d9a9a', '81b7e2', 'fce497')):
        P(im, [(x - 28, y + h * i / 6), (x + 28, y + h * i / 6 - 14), (x + 28, y + h * (i + 1) / 6), (x - 28, y + h * (i + 1) / 6 + 14)], c, o)
    P(im, [(x + 14, y), (x + 28, y), (x + 28, y + h), (x + 14, y + h)], '6f55b8', o); part(im, oval(x, y, 28, 9), 'ffffff'); part(im, oval(x, y, 16, 5), 'c0a6ae'); part(im, oval(x, y, 7, 2), INK); stroke(im, [(x - 28, y + h * .5), (x + 28, y + h * .5)], 'cd8d59', 4, 4)


def s2(f, who):
    c = npc_match_f if who == 'f' else npc_match_m; im = new(); panels(im, 214); night(im, 22, 22, 340, 170, f); part(im, oval(190, 120, 150, 80), '456fa6', set()) ; P(im, [(410, 110), (512, 104), (512, 300), (410, 300)], '820f0f'); roll(im, 456, 34, 196); m = Man(im, c, 118, 6, 1.4, YELL, 3, tilt=(3, 5, 3, 1)[f]).draw(talk=f in (1, 2)); table(im, 216); cupc(im, 64, 248, 1.05, f=f); k = 1.36; C = (YELL[0], YELL[2]); w = (182, 246); limb2(im, (160, 188), (126, 256), w, k, YELL, False, 0, C); rest(im, place(*w, 2, k, -1), m.sk, k)
    d = (0, 14, 0, -14)[f]; w = (344 + d * .4, 134); limb2(im, (274, 188), (350, 226), w, k, YELL, False, 0, C); open_(im, place(*w, -88 + d, k, -1), m.sk, k); return im


def s3(f=0, lady=False):
    im = new(); night(im, 0, 0, W, 210, f, False); P(im, [(50, 12), (462, 12), (462, 206), (50, 206)], 'ffffff'); bali(im, 56, 18, 456, 200, f, True, 0)
    from shots.lunch_pavlych import palm
    palm(im, 92, 196, 1.05, '3c4a31', f); palm(im, 430, 196, 1.05, '3c4a31', f)
    for x, y in ((50, 8), (454, 8)):
        P(im, [(x, y), (x + 14, y), (x + 14, y + 14), (x, y + 14)], 'd6c0c7')
    def side(s):
        q = lambda *p: [(256 + (a - 112) * s, 76 + b) + tuple(h) for a, b, *h in p]
        o = part(im, q((-52, 230, 1), (-48, 122), (-26, 98), (4, 90), (40, 100), (58, 136), (64, 230, 1)), '222838'); part(im, q((-14, 58), (18, 58), (24, 98), (-20, 98)), '222838'); part(im, q((-30, 40), (-26, 10), (-4, -4), (24, 2), (32, 18), (32, 30), (44, 46), (35, 50), (38, 58), (34, 64), (34, 72), (18, 80), (-4, 76), (-22, 62)), '222838')
        stroke(im, q((-28, 34), (-24, 10), (-4, -2)), '5b6d89', 3, 2); stroke(im, q((-46, 124), (-26, 100)), '5b6d89', 3, 2); return q
    q = side(1); part(im, q((-34, 46), (-34, 10), (-14, -14), (16, -12), (34, 4), (30, 14), (6, 10), (-6, 30), (-14, 58)), '161a26')
    if lady:                                               # хвост героини
        part(im, q((-30, 14), (-44, 22), (-56, 50), (-54, 86), (-46, 108, 1), (-42, 84), (-40, 54), (-28, 34)), '161a26'); stroke(im, q((-40, 20), (-34, 32)), 'c03a5b', 5, 5)
    q = side(-1)
    if lady:                                               # мэтч: лысина и борода
        part(im, q((34, 60), (40, 74), (30, 92), (8, 94), (-10, 78), (-16, 50), (-6, 52), (6, 64), (22, 60)), '161a26')
    for a, b, r in () if lady else ((-26, 10, 21), (-34, 38, 20), (-24, 62, 16), (-6, -8, 21), (16, -8, 17)):
        u = q((a, b))[0]; part(im, oval(u[0], u[1], r, r), '161a26')
    table(im, 212); cupc(im, 256, 250, 1.3, f=f, heat=False)
    for s in (-1, 1):
        stroke(im, [(256 + 10 * s, 186), (256 + 42 * s, 148)], STEEL[0], 5, 4); part(im, oval(256 + 45 * s, 144, 7, 9), STEEL[0]); q = rot(256 + 142 * s, 240, 8 * s); part(im, q((-34, -9), (34, -9), (38, 7), (-38, 7)), INK); stroke(im, q((-32, -8), (32, -8)), '6a4d58', 2, 2)
    y = 118 - f * 5; stroke(im, [(256, 178), (262, 160), (252, 146), (256, y + 24)], 'ffffff', 4, 3); p = [(256, y + 24, 1), (232, y), (240, y - 16), (256, y - 6), (272, y - 16), (280, y), (256, y + 24, 1)]; stroke(im, p, 'ffffff', 5, 5); return im


SHOTS = {'1-f': lambda f, skin=1: s1(f, skin, 'f'), '1-m': lambda f, skin=1: s1(f, skin, 'm'), '2-f': lambda f: s2(f, 'f'), '2-m': lambda f: s2(f, 'm'), '3': s3}
