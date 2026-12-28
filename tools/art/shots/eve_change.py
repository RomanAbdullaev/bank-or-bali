"""«Лишняя сдача»: стойка со спины; гора монет; две чашки и жемчужина; лицо в кофе."""
from shots.cafe import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_barista


def s1(f=0, skin=1, lady=False):
    im = new(); panels(im, 190); night(im, 196, 14, 316, 92, f); im.rect(0, 186, W, 114, '94432e'); im.rect(0, 186, W, 5, 'cd8d59')
    for x in range(20, W, 62):
        im.rect(x, 198, 3, 102, '80432e')
    P(im, [(186, 112), (330, 112), (330, 186), (186, 186)], STEEL[1]); P(im, [(186, 112), (330, 112), (330, 122), (186, 122)], STEEL[0]); P(im, [(316, 112), (330, 112), (330, 186), (316, 186)], STEEL[2]); im.rect(196, 128, 110, 14, INK)
    for i, x in enumerate((216, 270)):
        P(im, [(x - 14, 142), (x + 14, 142), (x + 10, 152), (x - 10, 152)], STEEL[3]); stroke(im, [(x, 152), (x, 164)], '3a1a16', 3, 3); P(im, [(x - 13, 164), (x + 13, 164), (x + 10, 184), (x - 10, 184)], 'ffffff'); puff(im, x + 8 + f * 2, 108 - i * 10 - f * 3, 22, ('eee2e6', 'd6c0c7', 'c0a6ae'))
    for i, c in enumerate(('c03a5b', 'debd52', '8fe3a0')):
        part(im, oval(322 - 0, 134 + i * 14, 3, 3, 8), c)
    tank(im, 364, 88, 130, 94, f, .25, k=.86); hero_back(im, 96, 42, 1.36, SKINS[int(skin)], lady, f); return im


def s2(f=0):
    im = new(); panels(im, 214); tank(im, 16, 84, 106, 84, f, .3, k=.8); night(im, 398, 26, 494, 108, f); m = Man(im, npc_barista, 124, 4, 1.42, WHITE, tilt=5).draw(talk=f in (1, 2), blink=f == 3); im.rect(0, 212, W, 88, '94432e'); im.rect(0, 212, W, 5, 'cd8d59'); part(im, oval(376, 240, 104, 18), '3a1a16'); part(im, oval(374, 234, 104, 18), 'eee2e6'); part(im, oval(374, 232, 88, 13), 'd6c0c7')
    for r, n in ((0, 8), (1, 6), (2, 5), (3, 3), (4, 1)):
        for i in range(n):
            coin(im, 374 + (i - (n - 1) / 2) * 20, 228 - r * 14, 12)
    x = 466 + f * 9; coin(im, x, 254, 11, s=None); P(im, [(x - 3, 246), (x + 3, 246), (x + 3, 262), (x - 3, 262)], 'ae6942') if f % 2 else None; k = 1.36; C = (WHITE[0], WHITE[2]); w = (180, 248); limb2(im, (166, 188), (128, 254), w, k, WHITE, False, 0, C); rest(im, place(*w, 2, k, -1), m.sk, k)
    # кладёт монету на горку
    g = -14; u = place(0, 0, g, k, 1)((54, 4))[0]; w = (330 - u[0], 174 - u[1] - (0, 3, 5, 2)[f]); limb2(im, (276, 188), (280, 254), w, k, WHITE, False, 0, C); pinch_(im, place(*w, g, k, 1), m.sk, k, lambda: coin(im, w[0] + u[0] + 5, w[1] + u[1], 12)); return im


def s3a(f=0):
    im = new(); panels(im, 176); part(im, oval(256, 96, 200, 90), '4a3050'); tank(im, 172, 28, 168, 126, f, 1, True, 1.25); im.rect(0, 176, W, 124, '94432e'); im.rect(0, 176, W, 5, 'cd8d59'); top_ = 0; cupc(im, 128, 246, 1.55, f=f); k = 1.45; w = (442, 243); limb2(im, (640, 110), (560, 214), w, k, WHITE, False, 0, (WHITE[0], WHITE[2])); x, y = 330, 169

    def second():
        cupc(im, 330, 248, 1.55, True, f); part(im, [(x + 1, y + 7, 1), (x - 17, y - 1), (x - 8, y - 6), (x - 1, y - 2), (x + 9, y - 6), (x + 15, y - 1)], '94432e')
    edge_(im, place(*w, 186, k, 1), SKINS[1], k, second); return im


def s3b(f=0, lady=False):
    im = new(); top(im, 0); part(im, oval(238, 128, 190, 126), '3a1a16'); part(im, oval(230, 120, 188, 124), 'eee2e6'); part(im, oval(230, 120, 176, 114), '81b7e2'); part(im, oval(230, 120, 168, 108), 'ffffff'); part(im, oval(240, 124, 116, 98), 'd6c0c7'); part(im, oval(236, 118, 116, 98), 'ffffff'); o = part(im, oval(238, 122, 104, 86), '3a1a16'); part(im, oval(232, 116, 96, 78), '4a2620', o)
    d = (0, 3, 0, -3)[f]; t = Img(W, H); hero_back(t, 238 + d, 62, 1.0, SKINS[1], lady, f, False); lay(im, tint(t, ('6c2418', '80432e', '80432e', '94432e')), o); r = 60 + f * 10; p = oval(238, 122, r, r * .82, 30); stroke(im, p + p[:1], '6c2418', 2, 2, o); part(im, oval(176, 78, 16, 8), 'b86640', o)
    for i, (x, y) in enumerate(((88, 170), (104, 188), (78, 192), (122, 204), (96, 212), (116, 178))):
        coin(im, x, y, 14)
    tank(im, 446, 90, 90, 118, f, 0, k=.95, tag=False); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
