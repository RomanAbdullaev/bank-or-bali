"""«Ночная кухня»: Гоша спит; Лена с кружкой; дверь на запотевшем стекле; закат в чае; одно окно на весь дом."""
from shots.friends import *  # noqa: F401, F403
from shots.lunch_phone import clock


def tilesk(im, y=214, c=('415069', '2f3749')):
    im.rect(0, 0, W, y, c[0])
    for x in range(0, W, 32):
        im.rect(x, 0, 2, y, c[1])
    for v in range(12, y, 32):
        im.rect(0, v, W, 2, c[1])


def s1(f=0, skin=1):
    im = new(); tilesk(im, 232); P(im, [(30, 0), (150, 0), (166, 36), (14, 36)], STEEL[2]); P(im, [(14, 36), (166, 36), (166, 46), (14, 46)], STEEL[1]); P(im, [(36, 46), (144, 46), (206, 214), (-20, 214)], '5b6d89'); P(im, [(56, 46), (124, 46), (160, 214), (20, 214)], '8a6a4a'); part(im, oval(90, 47, 30, 5), 'fce497')
    clock(im, 226, 48, 28, 2, f * 2); win(im, 280, 30, 494, 176, f, lit=.12); sill(im, 188, 262, W, 14); im.rect(0, 232, W, 68, '222838')
    scooter(im, 176, 262, .92); part(im, [(224, 158, 1), (246, 146), (282, 150), (292, 172), (286, 214), (268, 206), (248, 216), (232, 206)], VIOL[2]); part(im, [(270, 148), (282, 150), (292, 172), (286, 214), (272, 208)], VIOL[3])
    for a in (240, 262, 278):
        stroke(im, [(a, 150), (a - 2, 208)], INK, 2.4, 2.4)
    for b in (168, 188):
        stroke(im, [(228, b), (288, b)], INK, 2.4, 2.4)
    lena_back(im, 344, 58, .92); back(im, 444, 58, .98, SKINS[int(skin)]); 
    m = Man(im, npc_friend, 24, 116 + (0, 1, 2, 1)[f], .98, WHITE, tilt=16); t = Img(W, H); o = layer(npc_friend, m.x, m.y, .98, tilt=16, blink=True, mood='shut'); 
    im.rect(0, 254, 232, 46, '94432e'); lay(im, o, {(x, y) for x in range(W) for y in range(0, 246)}); im.rect(0, 254, 232, 3, 'cd8d59'); im.rect(0, 264, 232, 36, '6c2418')
    limb(im, (22, 232), (30, 262), (92, 246), .98, RED, SKINS[1], 'flat', -2); limb(im, (150, 232), (156, 264), (118, 250), .98, RED, SKINS[1], 'flat', 184, -1); z = (0, 4, 8, 12)[f]
    for i in range(3):
        stroke(im, [(150 + i * 15, 146 - i * 20 - z), (160 + i * 17, 146 - i * 20 - z), (150 + i * 15, 157 - i * 21 - z), (161 + i * 17, 157 - i * 21 - z)], 'b9d9f0', 3, 3)
    return im


def house(im, x0, y0, x1, y1, lit=None, c='161a26', cols=5, rows=5, o=None):
    P(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, o); w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for j in range(rows):
        for i in range(cols):
            a, b = x0 + (i + .25) * w, y0 + (j + .22) * h; P(im, [(a, b), (a + w * .5, b), (a + w * .5, b + h * .56), (a, b + h * .56)], 'fce497' if (i, j) == lit else '222838', o)


def s2(f=0):
    im = new(); tilesk(im, 240); o = win(im, 268, 16, 496, 206, f, mid=False, lit=0); house(im, 330, 54, 480, 206, (3, 1), o=o); rain(im, f, 206, 40, x0=268, x1=496, y0=16); sill(im, 216, 250, W, 14); im.rect(0, 240, W, 60, '222838'); part(im, oval(0, 0, 120, 90), '5b6d89')
    l = lena(im, 84, 8, 1.44, '', tilt=(-8, -5, 0, 0)[f], mirror=f < 2); l.head(talk=f in (2, 3), mood=None if f > 1 else 'flat'); im.rect(0, 262, W, 38, '94432e'); im.rect(0, 262, W, 3, 'cd8d59')
    mug(im, 178, 246, 1.35, YELL); steam(im, 176, 192, f, 34, n=1); bare(l, -1, (84, 276), (124, 232), 'flat', -10); bare(l, 1, (272, 276), (236, 236), 'flat', 192, -1); return im


def s3a(f=0):
    im = new(); o = win(im, 14, -14, 498, 256, f, mid=False, wet=False, lit=.3); t = Img(W, H)
    for x, y in o:                                          # запотевшее стекло: город едва виден
        c = im.px[y * W + x]; s = c if isinstance(c, str) else '%02x%02x%02x' % tuple(c[:3]); im.set(x, y, {'debd52': '8797b0', 'fce497': '8797b0', 'cd8d59': '7a8aa4', '161a26': '53647f'}.get(s, '5b6d89'))
    X = 'b9d9f0'; D = [(150, 226, 1), (150, 64, 1), (270, 64, 1), (270, 226, 1)]; stroke(im, D, X, 7, 7); stroke(im, [(140, 228), (282, 228)], X, 7, 7); part(im, oval(252, 150, 6, 6), X)
    P(im, [(174, 86), (246, 86), (246, 116), (174, 116)], '2f3749'); n = (1.6, 2.4, 3.2, 4)[f]; pts = [(172, 84), (248, 84), (248, 118), (172, 118), (172, 84)]; tip = pts[0]
    for i in range(4):
        u = max(0, min(1, n - i))
        if u:
            tip = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u); stroke(im, [pts[i], tip], X, 6, 6)
    drop(im, 210, 124 + f * 13, .8); stroke(im, [(210, 100), (210, 118 + f * 13)], '2f3749', 3, 3)
    k = 1.5; q = axis(0, 0, 208, k, -1)((56, -9))[0]; w = (tip[0] - q[0], tip[1] - q[1]); limb(im, (570, 330), (max(w[0] + 100, 440), 262), w, k, TEAL, SKINS[1], 'point', 208, -1, 'c03a5b', size=.8, bare=True); return im


