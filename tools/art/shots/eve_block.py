"""«Киборг-убийца»: зал и титр; киборг и чипсы; чипсина у рта; пакет во весь кадр; постер ночью."""
from shots.kino import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import npc_cyborg, npc_crunch


def brolly(im, x, y, k, c=RED, hold=True, up=True):
    q = rot(x, y, 0, k)
    if hold:
        stroke(im, q((0, -4), (0, 92)), INK, 5 * k)
    o = part(im, q((-78, 4, 1), (-66, -26), (-34, -48), (0, -56), (34, -48), (66, -26), (78, 4, 1), (52, -6), (26, 4, 1), (0, -6), (-26, 4, 1), (-52, -6)), c[1]); part(im, q((26, 4), (20, -30), (0, -56), (34, -48), (66, -26), (78, 4), (52, -6)), c[2], o); part(im, q((-26, 4), (-20, -30), (0, -56), (-34, -48), (-66, -26), (-78, 4), (-52, -6)), c[0], o); stroke(im, q((0, -56), (0, -66)), INK, 4 * k)


def s1(f=0):
    im = new(); drape(im, 0, 62); drape(im, 450, 512); o = screen(im, 74, 12, 438, 142, '5b1018'); part(im, oval(256, 76, 170, 74), '2a191c' if f != 2 else '3a1a16', o); say(im, 'КИБОРГ-', 256, 34, 9, 'ffecdb', True); say(im, 'УБИЙЦА', 256, 88, 9, 'c03a5b', True)
    for x in (50, 462):
        im.rect(x - 2, 0, 4, 150, GOLD)
    P(im, [(230, 150), (282, 150), (330, 300), (182, 300)], '222838'); rows(im, 164, 3, {(0, 3), (0, 4), (1, 2), (1, 3), (2, 2)}); P(im, [(222, 160), (290, 160), (340, 300), (172, 300)], '222838')
    P(im, [(232, 184), (282, 184), (274, 228), (240, 228)], STEEL[1]); P(im, [(266, 184), (282, 184), (274, 228), (262, 228)], STEEL[2]); part(im, oval(257, 184, 25, 6), '81b7e2'); drop(im, 257, (30, 80, 130, 168)[f], 1.1); return im


def cyb(im, x, y, k, f, o=None, red=False, wet=True):
    t = Img(W, H); m = Man(t, npc_cyborg, x, y, k, BLACK, tilt=-3).draw(talk=f in (1, 2), blink=red); c = (x + 124 * k, y + 104 * k); K = 1.02 * k; brolly(t, x + 122 * k, y + 14 * k, 1.05 * k, RED, False)
    w = hold_wrist(c, -106, K, 4); arm_(m, -1, (x - 6 * k, y + 170 * k), (x + 2 * k, y + 220 * k)); arm_(m, 1, (x + 150 * k, y + 176 * k), w, K); hold(t, c, -90, -106, K, SKINS[1], lambda: stroke(t, [(x + 122 * k, y + 10 * k), (x + 125 * k, y + 142 * k)], INK, 5 * k, 5 * k), 4); lay(im, t, o)
    return m


