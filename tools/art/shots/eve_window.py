"""«Ни одной пальмы»: стена окон; банка на подоконнике; пальма из монет; постер."""
from shots.home import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403


def s1(f=0):
    im = new('222838'); L = {(0, 0), (4, 0), (1, 1), (6, 2), (0, 3), (5, 3), (3, 3)}; off = [(4, 0), (0, 3), (6, 2)][:f]
    for j in range(5):
        im.rect(0, j * 62 - 6, W, 2, '161a26')
        for i in range(7):
            x, y = 14 + i * 72, 6 + j * 62; h = (i, j) == (3, 1); on = (i, j) in L and (i, j) not in off
            im.rect(i * 72 - 1, 0, 2, H, '161a26') if j == 0 else None
            if h:
                part(im, oval(x + 26, y + 20, 54, 44), '2f3749'); part(im, oval(x + 26, y + 20, 42, 34), '415069')
            P(im, [(x - 4, y - 4), (x + 56, y - 4), (x + 56, y + 44), (x - 4, y + 44)], '5b6d89'); o = P(im, [(x, y), (x + 52, y), (x + 52, y + 40), (x, y + 40)], 'fce497' if h else 'debd52' if on else '161a26'); im.rect(x - 6, y + 43, 64, 4, '8797b0')
            if h:
                part(im, oval(x + 26, y + 17, 8, 9), INK, o); part(im, [(x + 8, y + 40, 1), (x + 12, y + 30), (x + 26, y + 26), (x + 40, y + 30), (x + 44, y + 40, 1)], INK, o)
            else:
                im.rect(x + 24, y, 4, 40, '5b6d89')
                if on:
                    P(im, [(x, y), (x + 14, y), (x + 6, y + 40), (x, y + 40)], 'cd8d59', o)
    rain(im, f, H, 80); return im


def s2(f=0, skin=1, lady=False):
    im = new(); win(im, 14, -20, 498, 184, f, lit=.5); sill(im, 194, h=18); im.rect(0, 216, W, 84, '2f3749'); jar(im, 396, 200, 1.36, .5); hero_back(im, 178, 40, 1.4, SKINS[int(skin)], lady, f)
    o = {(x, y) for x in range(366, 428) for y in range(74, 104)}
    for i in range(5):                                     # перевёрнутый город в стекле
        im.rect(368 + i * 11, 76, 9, 8 + i * 7 % 15, '161a26'); im.rect(371 + i * 11, 79, 2, 3, 'fce497')
    return im


def s3a(f=0, skin=1):
    im = new(); top(im, 0); part(im, oval(256, 116, 190, 126), 'a8553a'); jar(im, 62, 128, 1.0, .12); sk = SKINS[int(skin)]
    pts = [(256, 206), (254, 186), (251, 166), (249, 146), (248, 126), (249, 106)] + [(228, 92), (208, 88), (188, 96), (174, 112)] + [(234, 74), (220, 58), (200, 50)] + [(252, 78), (256, 58), (268, 42)] + [(270, 86), (290, 76), (310, 78)] + [(268, 104), (288, 112), (300, 128)] + [(230, 110), (218, 126)]
    for x, y in pts:
        coin(im, x, y, 12)
    for x, y in ((326, 90), (336, 108)):                    # недостающий лист
        p = oval(x, y, 11, 11, 10)
        for i in range(0, 10, 2):
            stroke(im, [p[i], p[i + 1]], 'e3775c', 2, 2)
    d = (0, -5, -10, -5)[f]; k = 1.42; coin(im, 362 + d, 130 + d * .5, 12); g = 216; u = place(0, 0, g, k, -1)((56, 5))[0]; w = (366 + d - u[0], 134 + d * .5 - u[1]); limb2(im, (w[0] + 210, w[1] + 180), (w[0] + 98, w[1] + 80), w, k, HERO, False, 0, CUFF); point2(im, place(*w, g, k, -1), sk, k)
    w = (96, 226); limb2(im, (-70, 350), (10, 286), w, k, HERO, False, 0, CUFF); rest(im, place(*w, -24, k, 1), sk, k, None, 3); return im


def s3b(f=0, skin=1, lady=False):
    im = new(); paperwall(im, ('415069', '3b4560')); part(im, oval(330, 116, 230, 170), '3f6a80'); part(im, oval(330, 116, 188, 132), '4b8590'); P(im, [(206, 14), (474, 14), (474, 204), (206, 204)], '222838'); P(im, [(202, 10), (468, 10), (468, 198), (202, 198)], 'ffffff'); bali(im, 210, 18, 460, 190, f, say_='БАЛИ')
    for x, y in ((206, 12), (456, 12)):
        P(im, [(x, y), (x + 10, y), (x + 10, y + 10), (x, y + 10)], 'c03a5b')
    for i in range(3):
        glint(im, 270 + i * 60, 112 + i * 7, (0, 4, 8, 4)[(f + i) % 4])
    hero_back(im, 110, 66, 1.3, SKINS[int(skin)], lady, f, coat=('8fd0d0', '5b6d89', '415069', '2f3749')); im.rect(0, 0, 0, 0, INK); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
