"""Концовка «Начальник отдела»."""
from shots.friends import *  # noqa: F401, F403
from shots.ends import *  # noqa: F401, F403
from chars import npc_date_m


def knock(im, x, y, g, k, sk):
    """Кулак стучит в стекло костяшками к нам: четыре согнутых пальца рядом, большой — поперёк снизу."""
    q = place(x, y, g, k, -1); mass(im, q((-4, 6.5), (6, 11), (20, 15), (34, 14), (37, 2), (34, -11), (20, -13), (6, -10), (-4, -6.5)), sk, (), q((-4, -4), (8, -7), (22, -9), (34, -8), (34, -11), (20, -13), (6, -10), (-4, -6.5)))
    for v, u, r in ((-9, 32, 4.6), (-2.6, 35, 5.1), (4.4, 35.5, 5.2), (11, 33, 4.8)):
        digit(im, [p[:2] for p in q((u, v), (u - 9, v + .4), (u - 17, v + .8))], sk, r * k, (r - .7) * k)
    digit(im, [p[:2] for p in q((6, 10), (13, 9), (15, -2))], sk, 5 * k, 3.8 * k)


def bigmug(im, cx, y, R, h, txt, tea='80432e'):
    """Большая круглая кружка: (cx, y) — середина дна. Надпись отпечатана на боку: к краям буквы уже, строка прогнута по ободу."""
    e = R * .17; ring = oval(cx + R + 2, y - h * .5, R * .52, h * .29, 28); stroke(im, ring + ring[:1], 'c0a6ae', 15, 15); stroke(im, [(u - 1, v - 2) for u, v in ring[14:27]], 'eee2e6', 5, 5)
    o = part(im, [(cx - R, y - h, 1), (cx + R, y - h, 1), (cx + R - 1, y - 8), (cx + R - 8, y + 1), (cx, y + e * .55), (cx - R + 8, y + 1), (cx - R + 1, y - 8)], 'eee2e6')
    part(im, [(cx + R * .56, y - h, 1), (cx + R, y - h, 1), (cx + R, y + 9, 1), (cx + R * .5, y + 9, 1)], 'd6c0c7', o); part(im, [(cx + R * .86, y - h, 1), (cx + R, y - h, 1), (cx + R, y + 9, 1), (cx + R * .8, y + 9, 1)], 'c0a6ae', o); part(im, [(cx - R * .84, y - h, 1), (cx - R * .62, y - h, 1), (cx - R * .6, y + 6, 1), (cx - R * .8, y + 6, 1)], 'ffffff', o)
    part(im, oval(cx, y - h, R, e, 36), 'ffffff'); part(im, oval(cx, y - h + 1, R - 5, e - 3, 36), 'c0a6ae'); part(im, oval(cx, y - h + 2.5, R - 7, e - 4, 36), tea)
    g = Img(W, H); say(g, txt, 256, 20, 12, 'ffffff', True); xs = [i % W for i, p in enumerate(g.px) if p]; ys = [i // W for i, p in enumerate(g.px) if p]; a, b, t0, t1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1; A = .98; hh = R * .62
    for x in range(int(cx - R), int(cx + R) + 1):
        v = (x + .5 - cx) / R
        if abs(v) < math.sin(A):
            u = min(b - 1, int(a + (math.asin(v) + A) / (2 * A) * (b - a))); dy = e * (math.sqrt(1 - v * v) - .5)
            for j in range(int(hh)):
                if g.px[int(t0 + (j + .5) / hh * (t1 - t0)) * W + u]:
                    im.set(x, int(y - h * .5 - hh / 2 + j + dy), '9e1e26' if v < .55 else '820f0f')


def s1(f=0, skin=1):
    im = new('ae6942'); im.rect(0, 0, W, 300, 'cd8d59'); P(im, [(96, 0), (430, 0), (430, 300), (96, 300)], '6c2418'); P(im, [(108, 0), (418, 0), (418, 300), (108, 300)], '94432e')
    for y0, y1 in ((-20, 26), (182, 300)):
        P(im, [(134, y0), (392, y0), (392, y1), (134, y1)], '80432e')
    q = rot(262, 104, (-3, -3, -4, -3)[f]); P(im, q((-124, -46), (128, -46), (128, 50), (-124, 50)), INK); P(im, q((-128, -50), (124, -50), (124, 46), (-128, 46)), GOLD); P(im, q((-120, -42), (116, -42), (116, 38), (-120, 38)), 'fce497'); a = q((0, -28))[0]; say(im, 'НАЧАЛЬНИК', a[0], a[1], 5, '5b1018', True, -3)
    P(im, q((-84, 4), (80, 4), (80, 32), (-84, 32)), 'ffffff')
    for x0, x1 in ((-70, -22), (-12, 30), (40, 66)):
        stroke(im, q((x0, 19), (x1, 18)), '263b84', 9, 7)
    for u, v, d in ((-122, -46, -45), (118, -46, 45), (-122, 42, 45), (118, 42, -45)):
        a = q((u, v))[0]; z = rot(a[0], a[1], d); P(im, z((-24, -8), (24, -8), (24, 8), (-24, 8)), 'd6c0c7'); P(im, z((-24, -8), (24, -8), (24, -4), (-24, -4)), 'ffffff')
    part(im, oval(140, 222, 12, 12), GOLD); k = 1.45; w = aim((388, 148), 216, k, 1, (54, 5)); sleeve_(im, (610, 400), (546, 272), w, k, HERO, CUFF); point2(im, place(*w, 216, k, 1), SKINS[int(skin)], k); return im


def s2(f=0, skin=1):
    im = new(); office(im); win(im, 14, 20, 82, 116, f, False); im.rect(120, 14, 292, 12, STEEL[1]); P(im, [(128, 26), (404, 26), (404, 216), (128, 216)], 'ffffff')
    for i in range(6):
        im.rect(140, 56 + i * 26, 252, 1, 'd6c0c7')
    stroke(im, [(146, 40), (146, 204), (394, 204)], INK, 4, 4); d = f * 14; stroke(im, [(152, 190), (178, 172), (210, 178), (249 + d, 110 - d)], '5e6c37', 8, 7)
    # старый лист с падением — перевёрнут через верх
    part(im, [(128, 26, 1), (404, 26, 1), (404, 62), (330, 78), (128, 60)], CREAM); part(im, [(300, 26, 1), (404, 26, 1), (404, 62), (330, 78)], 'd6c0c7'); stroke(im, [(150, 34), (220, 42), (280, 54), (320, 70)], '9e1e26', 6, 5); table(im, 226); mug(im, 74, 262, 1.4)
    k = 1.4; w = aim((250 + d, 110 - d), 204, k, 1, (62, 2)); sleeve_(im, (590, 330), (468, 226), w, k, HERO, CUFF); write(im, place(*w, 204, k, 1), SKINS[int(skin)], k, (GOLD, INK, 'ae6942')); return im


def s3(f=0):
    im = new(); im.rect(0, 0, W, H, '94432e'); 
    for x in range(0, W, 64):
        im.rect(x, 0, 3, H, '80432e')
    P(im, [(86, 4), (426, 4), (426, 222), (86, 222)], 'd6c0c7'); o = P(im, [(98, 14), (414, 14), (414, 212), (98, 212)], '81b7e2'); t = Img(W, H); puff(t, 150 + f * 3, 60, 20, ('ffffff', 'eee2e6', 'b9d9f0')); puff(t, 370 + f * 2, 44, 16, ('ffffff', 'eee2e6', 'b9d9f0'))
    m = Man(t, npc_date_m, 166, 26, 1.34, GREEN, tilt=(4, 6, 5, 3)[f]).draw(talk=f in (1, 2)).hang('l'); P(t, [(236, 204), (274, 204), (270, 226), (240, 226)], GOLD); u = (0, 5, 0, 5)[f]; w = (354 - u * .4, 128 + u); sleeve_(t, (302, 192), (384, 214), w, 1.28, GREEN, (GREEN[0], GREEN[2])); knock(t, *w, -100, 1.28, m.sk); lay(im, t, o)
    for i in range(3):
        stroke(im, [(374, 108 - i * 13), (386, 105 - i * 17)], 'ffffff', 3, 2) if f % 2 else None
    im.rect(78, 214, 356, 14, 'eee2e6'); im.rect(78, 226, 356, 4, '997d84'); table(im, 254); P(im, [(20, 226), (70, 226), (70, 254), (20, 254)], GOLD); im.rect(20, 226, 50, 4, 'fce497'); return im


def warm(f=0, skin=1):
    im = new(); kettle(im); lamp(im, 256, 22, 70, RED); a = gosha(im, 20, 20, 1.3, tilt=5).head(mood='laugh' if f % 2 else None); b = lena(im, 326, 24, 1.28, '', tilt=-5).head(mood='laugh'); table(im, 214)
    d = (0, 3, 5, 3)[f]; bigmug(im, 252, 212 - d, 52, 112, 'БОСС'); k = 1.26; w = (70, 250); garm(a, -1, (24, 262), w); rest(im, place(*w, 4, k, -1), a.sk, k); w = (184, 206 - d); garm(a, 1, (170, 268), w); rest(im, place(*w, -14, k, -1), a.sk, k, a=2)
    w = (330, 202 - d); larm(b, -1, (376, 262), w); rest(im, place(*w, 190, k, 1), b.sk, k, 'c03a5b', a=1); w = (446, 254); larm(b, 1, (478, 240), w); rest(im, place(*w, 178, k, 1), b.sk, k, 'c03a5b'); at = phone(im, 330, 268, 36, 62, 78, 'f8a6b8'); a = at(.5, .5); heart(im, a[0], a[1], 9 + f % 2 * 2, 'c03a5b'); confetti(im, f, 34, 200); return im


def sad(f=0, skin=1, lady=False):
    im = new('161a26'); office(im, day=False); win(im, 28, 24, 150, 130, f, True); clock(im, 430, 54, 32, 11, 0); P(im, [(300, 96), (356, 96), (470, 220), (190, 220)], '80432e'); P(im, [(316, 96), (342, 96), (402, 220), (262, 220)], 'ae6942')
    stroke(im, [(420, 222), (420, 140), (362, 92)], STEEL[2], 6, 6); part(im, [(300, 104, 1), (318, 74), (350, 70), (366, 98, 1)], '5e6c37'); part(im, oval(330, 102, 22, 6), 'ffffff' if f != 3 else 'fce497'); hero_back(im, 174, 64, 1.22, SKINS[int(skin)], lady, f); table(im, 218)
    P(im, [(286, 176), (392, 176), (398, 224), (280, 224)], '222838'); P(im, [(292, 182), (386, 182), (390, 216), (288, 216)], '456fa6'); say(im, 'ВОSS', 339, 189, 4, 'ffffff', True); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'warm': warm, 'sad': sad}
