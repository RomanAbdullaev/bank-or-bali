"""Неделя 1 за обедом: вторая котлета, дом без окон, застывшая ложка, счёты у тарелки, конверт под подносом."""
from shots.food import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import ilya, npc_lesha, npc_masha, npc_rimma, npc_tolik, npc_kirill, valya
from shots.canteen import poster
from shots.lunch_rumor import counter, wall
from shots.smoke import cap


def room(im, p=360):
    wall(im)
    if p:
        poster(im, p, 6, .74)
    im.rect(0, 178, W, 122, '6c2418')


def s1(f=0):
    im = new(); wall(im); m = Man(im, valya, 60, 0, 1.46, GREY, tilt=-5).draw(talk=f in (1, 2)); counter(im, 200)
    dish(im, 356, 226, 104, .3); part(im, oval(318, 214, 42, 15, 14, 1), 'debd52'); part(im, oval(314, 211, 34, 10, 14, 1), 'fce497'); patty(im, 390, 216, 34, 13)
    y = 156 + (0, 5, 10, 5)[f]; part(im, [(340, y + 12), (412, y + 14), (408, y + 22), (344, y + 20)], STEEL[0]); patty(im, 378, y + 5, 34, 13, 5); steam(im, 380, y - 10, f, 40)
    k = 1.4; h = (290, y + 5); w = hold_wrist(h, -52, k, 7); sleeve_(im, (208, 188), (222, 272), w, k, GREY); hold(im, h, 10, -52, k, m.sk, lambda: stroke(im, [(248, y - 3), (348, y + 14)], STEEL[0], 9, 8), 7)
    return im


def s2(f=0):
    im = new(); room(im, 380); m = Man(im, npc_tolik, 74, 4, 1.42, BLACK, tilt=10).draw(talk=f in (1, 2), badge=False); cap(im, m.x, m.y, m.k, m.tilt, 0, 4, 4); table(im, 206); k = 1.36; w = (256, 224); sleeve_(im, (218, 188), (206, 270), w, k, BLACK); v = place(*w, -5, k, -1); edge_back(im, v, m.sk, k)
    q = rot(376, 206, -5); P(im, q((-84, -46), (90, -46), (90, 50), (-84, 50)), INK); o = P(im, q((-88, -50), (86, -50), (86, 46), (-88, 46)), 'ffffff'); 
    for p in (((-48, 34), (-48, -10), (48, -10), (48, 34), (-48, 34)), ((-58, -8), (0, -40), (58, -8)), ((-12, 34), (-12, 6), (12, 6), (12, 34))):
        for a, b in zip(p, p[1:]):
            stroke(im, q(a, b), '456fa6', 4, 4, o)
    edge_thumb(im, v, m.sk, k); w = (112, 236); sleeve_(im, (112, 188), (62, 252), w, k, BLACK); rest(im, place(*w, 0, k, -1), m.sk, k)
    return im


def s3(f=0):
    im = new(); room(im, 0)
    for c, x, y, k, cl, mi in ((npc_kirill, -34, 48, 1.06, BLACK, True), (npc_masha, 410, 44, 1.06, GREEN, True)):
        Man(im, c, x, y, k, cl, tilt=-9 if x < 0 else 9, mirror=mi).draw(**({'props': False} if c is npc_kirill else {'mood': 'side'}))
    m = Man(im, npc_lesha, 166, 2, 1.42, SKY).draw(props=False, mood='clench', blink=f == 3); table(im, 210)
    dish(im, 246, 236, 74, .26); part(im, oval(246, 234, 52, 11), '9e1e26'); part(im, oval(236, 232, 26, 5), 'c03a5b')
    k = 1.35; w = aim((324, 168), 214, k, 1, (54, 4)); sleeve_(im, (308, 186), (394, 264), w, k, SKY); stroke(im, [(348, 160), (286, 178)], STEEL[0], 6, 6); part(im, oval(274, 180, 17, 9), STEEL[0]); part(im, oval(274, 178, 13, 6), '9e1e26'); y = 190 + (0, 8, 18, 30)[f]; part(im, [(270, y - 5), (274, y), (270, y + 5), (266, y)], '9e1e26')
    pinch_(im, place(*w, 214, k, 1), m.sk, k, lambda: stroke(im, [(350, 159), (290, 177)], STEEL[0], 6, 6)); w = (164, 236); sleeve_(im, (204, 186), (138, 254), w, k, SKY); rest(im, place(*w, 2, k, -1), m.sk, k)
    for i in range(3):
        for x, s in ((112, -1), (410, 1)):
            stroke(im, [(x + 9 * i * s, 120 + i * 14), (x + (9 * i + 22) * s, 120 + i * 14)], 'fce497', 3, 1)
    return im


def s4(f=0):
    im = new(); room(im, 0); m = Man(im, npc_rimma, 26, 0, 1.5, RED, tilt=5, nail='c03a5b').draw(props=False, talk=f in (1, 2)); table(im, 214)
    dish(im, 70, 244, 58, .24); patty(im, 70, 240, 32, 10)
    P(im, [(274, 78), (496, 78), (500, 236), (270, 236)], '3a1a16'); P(im, [(278, 82), (492, 82), (496, 232), (274, 232)], '94432e'); P(im, [(290, 94), (480, 94), (483, 220), (287, 220)], CREAM)
    n = (3, 7, 2, 5, 8)
    for i in range(5):
        y = 106 + i * 24; im.rect(288, y, 194, 3, STEEL[2])
        for j in range(10):
            v = n[i] + (f % 2 if i == 2 else 0); x = 298 + j * 14 + (44 if j >= v else 0); o = part(im, [(x - 6, y + 1), (x - 3, y - 8), (x + 3, y - 8), (x + 6, y + 1), (x + 3, y + 10), (x - 3, y + 10)], '2a191c' if j in (4, 5) else '9e1e26'); stroke(im, [(x - 3, y - 4), (x - 2, y + 2)], '6a4d58' if j in (4, 5) else 'c03a5b', 2, 2, o)
    k = 1.42; w = aim((302, 156 + (0, 4, 0, -3)[f]), -16, k, 1); sleeve_(im, (178, 192), (206, 276), w, k, RED); point2(im, place(*w, -16, k, 1), m.sk, k, 'c03a5b')
    return im


def s5(f=0):
    im = new(); room(im, 372); m = Man(im, ilya, 100, 4, 1.46, GREEN).draw(blink=f == 2, talk=f in (1, 3)); table(im, 208)
    q = rot(398, 236, -8); P(im, q((-60, -18), (56, -18), (56, 18), (-60, 18)), GOLD); stroke(im, q((-60, -18), (0, 6), (56, -18)), 'ae6942', 3)
    k = 1.4; w = (138, 232); sleeve_(im, (138, 190), (94, 272), w, k, GREEN); v = place(*w, -8, k, -1); edge_back(im, v, m.sk, k)
    P(im, [(186, 204), (404, 204), (424, 242), (170, 242)], '3a1a16'); P(im, [(184, 200), (402, 200), (422, 236), (168, 236)], STEEL[2]); P(im, [(196, 204), (392, 204), (406, 230), (186, 230)], STEEL[1])
    dish(im, 268, 216, 52, .22); patty(im, 286, 212, 22, 8); part(im, oval(248, 212, 24, 7), 'fce497'); compote(im, 364, 228, .95, f)
    edge_thumb(im, v, m.sk, k)
    glint(im, 444, 222, (0, 5, 8, 4)[f], 'fce497')
    return im


SHOTS = {'1': s1, '2': s2, '3': s3, '4': s4, '5': s5}
