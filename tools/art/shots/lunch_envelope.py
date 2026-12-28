"""«Конверт под раковиной»: труба и угол конверта; рука над ним; веер сотен; смайлик; клиент-конверт."""
from shots.wc import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.common import note


def env(im, x, y, w, h, deg=0, c=YELL, puffy=0):
    q = rot(x, y, deg); a, b = w / 2, h / 2
    part(im, q((-a + 4, -b + 6, 1), (a + 5, -b + 6, 1), (a + 5, b + 6, 1), (-a + 4, b + 6, 1)), INK)
    o = part(im, q((-a, -b, 1), (0, -b - puffy), (a, -b, 1), (a + puffy * .4, 0), (a, b, 1), (0, b + puffy), (-a, b, 1), (-a - puffy * .4, 0)), c[1]); part(im, q((-a, b), (0, h * .06), (a, b), (0, b + puffy)), c[0], o); stroke(im, q((-a, b), (-a * .1, h * .02)), c[2], 3, 2, o); stroke(im, q((a, b), (a * .1, h * .02)), c[2], 3, 2, o)
    part(im, q((-a, -b, 1), (a, -b, 1), (a * .12, h * .16), (-a * .12, h * .16)), c[0], o); stroke(im, q((-a, -b), (-a * .1, h * .15), (a * .1, h * .15), (a, -b)), c[2], 4, 4, o)
    return q


def s1(f=0):
    im = new(); tiles(im, 0, 150); crack(im, 430, 10); floor(im, 144)
    P(im, [(110, 0), (402, 0), (376, 54), (136, 54)], INK); P(im, [(114, 0), (398, 0), (373, 50), (139, 50)], 'eee2e6'); P(im, [(340, 0), (398, 0), (373, 50), (330, 50)], 'c0a6ae')
    pts = [(262, 50), (262, 84), (270, 108), (296, 108), (304, 90), (304, 70), (322, 62), (350, 62)]
    stroke(im, pts, INK, 28, 28); stroke(im, pts, STEEL[1], 22, 22); stroke(im, [(x - 5, y - 4) for x, y in pts], STEEL[0], 6, 6); im.rect(246, 62, 32, 9, STEEL[2]); im.rect(348, 48, 14, 30, STEEL[2])
    part(im, [(130, 218), (200, 200), (340, 196), (430, 206), (440, 232), (300, 246), (170, 242)], '161a26')
    part(im, [(158, 212), (206, 202), (262, 206), (290, 216), (258, 228), (190, 230)], '456fa6'); part(im, [(178, 212), (210, 206), (246, 210), (218, 217)], '81b7e2')
    y = 118 + (0, 14, 44, 88)[f]; part(im, [(283, y - 7), (287, y + 1), (283, y + 6), (279, y + 1)], '81b7e2')
    env(im, 372, 208, 92, 44, -12)

    glint(im, 398, 190, (0, 4, 7, 3)[f], 'fce497')
    return im


def s2(f=0, skin=1):
    im = new(); tiles(im, 0, 150); floor(im, 144); sk = SKINS[int(skin)]
    P(im, [(30, 0), (196, 0), (196, 104), (30, 104)], INK); P(im, [(36, 0), (190, 0), (190, 98), (36, 98)], 'b9d9f0'); P(im, [(80, 12), (144, 12), (144, 98), (80, 98)], '94432e'); im.rect(80, 12, 4, 86, 'b86640'); im.rect(132, 56, 6, 6, GOLD); stroke(im, [(158, 6), (176, 40)], 'ffffff', 4, 2)
    part(im, [(110, 224), (200, 206), (380, 206), (430, 226), (360, 252), (160, 252)], '161a26')
    env(im, 260, 184, 226, 98, -3, puffy=9)
    y = 84 + (0, 5, 9, 4)[f]
    k = 1.5; w = (398, y); sleeve_(im, (640, -90), (508, -4), w, k, HERO, CUFF, HERO[3]); rest(im, place(*w, 154, k, -1), sk, k)
    return im


