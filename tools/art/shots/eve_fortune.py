"""«Кофейная гуща»: угол за бисером; Гадалка с протянутой ладонью; пять рисунков на дне; глаз над донышком."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_fortune

G = '3a1a16'


def beads(im, xs, f, y1=214):
    for i, x in enumerate(xs):
        for j in range(int(y1 / 15) + 1):
            d = (0, 2, 3, 1)[(f + i) % 4] * j * .16; c = ('c03a5b', '81b7e2', 'debd52', '8fe3a0')[(i + j) % 4]; part(im, oval(x + d, 6 + j * 15, 5, 6, 10), c); part(im, oval(x + d - 2, 4 + j * 15, 1.6, 1.6, 6), 'ffffff')


def candle(im, x, y, k=1.0, f=0, out=False):
    q = rot(x, y, 0, k); part(im, oval(x, y, 26 * k, 7 * k), 'ae6942'); o = P(im, q((-11, -62), (11, -62), (11, -2), (-11, -2)), CREAM); P(im, q((3, -62), (11, -62), (11, -2), (3, -2)), 'd6c0c7', o); part(im, q((-11, -62), (-6, -46), (-2, -60)), 'ffffff'); stroke(im, q((0, -62), (0, -70)), INK, 2, 2)
    if out:
        d = (0, 7, 0, -7)[f]; stroke(im, q((0, -72), (d, -92), (-d, -114), (d, -136)), 'c0a6ae', 5, 1)
    else:
        d = (0, 3, -1, -3)[f]; part(im, q((d, -102, 1), (9, -80), (0, -66), (-9, -80)), 'e3775c'); part(im, q((d * .7, -94, 1), (5, -78), (0, -68), (-5, -78)), 'fce497')


def s1(f=0):
    im = new('161a26')
    for x in range(8, W, 32):
        im.rect(x, 0, 14, 200, '222838')
    part(im, oval(322, 116, 210, 130), '402b2f'); part(im, oval(322, 120, 140, 92), '6c2418'); part(im, oval(322, 124, 84, 58), '94432e'); P(im, [(0, 196), (512, 196), (512, 300), (0, 300)], '6f55b8'); im.rect(0, 196, W, 4, 'c9b4ff')
    for i in range(17):
        part(im, [(i * 32 - 4, 200, 1), (i * 32 + 28, 200, 1), (i * 32 + 12, 218)], GOLD)
    for r in range(4):
        for i in range(4 - r):
            x, y = 124 + i * 52 + r * 26, 196 - r * 40; o = part(im, [(x - 15, y - 38), (x + 15, y - 38), (x + 24, y - 8, 1), (x + 24, y, 1), (x - 24, y, 1), (x - 24, y - 8, 1)], 'ffffff'); part(im, [(x + 5, y - 38), (x + 15, y - 38), (x + 24, y - 8), (x + 24, y), (x + 10, y)], 'd6c0c7', o); im.rect(x - 24, y - 7, 48, 3, '81b7e2')
    candle(im, 344, 208, 1.05, f); chef(im, 390, 152, 90, 38); P(im, [(390, 152), (480, 152), (480, 190), (390, 190)], INK); stroke(im, [(393, 155, 1), (477, 155, 1), (477, 187, 1), (393, 187, 1), (393, 155, 1)], GOLD, 2, 2); say(im, 'ГАДАЮ', 435, 164, 3, 'fce497', True); beads(im, (14, 40, 66, 92, 494), f, 232); return im


def s2(f=0):
    im = new('161a26')
    for x in range(8, W, 32):
        im.rect(x, 0, 14, 214, '222838')
    part(im, oval(70, 130, 190, 130), '402b2f'); part(im, oval(70, 136, 120, 86), '6c2418'); beads(im, (454, 480, 506), f); m = Man(im, npc_fortune, 134, 8, 1.42, RED, 2, tilt=-4).draw(talk=f in (1, 2), blink=f == 3); table(im, 220, VIOL + ('3f3170',)); candle(im, 66, 236, 1.3, f); d = (0, 4, 7, 3)[f]; k = 1.38; C = (RED[0], RED[2]); w = (194, 248); limb2(im, (178, 192), (138, 260), w, k, RED, False, 0, C); rest(im, place(*w, 2, k, -1), m.sk, k); w = (362 + d, 216); limb2(im, (288, 192), (316, 268), w, k, RED, False, 0, C); open_(im, place(*w, -14, k, -1), m.sk, k); return im


def grounds(im, pts, w=6, o=None):
    stroke(im, pts, G, w, w, o)


def cup_(f, what):
    im = new('9e1e26')
    for i in range(9):
        for j in range(5):
            x, y = i * 64, j * 64; part(im, [(x - 32, y, 1), (x, y - 32, 1), (x + 32, y, 1), (x, y + 32, 1)], '820f0f' if (i + j) % 2 else '9e1e26')
    part(im, oval(268, 136, 198, 124), '5b1018'); stroke(im, [(430, 92), (482, 96), (484, 146), (428, 150)], 'eee2e6', 22, 20); part(im, oval(256, 124, 196, 122), 'eee2e6'); part(im, oval(256, 122, 186, 114), '81b7e2'); part(im, oval(256, 122, 178, 108), 'ffffff'); o = part(im, oval(260, 126, 164, 98), 'eee2e6'); part(im, oval(264, 130, 150, 88), 'ffffff', o); r = random.Random(7)
    for i in range(90):
        a = r.uniform(0, math.tau); q = r.uniform(.78, .98); part(im, oval(260 + 160 * q * math.cos(a), 126 + 95 * q * math.sin(a), r.uniform(1.5, 4.5), r.uniform(1.5, 3.4), 7), G if i % 3 else '94432e', o)
    for i in range(4):
        x, y = 180 + i * 48, 48 + (f * 5 + i * 11) % 22; part(im, oval(x, y, 2, 2, 6), '94432e')
    g = lambda *p, w=6: grounds(im, list(p), w)
    if what == 'beach':
        from shots.lunch_pavlych import palm
        palm(im, 232, 186, .95, G, 0); g((224, 188), (228, 150), (238, 112), w=9); part(im, oval(258, 190, 78, 9), G); P(im, [(294, 128), (322, 124), (326, 184), (298, 186)], G); P(im, [(299, 133), (318, 130), (321, 174), (302, 176)], 'ffffff')
    elif what == 'box':
        P(im, [(186, 136), (334, 136), (324, 200), (196, 200)], G); P(im, [(194, 143), (326, 143), (318, 193), (202, 193)], 'ffffff'); g((186, 136), (164, 118), (200, 122)); g((334, 136), (356, 118), (320, 122)); g((260, 142), (260, 72), w=6)
        for s in (-1, 1):
            for v, u in ((120, 32), (98, 28), (78, 18)):
                part(im, [(260, v), (260 + u * .5 * s, v - 14), (260 + u * s, v - 10), (260 + u * .7 * s, v + 2)], G)
        g((214, 160), (240, 160)); g((214, 174), (232, 174)); g((284, 156), (284, 184), w=5); g((276, 164), (284, 156), (292, 164), w=5)
    elif what == 'door':
        P(im, [(204, 48), (292, 48), (292, 196), (204, 196)], G); P(im, [(212, 56), (284, 56), (284, 196), (212, 196)], 'fce497'); P(im, [(204, 48), (256, 66), (256, 214), (204, 196)], G); P(im, [(211, 60), (249, 73), (249, 202), (211, 190)], '80432e'); part(im, oval(242, 140, 4, 5), 'fce497')
        for i, (a, b) in enumerate((((304, 80), (340, 62)), ((306, 112), (350, 106)), ((306, 144), (348, 152)), ((304, 174), (336, 192)))):
            g(a, b, w=5 if (f + i) % 4 else 8)
    elif what == 'mug':
        for i in range(4):                                 # кружка в кружке в кружке
            s = 1 - i * .27; x, y = 246 + i * 2, 126 + i * 4; w, h = 70 * s, 70 * s; P(im, [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], G); t = max(3, 7 * s); P(im, [(x - w + t, y - h + t), (x + w - t, y - h + t), (x + w - t, y + h - t), (x - w + t, y + h - t)], 'ffffff'); stroke(im, [(x + w, y - h * .5), (x + w + 34 * s, y - h * .45), (x + w + 34 * s, y + h * .45), (x + w, y + h * .5)], G, t, t)
    else:
        g((176, 150), (346, 150), w=9); g((190, 150), (190, 200), w=9); g((332, 150), (332, 200), w=9); g((260, 40), (260, 62), w=4); part(im, [(246, 62, 1), (274, 62, 1), (294, 84, 1), (226, 84, 1)], G); P(im, [(220, 108), (302, 108), (302, 146), (220, 146)], G); P(im, [(226, 114), (296, 114), (296, 140), (226, 140)], 'ffffff'); say(im, 'ВЫ', 261, 116, 4, G, True); part(im, oval(322, 142, 10, 6), G)
        for s in (-1, 0, 1):
            g((260 + 24 * s, 90), (260 + 32 * s, 100), w=3)
    return im


def s3b(f=0):
    im = new('161a26')
    for x in range(8, W, 32):
        im.rect(x, 0, 14, 214, '222838')
    beads(im, (12, 38), f); m = Man(im, npc_fortune, 104, 10, 1.42, RED, 2, tilt=-10).draw(mood='side' if f % 3 else 'smirk', blink=False); table(im, 220, VIOL + ('3f3170',)); candle(im, 430, 242, 1.3, f, True); x, y = 170, 122; q = rot(x, y, -14)
    part(im, oval(x, y, 50, 47), '6a4d58'); part(im, oval(x - 2, y - 2, 48, 45), 'ffffff'); part(im, oval(x + 4, y + 4, 38, 35), 'eee2e6'); p = oval(x, y, 27, 25); stroke(im, p + p[:1], 'c0a6ae', 5, 5); p = oval(x - 2, y - 2, 46, 43, 30); stroke(im, p + p[:1], '81b7e2', 3, 3); k = 1.36; C = (RED[0], RED[2]); w = (90, 176); limb2(im, (142, 198), (72, 256), w, k, RED, False, 0, C); rest(im, place(*w, -48, k, -1), m.sk, k, None, 0, 6); w = (264, 246); limb2(im, (256, 194), (306, 262), w, k, RED, False, 0, C); rest(im, place(*w, 178, k, 1), m.sk, k); return im


SHOTS = {'1': s1, '2': s2, '3b': s3b}
for _k in ('beach', 'box', 'door', 'mug', 'office'):
    SHOTS['3a-' + _k] = lambda f, k=_k: cup_(f, k)