def s3b(f=0):
    im = new(); tilesk(im, 200); P(im, [(150, 0), (362, 0), (420, 200), (92, 200)], '5b6d89'); lena(im, 166, 0, 1.24, tilt=5).head(mood='laugh'); im.rect(0, 178, W, 122, '94432e'); im.rect(0, 178, W, 3, 'cd8d59')
    x, y = 256, 170; part(im, oval(x, 292, 150, 14), '6c2418'); stroke(im, [(376, 196), (440, 194), (436, 256), (362, 262)], 'd6c0c7', 22, 20); o = part(im, [(x - 134, y, 1), (x + 134, y, 1), (x + 116, 282), (x + 92, 300, 1), (x - 92, 300, 1), (x - 116, 282)], 'eee2e6'); part(im, [(x + 60, y), (x + 134, y), (x + 116, 282), (x + 92, 300), (x + 50, 300)], 'c0a6ae', o); stroke(im, [(x - 112, y + 34), (x - 98, 286)], 'ffffff', 14, 8, o)
    part(im, oval(x, y, 134, 42), 'ffffff'); t = part(im, oval(x, y + 3, 120, 35), '94432e'); part(im, [(x - 120, y - 32), (x + 120, y - 32), (x + 120, y - 2), (x - 120, y - 2)], 'e3775c', t); part(im, [(x - 120, y - 32), (x + 120, y - 32), (x + 120, y - 17), (x - 120, y - 17)], 'c03a5b', t); part(im, oval(x, y - 2, 34, 22), 'fce497', t & {(a, b) for a in range(W) for b in range(0, int(y - 2))})
    for i in range(4):
        v = y + 5 + i * 8; w = 36 - i * 6 + (0, 8, 0, -6)[(f + i) % 4]; stroke(im, [(x - w, v), (x + w, v)], 'fce497' if i % 2 == 0 else 'e3775c', 4, 3, t)
    stroke(im, [(364, 176), (398, 70)], 'cd8d59', 4, 4); a, b = 400, 70      # бумажный зонтик
    z = [(a - 58, b + 28), (a - 6, b - 22), (a + 56, b - 8)]; o = part(im, [(a - 58, b + 28, 1), (a - 44, b - 6), (a - 6, b - 22), (a + 34, b - 22), (a + 56, b - 8, 1), (a + 30, b), (a + 6, b + 4), (a - 26, b + 14)], 'c03a5b'); part(im, [(a - 6, b - 22), (a + 34, b - 22), (a + 56, b - 8), (a + 30, b)], 'fce497', o); part(im, [(a - 6, b - 22), (a - 44, b - 6), (a - 58, b + 28), (a - 26, b + 14)], '8fe3a0', o); return im


def s3c(f=0):
    im = new('222838'); part(im, oval(420, 50, 26, 26), 'eee2e6'); part(im, oval(410, 44, 22, 22), '222838')
    P(im, [(36, 18), (392, 18), (392, H), (36, H)], '2f3749'); im.rect(28, 12, 372, 8, '415069')
    for i in range(4):
        for j in range(4):
            if i in (1, 2) and j in (1, 2):
                continue
            x, y = 54 + i * 86, 34 + j * 68; P(im, [(x - 4, y - 4), (x + 60, y - 4), (x + 60, y + 46), (x - 4, y + 46)], '415069'); P(im, [(x, y), (x + 56, y), (x + 56, y + 42), (x, y + 42)], '161a26'); im.rect(x + 26, y, 4, 42, '415069')
    part(im, oval(214, 146, 124, 96), '415069'); part(im, oval(214, 146, 108, 82), '6a5a50'); P(im, [(128, 90), (300, 90), (300, 206), (128, 206)], 'eee2e6'); o = P(im, [(136, 98), (292, 98), (292, 198), (136, 198)], 'fce497'); part(im, oval(214, 100, 60, 40), 'ffffff', o); im.rect(120, 206, 188, 9, 'd6c0c7')
    t = Img(W, H); lena_back(t, 170, 118, .6); back(t, 262, 122, .62, SKINS[1]); lay(im, tint(t, ('2a191c', '2a191c', '402b2f')), o); stroke(im, [(188, 182), (200, 172), (206, 156)], INK, 9, 7); part(im, [(202, 140), (220, 144), (218, 160), (200, 156)], INK); stroke(im, [(204, 140), (212, 134), (219, 143)], INK, 3, 3); stroke(im, [(218, 152), (226, 154)], INK, 4, 3); stroke(im, [(226, 154), (227, 172)], '94432e', (3, 2, 3, 2)[f], 2); P(im, [(219, 170), (236, 170), (234, 187), (221, 187)], INK); im.rect(136, 186, 156, 12, INK)
    on = f < 3; stroke(im, [(456, H), (456, 128), (436, 116)], '161a26', 7, 6); part(im, [(420, 112, 1), (446, 112, 1), (442, 124), (424, 124)], '161a26')
    if on:
        P(im, [(424, 124), (442, 124), (486, 288), (380, 288)], '6a5a50'); part(im, oval(433, 124, 8, 4), 'fce497')
        stroke(im, [(456, 288), (456, 128)], '161a26', 7, 7)
    im.rect(0, 286, W, 14, '161a26'); part(im, oval(440, 292, 44, 4), '6f82a0'); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