def s3a(f=0, skin=1):
    im = new(); tiles(im); crack(im, 452, 30); sk = SKINS[int(skin)]
    k = 1.5; h = (256, 216); w = hold_wrist(h, -128, k, 9); sleeve_(im, (470, 450), (364, 346), w, k, HERO, CUFF, HERO[3])

    def money():
        for i in range(6):
            a = -62 + i * 24 + (0, 1, 0, -1)[f]; q = rot(256, 224, a); note(im, q((-24, -168), (24, -168), (13, 4), (-13, 4)))
    hold(im, h, -90, -128, k, sk, money, 9)
    for i, (x, y) in enumerate(((120, 60), (74, 130), (430, 80), (396, 170))):
        glint(im, x, y, (0, 5, 9, 5)[(f + i) % 4], 'fce497')
    y = 210 + f * 12; part(im, [(230, y - 6), (234, y + 1), (230, y + 5), (226, y + 1)], '81b7e2')
    return im


def s3b(f=0, skin=1):
    im = new(); tiles(im); sk = SKINS[int(skin)]; q = rot(256, 112, (-2, -1, -2, -3)[f]); k = 1.5; Q = []
    for s in (-1, 1):
        w = (256 + 164 * s, 190); sleeve_(im, (256 + 390 * s, 400), (256 + 260 * s, 280), w, k, HERO, CUFF, HERO[3]); v = place(*w, 212 if s > 0 else -32, k, s); edge_back(im, v, sk, k); Q.append(v)
    P(im, q((-130, -100), (134, -100), (134, 108), (-130, 108)), INK); o = P(im, q((-134, -104), (130, -104), (130, 104), (-134, 104)), 'ffffff')
    for u in (-44, 44):
        stroke(im, q((u, -104), (u, 104)), 'd6c0c7', 3, 3, o)
    stroke(im, q((-134, 0), (130, 0)), 'd6c0c7', 3, 3, o); P(im, q((86, -104), (130, -104), (130, 104), (100, 104)), 'eee2e6', o)
    stroke(im, q(*[(66 * math.cos(i * math.tau / 20 + .1), 66 * math.sin(i * math.tau / 20 + .1)) for i in range(21)]), '456fa6', 6, 5)
    for u in (-22, 22):
        stroke(im, q((u, -28), (u, -8)), '456fa6', 9, 7)
    stroke(im, q((-34, 14), (-16, 34), (12, 36), (34, 12)), '456fa6', 6, 5)
    for v in Q:
        edge_thumb(im, v, sk, k)
    return im


def s3c(f=0):
    from shots.lunch_paper import bank
    im = new(); bank(im, None); P(im, [(0, 0), (70, 0), (70, 300), (0, 300)], '94432e'); P(im, [(442, 0), (512, 0), (512, 300), (442, 300)], '80432e'); im.rect(66, 0, 6, 300, 'b86640'); im.rect(440, 0, 5, 300, '6c2418')
    b = (0, 2, 3, 1)[f]
    o = part(im, [(130, 300, 1), (134, 214), (160, 184), (222, 166), (290, 166), (352, 184), (378, 214), (382, 300, 1)], '80432e'); part(im, [(330, 178), (352, 184), (378, 214), (382, 300), (330, 300)], '6c2418', o); part(im, [(224, 166), (288, 166), (256, 226)], CREAM, o); part(im, [(248, 176), (264, 176), (268, 224), (256, 238), (244, 224)], '9e1e26', o)
    env(im, 256, 92 + b, 188, 126, 0, puffy=5)
    for x in (212, 300):
        im.rect(x - 7, 112 + b, 15, 5 if f != 3 else 2, INK)
    stroke(im, [(238, 138 + b), (256, 134 + b), (276, 139 + b)], '80432e', 4)
    table(im, 226); paper(im, 256, 240, 120, 26, 0, 1)
    return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
