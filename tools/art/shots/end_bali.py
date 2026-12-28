"""Концовка «Сказочный Бали»."""
from shots.friends import *  # noqa: F401, F403
from shots.ends import *  # noqa: F401, F403
from chars import npc_mom

SHIRT = ('ffecdb', 'e3775c', '9e1e26', '5b1018')


def coco(im, x, y, k=1.0):
    o = part(im, oval(x, y, 34 * k, 32 * k), '80432e'); part(im, oval(x - 8 * k, y + 2 * k, 20 * k, 24 * k), '94432e', o); part(im, oval(x, y - 24 * k, 24 * k, 8 * k), 'ffffff'); part(im, oval(x, y - 24 * k, 18 * k, 5 * k), 'eee2e6'); stroke(im, [(x + 4 * k, y - 24 * k), (x + 16 * k, y - 62 * k), (x + 32 * k, y - 66 * k)], 'c03a5b', 6 * k, 5 * k)


def s1(f=0, skin=1):
    im = new(); shore(im, f, y=120); palm(im, 26, 250, 2.0, '3c4a31', f); palm(im, 494, 250, 1.8, '3c4a31', f); d = (0, 3, 5, 3)[f]; sk = SKINS[int(skin)]
    part(im, [(20, 118, 1), (120, 188 + d), (256, 212 + d), (392, 190 + d), (494, 118, 1), (420, 226 + d), (256, 256 + d), (92, 224 + d)], 'c03a5b'); stroke(im, [(20, 120), (120, 190 + d), (256, 214 + d), (392, 192 + d), (494, 120)], 'ffecdb', 6, 6)
    for s in (-1, 1):                                       # ноги героя к морю
        x = 256 + 34 * s; stroke(im, [(x + 8 * s, 300), (x, 216 + d)], sk[1], 34, 26); stroke(im, [(x + 14 * s, 300), (x + 7 * s, 218 + d)], sk[2], 12, 8); part(im, [(x - 15, 214 + d), (x - 14, 178 + d), (x - 4, 166 + d), (x + 9, 168 + d), (x + 15, 184 + d), (x + 13, 216 + d)], sk[1]); part(im, [(x + 6, 168 + d), (x + 15, 184 + d), (x + 13, 216 + d), (x + 5, 216 + d)], sk[2])
        for i in range(4):
            part(im, oval(x - 11 * s + i * 7 * s, 168 + d + i * 3, 5 - i * .6, 6 - i * .6, 10), sk[1]); part(im, oval(x - 11 * s + i * 7 * s, 165 + d + i * 3, 2.6, 2.4, 8), sk[0])
    k = 1.25; c = (398, 154 + d); w = hold_wrist(c, 212, k, 18); limb2(im, (560, 330), (512, 262), w, k * 1.15, sk, light=(-.6, -.8)); hold(im, c, -84, 212, k, sk, lambda: coco(im, 392, 150 + d, .8), 18); return im


def s2(f=0, skin=1):
    im = new(); shore(im, f, y=86); part(im, oval(90, 236, 60, 10), 'debd52'); coco(im, 92, 208, 1.1); d = (0, 2, 0, -2)[f]; k = 1.6; sk = SKINS[int(skin)]; w = (392 + d, 216); limb2(im, (600, 380), (500, 276), w, k * 1.1, sk, light=(-.5, -.85)); q = place(*w, 204, k, 1); edge_back(im, q, sk, k); at = phone(im, 282 + d, 128, 150, 232, 5, '222838'); a = at(.5, .1); say(im, 'ЧЕСТНОБАНК', a[0], a[1], 2, 'ffffff', True, 5); P(im, [at(.08, .24), at(.92, .24), at(.92, .62), at(.08, .62)], '9e1e26'); a = at(.5, .3); say(im, 'КАРТА', a[0], a[1], 4, 'ffffff', True, 5); a = at(.5, .46); say(im, 'ЗАКРЫТА', a[0], a[1], 3, 'ffecdb', True, 5); a = at(.5, .74); say(im, 'ЦБ', a[0], a[1], 5, 'debd52', True, 5)
    edge_thumb(im, q, sk, k)
    if f % 2:
        for s in (-1, 1):
            stroke(im, [(282 + 92 * s, 60), (282 + 104 * s, 84), (282 + 92 * s, 108)], 'ffffff', 4, 2)
    return im


def s3(f=0, skin=1, lady=False):
    im = new(); shore(im, f, True, 146); palm(im, 54, 262, 2.1, '161a26', f); part(im, [(210, 300, 1), (214, 262), (300, 262), (304, 300, 1)], '2a191c'); t = Img(W, H); hero_back(t, 340, 96, 1.16, SKINS[int(skin)], lady, f, coat=SHIRT); lay(im, t)
    for x, y in ((150, 62), (184, 48), (396, 58)):
        e = (4, 0, -3, 0)[f]; stroke(im, [(x - 10, y - e), (x, y), (x + 10, y - e)], '161a26', 3, 2)
    return im


def warm(f=0, skin=1):
    im = new(); shore(im, f, True, 116); sk = SKINS[int(skin)]; k = 1.5; w = (34, 226); sleeve_(im, (-90, 400), (-34, 292), w, k, HERO, CUFF); q = place(*w, -24, k, -1); edge_back(im, q, sk, k); P(im, [(74, 6), (438, 6), (438, 236), (74, 236)], INK); o = P(im, [(86, 18), (426, 18), (426, 224), (86, 224)], 'cd8d59'); t = Img(W, H); im.rect(86, 18, 340, 60, 'debd52')
    gosha(t, 80, 60, .98, tilt=4).head(mood='laugh' if f % 2 else None); lena(t, 302, 62, .96, 'r', tilt=-4).head(mood='laugh'); m = Man(t, npc_mom, 186, 44, 1.08, RED).draw(talk=f in (1, 2)); z = (0, 7, 0, -7)[f]; v = (322 + z * .5, 132); sleeve_(t, (274, 178), (332, 206), v, 1.02, RED, (RED[0], RED[2])); open_(t, place(*v, -88 + z, 1.02, -1), m.sk, 1.02); lay(im, t, o)
    edge_thumb(im, q, sk, k); q = rot(462, 238, 0, 1.2); part(im, q((-26, 14), (-30, -4), (-14, -22), (0, -26), (14, -22), (30, -4), (26, 14), (0, 22)), 'f8a6b8')
    for u in (-16, -6, 6, 16):
        stroke(im, q((u * .4, 18), (u * 1.2, -18)), 'c03a5b', 2.5, 2)
    return im


def sad(f=0, skin=1, lady=False):
    im = new(); shore(im, f, True, 130); palm(im, 470, 262, 1.9, '161a26', f)
    for x, c in ((120, '9e1e26'), (300, '415069')):          # два шезлонга, один пустой
        P(im, [(x, 214), (x + 108, 214), (x + 112, 226), (x - 2, 226)], c); P(im, [(x, 214), (x - 26, 150), (x - 14, 146), (x + 16, 214)], c); stroke(im, [(x + 14, 226), (x + 8, 258)], INK, 5); stroke(im, [(x + 94, 226), (x + 100, 258)], INK, 5)
    hero_back(im, 128, 88, .92, SKINS[int(skin)], lady, f, coat=SHIRT); at = phone(im, 348, 200, 56, 30, 0, '456fa6' if f % 2 == 0 else '263b84'); a = at(.5, .2); say(im, '0', a[0], a[1], 3, 'ffffff', True); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'warm': warm, 'sad': sad}
