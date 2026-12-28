"""Концовка «Своя жизнь»."""
from shots.friends import *  # noqa: F401, F403
from shots.ends import *  # noqa: F401, F403
from chars import palych_v, npc_bum, npc_mom


def s1(f=0, skin=1):
    im = new(); office(im); win(im, 366, 18, 484, 112, f); top(im, 132); q = rot(196, 178, -5); P(im, q((-112, -108), (116, -108), (116, 128), (-112, 128)), INK); P(im, q((-116, -112), (112, -112), (112, 124), (-116, 124)), 'ffffff'); a = q((-2, -96))[0]; say(im, 'ДОГОВОР', a[0], a[1], 5, INK, True, -5); a = q((-2, -52))[0]; say(im, '10 ЛЕТ', a[0], a[1], 8, '9e1e26', True, -5)
    for i in range(3):
        stroke(im, q((-96, 8 + i * 14), (90 - i * 22, 8 + i * 14)), 'c0a6ae', 3, 3)
    jar(im, 448, 226, 1.35, .3); d = (0, 3, 0, -3)[f]; sk = SKINS[int(skin)]; k = 1.45; w = aim((236 + d, 222), 212, k, 1, (62, 2)); sleeve_(im, (520, 440), (430, 330), w, k, HERO, CUFF); write(im, place(*w, 212, k, 1), sk, k, (GOLD, INK, 'ae6942')); return im


def s2(f=0, skin=1):
    im = new(); office(im); win(im, 20, 20, 110, 120, f); m = Man(im, palych_v, 176, 0, 1.4, BLACK, tilt=5).draw(mood='shock', talk=False); table(im, 212); k = 1.36; z = (0, 5, 0, -5)[f]; w = (150 + z * .5, 146); arm_(m, -1, (154, 246), w, k, ('ffffff', 'd6c0c7')); open_(im, place(*w, -94 + z, k, 1), m.sk, k); w = (352, 248); arm_(m, 1, (382, 264), w, k, ('ffffff', 'd6c0c7')); rest(im, place(*w, 176, k, 1), m.sk, k); part(im, oval(246, 264, 60, 12), '3a1a16'); badge_(im, 236, 246, .84, -8); k = 1.4; w = (130, 268); sleeve_(im, (-60, 400), (20, 316), w, k, HERO, CUFF); rest(im, place(*w, -14, k, 1), SKINS[int(skin)], k); return im


def s3(f=0, skin=1, lady=False):
    im = new(); bank(im, f, 160, sx=200, wet=False); P(im, [(324, 0), (512, 0), (512, 160), (324, 160)], '81b7e2'); part(im, oval(420, 40, 30, 30), 'fce497'); 
    for i in range(7):
        a = i * .32 + .5 + f * .03; P(im, [(420, 40), (420 + 300 * math.cos(a), 40 + 300 * math.sin(a)), (420 + 300 * math.cos(a + .12), 40 + 300 * math.sin(a + .12))], 'b9d9f0', {(x, y) for x in range(324, W) for y in range(160)})
    puff(im, 350 - f * 3, 26, 26, ('b9c4d4', '8797b0', '6f82a0')); puff(im, 480 + f * 2, 100, 14, ('ffffff', 'eee2e6', 'b9d9f0')); im.rect(0, 160, W, 140, '5b6d89'); im.rect(0, 160, W, 4, '8797b0'); part(im, oval(380, 236, 110, 24), '81b7e2'); part(im, oval(372, 232, 70, 10), 'b9d9f0'); hero_back(im, 256, 44, 1.3, SKINS[int(skin)], lady, f)
    for i in range(6 - f):
        drop(im, 40 + i * 83, (60 + i * 47 + f * 40) % 210, .7)
    return im


def ask(f=0, skin=1, fill=.5):
    im = new(); paperwall(im); win(im, 30, 18, 190, 136, f); table(im, 206); k = 1.5; w = (412, 206); sk = SKINS[int(skin)]; sleeve_(im, (610, 390), (512, 272), w, k, HERO, CUFF); q = place(*w, 200, k, 1); edge_back(im, q, sk, k); jar(im, 296, 246, 2.3, fill); edge_thumb(im, q, sk, k); glint(im, 262, 120, (0, 7, 12, 6)[f], 'ffffff'); return im


