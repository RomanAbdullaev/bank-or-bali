"""Намёк на турагентов: под стеклом раздачи среди ценников — выцветшая открытка с пальмой."""
from shots.food import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from chars import valya
from shots.lunch_rumor import wall
from shots.lunch_pavlych import palm


def draw(f=0):
    im = new(); wall(im); m = Man(im, valya, 40, -4, 1.42, GREY, tilt=9, mirror=True).draw(talk=f in (1, 2))
    im.rect(0, 160, W, 140, STEEL[1]); im.rect(0, 160, W, 5, STEEL[0]); P(im, [(20, 176), (492, 176), (512, 252), (0, 252)], STEEL[2]); o = P(im, [(26, 180), (486, 180), (504, 248), (8, 248)], 'b9c4d4')
    for x, y, s in ((38, 204, '80'), (100, 204, '120'), (440, 204, '200')):
        P(im, [(x, y), (x + 54, y), (x + 54, y + 28), (x, y + 28)], CREAM); say(im, s, x + 28, y + 8, 3, INK, True)
    q = rot(296, 214, -4); P(im, q((-74, -36), (74, -36), (74, 38), (-74, 38)), CREAM); c = P(im, q((-68, -30), (68, -30), (68, 32), (-68, 32)), 'fce497'); P(im, q((-68, 2), (68, 2), (68, 18), (-68, 18)), '81b7e2', c); part(im, oval(334, 196, 9, 9, 12), 'ffffff', c); palm(im, 270, 244, .4, '5e6c37', f, c)
    for x in (380, 402):
        stroke(im, [(x, 182), (x - 26, 246)], 'ffffff', 5, 5, o)
    d = (0, 10, 18, 9)[f]; w = (262 + d, 164); part(im, [(300 + d, 168), (330 + d, 156), (380 + d, 162), (376 + d, 176), (320 + d, 180)], 'c03a5b'); k = 1.36; sleeve_(im, (184, 178), (196, 220), w, k, GREY); rest(im, place(*w, 6, k, 1), m.sk, k); return im


SHOTS = {'': draw}
