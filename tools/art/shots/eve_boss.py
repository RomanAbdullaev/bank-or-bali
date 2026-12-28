"""«Последний ряд»: луч фонарика; Палыч и Снежаночка; белый как билет; из последнего ряда."""
from shots.kino import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.lunch_diplo import case
from chars import npc_snezh, palych_v, npc_cyborg


def pair(im, f, shock=False):
    for x in (130, 386):
        seat(im, x, 46, 238, 260)
    P(im, [(0, 0), (0, 0), (0, 0)], INK); a = Man(im, palych_v, 60, 10, 1.36, BLACK, tilt=0 if shock else 6).draw(mood='shock' if shock else 'laugh'); b = Man(im, npc_snezh, 282, 14, 1.34, PINK, tilt=(0, 3, 5, 3)[f] if shock else -5, nail='c03a5b').draw(props=False, talk=f in (1, 2), mood='sweet' if shock else 'sly'); return a, b


def s1(f=0):
    im = new('161a26')
    for j in range(3):
        for i in range(5):
            x = 52 + i * 104 + j % 2 * 50; seat(im, x, 10 + j * 74, 92, 90, ('222838', '1c2130', '191d2a', '161a26'))
    c = ((106, 112), (256, 106), (392, 122), (250, 128))[f]; r = 78; o = set(mask(im, oval(c[0], c[1], r, r))); t = Img(W, H); t.rect(0, 0, W, H, '3a1a16')
    for j in range(3):
        for i in range(5):
            seat(t, 52 + i * 104 + j % 2 * 50, 10 + j * 74, 92, 90)
    corn(t, 104, 108, 1.4); part(t, oval(258, 122, 58, 11), BROWN[2]); part(t, [(226, 120, 1), (230, 92), (246, 84), (258, 89), (272, 84), (286, 92), (290, 120, 1)], BROWN[1]); P(t, [(227, 110), (289, 110), (290, 120), (226, 120)], INK)
    P(t, [(338, 98), (446, 98), (446, 162), (338, 162)], INK); P(t, [(342, 102), (442, 102), (442, 158), (342, 158)], '94432e'); P(t, [(342, 102), (442, 102), (442, 112), (342, 112)], 'b86640'); stroke(t, [(374, 98), (374, 84), (410, 84), (410, 98)], INK, 7, 7)
    for x in (360, 414):
        P(t, [(x, 122), (x + 12, 122), (x + 12, 134), (x, 134)], GOLD)
    lay(im, t, o); p = oval(c[0], c[1], r, r); stroke(im, p + p[:1], 'fce497', 3, 3); return im


def s2(f=0):
    im = new('263b84'); a, b = pair(im, f); k = 1.3; v = (206, 192); w = (308, 186); limb2(im, (194, 190), (182, 266), v, k, palych_v.CLOTH, False, 0, ('ffffff', 'd6c0c7')); limb2(im, (350, 190), (346, 262), w, k, PINK, False, 0, (PINK[0], PINK[2])); bucket(im, 256, 300, 96, 92); heap(im, 256, 212, 48, 28, .9, 4)
    # его ладонь накрыла её
    rest(im, place(*w, 178, k, -1), b.sk, k, 'c03a5b'); rest(im, place(*v, -2, k, 1), a.sk, k)
    for i, x in enumerate((222, 240, 262, 284, 296)):
        corn(im, x, 210 + i % 2 * 3, .95)
    y = 134 - f * 6; part(im, [(256, y + 14, 1), (240, y - 3), (248, y - 13), (256, y - 6), (264, y - 13), (272, y - 3)], 'c03a5b'); return im


def s3a(f=0):
    im = new('d6e4ee'); beams(im, 256, 60, 'ffffff', f); a, b = pair(im, f, True); x, y, k = a.x, a.y, a.k
    # Палыч побелел: лицо выцвело до билетной бумаги
    W_ = {'ffecdb': 'ffffff', 'ffe5ce': 'ffffff', 'ffc6b5': 'ffffff', 'f8a691': 'eee2e6', 'e3775c': 'd6c0c7', 'd78579': 'c0a6ae', 'cb7053': 'c0a6ae', 'f8a6b8': 'eee2e6'}; from pix import rgb
    T = {rgb(c)[:3]: rgb(v) for c, v in W_.items()}
    for v in range(int(y), int(y + 100 * k)):
        for u in range(int(x), int(x + 128 * k)):
            if 0 <= u < 246 and 0 <= v < H:
                c = im.px[v * W + u]
                if c and c[:3] in T:
                    im.set(u, v, T[c[:3]])
    k = 1.3; pale = ('ffffff', 'eee2e6', 'c0a6ae', '997d84'); limb2(im, (204, 190), (226, 256), (214, 330), k, palych_v.CLOTH, False); w = (132, 238); limb2(im, (112, 190), (88, 262), w, k, palych_v.CLOTH, False, 0, ('ffffff', 'd6c0c7')); rest(im, place(*w, -24, k, -1), pale, k)
    g = (-84, -96, -106, -94)[f]; w = (470, 134); limb2(im, (412, 190), (470, 236), w, k, PINK, False, 0, (PINK[0], PINK[2])); open_(im, place(*w, g, k, -1), b.sk, k, 'c03a5b'); r = (318, 262); limb2(im, (348, 192), (364, 262), r, k, PINK, False, 0, (PINK[0], PINK[2]))
    for i in range(12):
        u = i * 47 % 240 + 130; v = 30 + i * 53 % 190; corn(im, u, v + (0, 2, 3, 2)[(f + i) % 4], 1.3)
    bucket(im, 252, 312, 88, 76); rest(im, place(*r, 186, k, 1), b.sk, k, 'c03a5b'); return im


def s3b(f=0):
    im = new('161a26'); P(im, [(20, 0), (492, 0), (412, 150), (100, 150)], '222838'); o = P(im, [(34, 0), (478, 0), (404, 140), (108, 140)], '81b7e2' if f != 2 else 'b9d9f0'); lay(im, layer(npc_cyborg, 172, -12, 1.3, talk=f in (1, 2)), o); drape(im, 0, 26, 170); drape(im, 486, 512, 170)
    im.rect(0, 150, W, 150, '222838')
    for i in range(12):
        seat(im, 22 + i * 43, 158, 38, 40)
    part(im, oval(256, 150, 8, 10), INK); part(im, [(242, 172, 1), (244, 162), (256, 158), (268, 162), (270, 172, 1)], '5b6d89')
    for i in range(8):
        seat(im, 30 + i * 66, 190, 60, 60, ('9e1e26', '820f0f', '5b1018', '3a1a16'))
    P(im, [(0, 256), (512, 250), (512, 300), (0, 300)], '161a26')
    t = Img(W, H); back(t, 360 + (0, 1, 2, 1)[f], 128, .98, SKINS[1], BLACK); back(t, 430 - (0, 1, 2, 1)[f], 134, .94, SKINS[1], BLACK); lay(im, tint(t, ('161a26', '161a26', '222838', '2f3749'))); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