def bum(f=0, skin=1):
    """Ключ отдаёт герой."""
    im = new(); bank(im, f, 150, sx=430); im.rect(0, 150, W, 150, '415069'); bench(im, 40, 360, 210); m = Man(im, npc_bum, 90, 6, 1.4, BROWN, tilt=(3, 4, 5, 4)[f]).draw(talk=f in (1, 2)); k = 1.32; w = (142, 252); sleeve_(im, (126, 194), (96, 264), w, k, BROWN); rest(im, place(*w, -4, k, -1), m.sk, k); w = (324, 232); sleeve_(im, (232, 194), (270, 270), w, k, BROWN); open_(im, place(*w, -10, k, -1), m.sk, k); x, y = 396, 136 + (0, 2, 4, 2)[f]

    def key():
        p = oval(x, y, 14, 14); stroke(im, p + p[:1], GOLD, 7, 7); stroke(im, [(x, y + 14), (x, y + 60)], GOLD, 7, 7); im.rect(x - 14, y + 46, 14, 5, GOLD); im.rect(x - 11, y + 55, 11, 5, GOLD)
    k = 1.36; w = aim((x + 6, y - 13), 204, k, 1, (52, 4)); sleeve_(im, (620, 290), (536, 214), w, k, HERO, CUFF); pinch_(im, place(*w, 204, k, 1), SKINS[int(skin)], k, key); glint(im, x - 12, y - 2, (0, 6, 10, 5)[f], 'ffffff'); return im


def empty(f=0, skin=1):
    return ask(f, skin, .04)


def mom(f=0):
    im = new('ae6942'); 
    for x in range(0, W, 36):
        for y in range(x // 36 % 2 * 18, 214, 36):
            part(im, oval(x, y, 4, 4, 8), 'cd8d59')
    win(im, 372, 26, 480, 126, f); m = Man(im, npc_mom, 132, 4, 1.42, RED, tilt=-4).draw(talk=False, blink=f == 3); table(im, 214, ('ffffff', 'eee2e6', 'd6c0c7', 'c0a6ae', '997d84')); k = 1.36; w = (178, 246); sleeve_(im, (172, 194), (134, 262), w, k, RED); rest(im, place(*w, 4, k, -1), m.sk, k); w = (330, 208); sleeve_(im, (276, 194), (344, 270), w, k, RED); q = place(*w, -106, k, -1); edge_back(im, q, m.sk, k); at = phone(im, 316, 140, 48, 84, 6, 'f8a6b8'); edge_thumb(im, q, m.sk, k); a = at(.5, .5); heart(im, a[0], a[1], 9 + (0, 2, 4, 2)[f], 'c03a5b'); mug(im, 66, 250, 1.5); steam(im, 66, 194, f, 30); return im


def window(f=0):
    im = new(); city(im, 0, 0, W, 300, f, False, seed=14, lit=.6); r = random.Random(4)
    for i in range(24):
        x, y = r.randrange(W), (r.randrange(270) + f * 9) % 270; bill(im, x + (0, 5, 0, -5)[(f + i) % 4], y, i * 41 % 180 + (0, 8, 0, -8)[(f + i) % 4], .6 + y / 260)
    im.rect(0, 262, W, 38, '2f3749'); im.rect(0, 262, W, 3, '5b6d89')
    for i, x in enumerate((120, 230, 372)):
        bird(im, x, 284, 1.3, (1, -1, 1)[i], peck=(f + i) % 2)
    return im


def coin_(f=0):
    im = new('415069'); im.rect(0, 0, W, 90, '2f3749'); im.rect(0, 90, W, 5, '5b6d89'); part(im, oval(270, 214, 200, 44), '2f3749'); part(im, oval(262, 208, 150, 28), '5b6d89'); y = (120, 196, 176, 196)[f]; coin(im, 256, y, 20)
    if f % 2:
        p = oval(256, 214, 40, 10); stroke(im, p + p[:1], 'b9d9f0', 3, 3)
    bird(im, 116, 214, 2.4, 1, peck=f == 2); bird(im, 398, 210, 2.4, -1, peck=0); bird(im, 330, 130, 1.5, -1, peck=f % 2); return im


def last(f=0):
    im = new('d6c0c7'); im.rect(0, 0, W, 34, '5e6c37'); say(im, 'ОКНО 3', 256, 8, 4, 'ffecdb', True); P(im, [(60, 44), (452, 44), (452, 200), (60, 200)], '3c4a31'); o = P(im, [(68, 52), (444, 52), (444, 200), (68, 200)], 'b9c4d4')
    for x, w in ((96, 54), (330, 70)):
        t = Img(W, H); part(t, oval(x + w / 2, 104, 17, 20), '5b6d89'); part(t, [(x, 200, 1), (x + 4, 140), (x + w - 4, 140), (x + w, 200, 1)], '5b6d89'); lay(im, t, o)
    back(im, 236, 70, 1.24, SKINS[1], VIOL, ('e3775c', 'b86640', '94432e')); im.rect(0, 212, W, 88, '94432e'); im.rect(0, 212, W, 6, 'cd8d59'); jar(im, 398, 250, 1.6, 0); mug(im, 98, 252, 1.3); glint(im, 372, 166, (0, 6, 10, 5)[f], 'ffffff'); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'jar': ask, 'empty': empty, 'bum': bum, 'mom': mom, 'window': window, 'coin': coin_, 'last': last}