def chips(im, x, y, w, h, name='ЧИПСЫ', deg=0, ns=4):
    q = rot(x, y, deg); z = [(-w / 2 + i * w / 10, -h / 2 + (6 if i % 2 else 0), 1) for i in range(11)] + [(w / 2 - i * w / 10, h / 2 - (6 if i % 2 else 0), 1) for i in range(11)]
    o = part(im, q(*z), 'debd52'); P(im, q((w * .24, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (w * .3, h / 2)), 'cd8d59', o); stroke(im, q((-w * .4, -h * .4), (-w * .42, h * .4)), 'fce497', w * .07, w * .04, o); stroke(im, q((-w / 2, -h / 2 + 13), (w / 2, -h / 2 + 13)), 'ae6942', 2, 2, o)
    part(im, [(x + w * .44 * math.cos(i * .3), y + h * .17 * math.sin(i * .3) + 2) for i in range(21)], '9e1e26', o); a = q((0, 2))[0]; say(im, name, a[0], a[1] - ns * 2.5, ns, 'ffffff', True, deg)


def s2(f=0):
    im = new(); o = screen(im, 14, 10, 296, 196, '263b84'); t = Img(W, H); city(t, 14, 10, 296, 196, f, seed=7); lay(im, t, o); cyb(im, 48, 34, 1.14, f, o); im.rect(0, 206, W, 94, '161a26'); part(im, [(300, 0, 1), (330, 0, 1), (300, 300, 1), (240, 300, 1)], '161a26')
    seat(im, 432, 150, 190, 170); d = (0, 3, -3, 2)[f]
    # рука по запястье в пакете
    part(im, [(330 + d, 84, 1), (342 + d, 66), (392 + d, 58), (442 + d, 66), (454 + d, 84, 1)], '80432e'); k = 1.36; w = (432 + d, 50 + abs(d)); limb2(im, (620, 90), (520, 16), w, k, GREEN, False, 0, (GREEN[0], GREEN[2])); rest(im, place(*w, 140, k, -1), SKINS[1], k); chips(im, 392 + d, 168, 128, 176, deg=d * .6); 
    for i in range(3):
        stroke(im, [(314 - i * 11, 120 + i * -6), (306 - i * 12, 154), (314 - i * 11, 188 + i * 6)], 'fce497', 4, 2)
    for i in range(4):
        part(im, oval(372 + i * 17, 70 - (f * 7 + i * 9) % 26, 4, 3, 7), 'fce497')
    return im


def s3a(f=0):
    im = new('ae6942'); beams(im, 256, 90, 'debd52', f); beams(im, 256, 90, 'e3775c', f + 3, 7)
    for x in (56, 456):
        seat(im, x, 96, 128, 210); t = Img(W, H); back(t, x, 74, .98, SKINS[1], BLACK); lay(im, tint(t, ('2a191c', '3a1a16', '402b2f', '5b1018')))
    seat(im, 256, 56, 220, 250); m = Man(im, npc_crunch, 168, 14, 1.36, GREEN).draw(mood='shock', blink=False); k = 1.3; g = 212; u = place(0, 0, g, k, 1)((54, 4))[0]; w = (272 - u[0], 146 - u[1]); limb2(im, (318, 196), (368, 258), w, k, GREEN, False, 0, (GREEN[0], GREEN[2]))

    def chip():
        part(im, [(250, 142), (262, 128), (282, 132), (286, 148), (272, 158), (256, 154)], 'fce497'); stroke(im, [(258, 142), (270, 146), (280, 142)], 'debd52', 3, 2)
    pinch_(im, place(*w, g, k, 1), SKINS[1], k, chip); w = (206, 258); limb2(im, (194, 196), (150, 256), w, k, GREEN, False, 0, (GREEN[0], GREEN[2])); rest(im, place(*w, -4, k, -1), SKINS[1], k); return im


def s3b(f=0):
    im = new(); o = screen(im, 330, 8, 520, 130, '263b84'); t = Img(W, H); city(t, 330, 8, 512, 130, f, seed=7); lay(im, t, o); lay(im, layer(npc_cyborg, 372, 24, .9, talk=f in (1, 3)), o)
    d = (0, 4, -3, 3)[f]; k = 1.6; w = (408 + d, 196); limb2(im, (640, 330), (520, 262), w, k, GREEN, False, 0, (GREEN[0], GREEN[2]))
    edge_(im, place(*w, 192, k, 1), SKINS[1], k, lambda: chips(im, 186 + d, 170, 368, 330, 'МАКСИ', d * .3, 11)); say(im, 'ХРУМ', 52 + d, 44, 7, '9e1e26')
    for i, (x, y) in enumerate(((394, 40), (430, 150), (380, 180), (470, 120))):
        part(im, oval(x, y + (f * 6 + i * 5) % 18, 7, 5, 8), 'fce497')
    return im


def s3c(f=0):
    im = new(); paperwall(im, ('222838', '161a26')); P(im, [(152, 6), (362, 6), (362, 196), (152, 196)], '161a26'); o = P(im, [(158, 12), (356, 12), (356, 190), (158, 190)], '5b1018'); part(im, oval(256, 96, 90, 74), '820f0f', o); cyb(im, 184, 34, .98, 0, o, f % 2 == 1); say(im, 'КИБОРГ', 257, 168, 4, CREAM, True)
    if f % 2 == 0:
        for r, c in ((15, 'c03a5b'), (8, 'ffecdb')):
            glint(im, 232, 84, r, c)
    im.rect(0, 216, W, 84, '3a1a16'); im.rect(0, 216, W, 4, '6c2418'); P(im, [(226, 200), (290, 200), (280, 252), (236, 252)], STEEL[2]); P(im, [(270, 200), (290, 200), (280, 252), (264, 252)], STEEL[3]); part(im, oval(258, 200, 32, 8), '456fa6'); jar(im, 60, 220, .9, .3); plaid(im, [(398, 200, 1), (512, 186, 1), (512, 300, 1), (398, 300, 1)]); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b, '3c': s3c}
