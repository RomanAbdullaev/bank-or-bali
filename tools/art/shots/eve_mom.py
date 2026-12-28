"""«Звонок мамы»: телефон на подоконнике; мамина кухня; два окна; вторая тарелка под блюдцем."""
from shots.home import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_mom


def kitchen(im, on=True):
    c = ('ae6942', 'a26342') if on else ('6c2418', '5b1018'); im.rect(0, 0, W, 214, c[0])
    for i in range(60):
        x, y = 14 + i % 12 * 44 + (i // 12 % 2) * 22, 14 + i // 12 * 40; part(im, [(x - 4, y), (x, y - 5), (x + 4, y), (x, y + 5)], 'cd8d59' if on else '80432e')


def cloth(im, y=206):
    im.rect(0, y, W, H - y, CREAM)
    for x in range(0, W, 48):
        im.rect(x, y, 24, H - y, 'c03a5b')
    im.rect(0, y, W, 4, 'ffffff')


def s1(f=0):
    im = new(); paperwall(im); win(im, 40, -20, 472, 176, f); sill(im, 186, h=20); im.rect(0, 210, W, 90, '222838'); heater(im, 60, 228, 19, 90); d = (0, 5, -2, -5)[f]
    for i in range(3):
        for s in (-1, 1):
            stroke(im, [(256 + (76 + i * 13) * s, 78 - i * 8), (256 + (84 + i * 14) * s, 114), (256 + (76 + i * 13) * s, 150 + i * 8)], 'fce497', 4, 2)
    at = phone(im, 256 + d, 116, 116, 186, d, '5e6c37'); p = [at(.12, .06), at(.88, .06), at(.88, .56), at(.12, .56)]; m = P(im, p, 'cd8d59'); a = at(.5, .06); o = layer(npc_mom, a[0] - 45, a[1] - 2, .7); lay(im, tint(o, ('80432e', 'ae6942', 'cd8d59', 'e0a377', 'fce497', 'ffecdb')), m)
    a = at(.5, .61); say(im, 'МАМА', a[0], a[1], 4, 'ffffff', True)
    for u, c in ((.24, 'c03a5b'), (.76, '8fe3a0')):
        a = at(u, .87); part(im, oval(a[0], a[1], 13, 13), c)
    return im


def handset(im, c, deg, k, up):
    """Трубка: c — середина ручки, v+ (up) — к голове."""
    q = place(*c, deg, k, up); stroke(im, [p[:2] for p in q((-34, 0), (0, -3), (34, 0))], '9e1e26', 13 * k, 13 * k)
    for s in (-1, 1):
        part(im, q((24 * s, -6), (42 * s, -5), (45 * s, 14), (23 * s, 15)), '9e1e26' if s > 0 else '820f0f')
    stroke(im, [p[:2] for p in q((-30, -5), (0, -7), (30, -5))], 'c03a5b', 3, 2)


def s2(f=0):
    im = new(); kitchen(im); P(im, [(14, 92), (124, 92), (124, 214), (14, 214)], 'eee2e6'); im.rect(14, 92, 110, 5, 'ffffff'); P(im, [(28, 124), (110, 124), (110, 190), (28, 190)], 'fce497'); P(im, [(36, 60), (100, 60), (96, 92), (40, 92)], 'c03a5b'); im.rect(30, 56, 76, 6, '9e1e26'); part(im, oval(68, 52, 8, 5), INK); steam(im, 68, 44, f, 34, 'ffecdb')
    win(im, 420, 30, 490, 110, f); m = Man(im, npc_mom, 166, 2, 1.46, PINK, tilt=5).draw(talk=f in (1, 2), blink=f == 3); cloth(im, 212); sk = SKINS[1]; k = 1.46; C = (PINK[0], PINK[1])
    for x in (72, 444):
        dish(im, x, 236, 58, .22); part(im, oval(x, 234, 34, 8), '9e1e26'); part(im, oval(x - 6, 232, 12, 3), 'ffffff'); steam(im, x, 226, f, 28, 'ffecdb')
    # правая лежит на скатерти, левая держит трубку у уха, локоть на столе
    part(im, [(150, 272), (200, 262), (270, 262), (284, 272), (250, 282), (170, 282)], '9e1e26'); limb2(im, (200, 180), (164, 260), (232, 258), k, PINK, False, 0, C); rest(im, place(232, 258, 3, k, -1), sk, k)
    c = (330, 92 + (0, 1, 0, 1)[f]); w = hold_wrist(c, -122, k, 7); limb2(im, (320, 180), (374, 250), w, k, PINK, False, 0, C); hold(im, c, -86, -122, k, sk, lambda: handset(im, c, -86, 1.25, -1), 7)
    return im


def s3a(f=0, skin=1, lady=False):
    im = new('2f3749')
    for v in range(8, H, 18):
        im.rect(0, v, W, 2, '222838')
    im.rect(240, 0, 32, H, '161a26')
    for x0, c in ((20, 'debd52'), (292, 'debd52')):
        P(im, [(x0 - 8, 18), (x0 + 208, 18), (x0 + 208, 238), (x0 - 8, 238)], 'eee2e6'); im.rect(x0 - 16, 236, 232, 12, 'd6c0c7'); im.rect(x0 - 16, 248, 232, 4, '161a26')
    a = P(im, [(20, 26), (220, 26), (220, 230), (20, 230)], 'debd52'); b = P(im, [(292, 26), (492, 26), (492, 230), (292, 230)], 'debd52'); part(im, oval(60, 40, 90, 70), 'fce497', a); part(im, oval(450, 40, 90, 70), 'fce497', b)
    sk = SKINS[int(skin)]; o = Img(W, H); k = 1.05; c = (157, 100); w = hold_wrist(c, -118, k, 8); hero_back(o, 114, 54, 1.06, sk, lady, f); limb2(o, (158 if lady else 166, 186), (202, 222), w, k, HERO, False, 0, CUFF); hold(o, c, -82, -118, k, sk, lambda: phone(o, 156, 98, 20, 58, 8), 8); lay(im, o, a)
    o = Img(W, H); m = Man(o, npc_mom, 312, 44, 1.14, PINK, tilt=-4, mirror=True).draw(talk=f in (1, 2)).hang('r'); k = 1.14; c = (342, 112); w = hold_wrist(c, -58, k, 7); limb2(o, (340, 184), (304, 224), w, k, PINK, False, 0, (PINK[0], PINK[1])); hold(o, c, -96, -58, k, SKINS[1], lambda: handset(o, c, -96, 1.0, 1), 7); lay(im, o, b)
    p = [(178, 120), (214, 150), (256, 162), (296, 154), (322, 142)]; stroke(im, p, '161a26', 3, 3); i = f; glint(im, (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2, 9, 'fce497'); rain(im, f, 236, 30, x0=226, x1=290); rain(im, f, 300, 30, y0=250); return im


def s3b(f=0):
    on = f < 2; im = new(); kitchen(im, on); win(im, 392, 26, 482, 116, f)
    if on:
        P(im, [(80, 60), (180, 60), (250, 212), (10, 212)], 'cd8d59')
    lamp(im, 130, 40, 84, YELL if on else GREY); cloth(im, 196) if on else (im.rect(0, 196, W, 104, 'c0a6ae'), [im.rect(x, 196, 24, 104, '820f0f') for x in range(0, W, 48)])
    c = PINK if on else RED
    part(im, [(170, 226), (182, 178), (206, 160), (292, 160), (316, 178), (330, 226)], c[1]); part(im, [(280, 160), (292, 160), (316, 178), (330, 226), (290, 226)], c[2]); stroke(im, [(188, 184), (206, 166), (240, 164)], c[0], 5, 3); part(im, oval(250, 196, 27, 22), CREAM); part(im, oval(250, 196, 12, 10), c[1])
    for i in range(10):
        a = i * .63; part(im, oval(250 + 20 * math.cos(a), 196 + 16 * math.sin(a), 3, 3, 7), INK)
    stroke(im, [(158, 142), (184, 130), (250, 126), (316, 130), (342, 142)], c[1], 22, 18); stroke(im, [(160, 138), (186, 125), (250, 121)], c[0], 5, 3); part(im, [(142, 138), (164, 126), (184, 140), (180, 160), (150, 160)], c[1]); part(im, [(358, 138), (336, 126), (316, 140), (320, 160), (350, 160)], c[2])
    dish(im, 434, 224, 64, .24); part(im, oval(434, 214, 48, 24)[12:25], 'eee2e6' if on else '997d84'); part(im, oval(434, 189, 9, 6), 'eee2e6' if on else '997d84'); stroke(im, [(396, 208), (412, 196), (430, 192)], 'ffffff' if on else 'c0a6ae', 4, 2); steam(im, 380, 206, f, 24, 'ffecdb', 1); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
