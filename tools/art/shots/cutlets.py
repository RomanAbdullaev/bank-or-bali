"""Последняя котлета: вилка, нож, тарелка, цвета рукавов."""
from planes import stroke
from shots.body import axis
from shots.common import SKINS, part

W, H = 512, 300
SK = SKINS[1]
M0, M1, M2 = 'ffffff', 'd6c0c7', '997d84'
R0, R1, R2, R3 = 'c03a5b', '9e1e26', '820f0f', '5b1018'
S0, S1, S2, S3 = '8797b0', '5b6d89', '415069', '2f3749'
RED, HERO, GREY = (R0, R1, R2, R3), (S0, S1, S2, S3), ('c0a6ae', '997d84', '6a4d58', '402b2f')


def fork(im, x, y, deg, k=1.0, n=96):
    """Вилка: (x, y) — концы зубцов, deg — куда смотрят, n — длина."""
    q = axis(x, y, deg, k)
    stroke(im, q((-n, 0), (-30, 0)), '6a4d58', 7 * k, 6 * k); stroke(im, q((-n, -.5), (-30, -.5)), M1, 5 * k, 3.4 * k); stroke(im, q((-n, -1.4), (-34, -1.2)), M0, 1.4 * k)
    o = part(im, q((-34, -3), (-26, -11), (-16, -12, 1), (-16, 12, 1), (-26, 11), (-34, 3)), M1); part(im, q((-34, 1), (-16, 3), (-16, 12, 1), (-26, 11)), M2, o)
    for b in (-10, -3.4, 3.4, 10):
        stroke(im, q((-17, b), (0, b)), M2 if b > 5 else M1, 3.6 * k, 2.4 * k)


def knife(im, x, y, deg, k=1.0, n=100):
    q = axis(x, y, deg, k)
    stroke(im, q((-n, 0), (-52, 0)), '2a191c', 9 * k, 9 * k); stroke(im, q((-n, -2), (-54, -2)), '6a4d58', 2 * k)
    o = part(im, q((-54, -5, 1), (-8, -5), (0, 0), (-6, 6), (-54, 6, 1)), M1); part(im, q((-54, 2, 1), (-4, 3), (-6, 6), (-54, 6, 1)), M0, o)


def plate(im, x, y, r, sh='3a1a16'):
    def e(a, b, dy=0):
        return [(x + a * c, y + dy + b * s) for c, s in ((1, 0), (.86, .55), (.45, .92), (0, 1), (-.45, .92), (-.86, .55), (-1, 0), (-.86, -.55), (-.45, -.92), (0, -1), (.45, -.92), (.86, -.55))]
    part(im, e(r * 1.04, r * .3, 6), sh); o = part(im, e(r, r * .28), 'eee2e6'); part(im, e(r, r * .28, 4), 'ffffff', o); part(im, e(r, r * .28), 'eee2e6', o)
    part(im, e(r * .74, r * .19), 'd6c0c7', o); part(im, e(r * .72, r * .18, 2), 'eee2e6', o)
