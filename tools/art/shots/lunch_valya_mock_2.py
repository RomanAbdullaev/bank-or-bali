"""«Рецензия на выступление», экран 2: тётя Валя поёт в половник, как в микрофон, под кухонной лампой, как под софитом.

Что видит зритель: 1) подмигивание и открытый рот; 2) половник у самых губ, с него капает борщ; 3) вторая рука по-хозяйски лежит на прилавке.
Движутся рот, капля и пар над кастрюлями.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import valya  # noqa: E402
from shots.body import arm, axis, cuff, flat, front, grip, torso  # noqa: E402
from shots.common import SKINS, lay, layer, part  # noqa: E402
from shots.cutlets import GREY, H, S0, S1, S2, S3, W  # noqa: E402

SK = SKINS[1]


def pot(im, x, y, r, c, f):
    """Гастроёмкость с едой на раздаче."""
    o = part(im, [(x - r, y), (x - r * .7, y - 12), (x, y - 16), (x + r * .7, y - 12), (x + r, y), (x + r * .7, y + 12), (x, y + 16), (x - r * .7, y + 12)], 'd6c0c7')
    part(im, [(x - r * .88, y), (x - r * .6, y - 9), (x, y - 12), (x + r * .6, y - 9), (x + r * .88, y), (x + r * .6, y + 9), (x, y + 12), (x - r * .6, y + 9)], c[1], o)
    part(im, [(x - r * .7, y - 2), (x - r * .3, y - 9), (x + r * .3, y - 8), (x, y - 2)], c[0], o)
    for i in (-1, 1):
        d = (4, 6, -4, -6)[(f + i) % 4]; stroke(im, [(x + i * r * .3, y - 18), (x + i * r * .3 + d, y - 32), (x + i * r * .3 - d, y - 46), (x + i * r * .3 + d, y - 60)], 'eee2e6', 3, 1)


def draw(f=0):
    f = int(f) % 4
    im = Img(W, H, S2)
    for y in range(8, 220, 30):
        stroke(im, [(0, 90 + (y - 90) * 1.2), (512, 90 + (y - 90) * .85)], S3, 2)
    for i in range(15):
        stroke(im, [(512 - i * 34 - i * i * .6, 0), (512 - i * 34 - i * i * .6, 230)], S3, 2)
    # лампа раздачи светит, как софит
    part(im, [(214, 14, 1), (300, 14, 1), (420, 230, 1), (94, 230, 1)], S1); part(im, [(232, 14, 1), (282, 14, 1), (364, 230, 1), (150, 230, 1)], '6f82a0')
    a = part(im, [(236, 0, 1), (278, 0, 1), (306, 15, 1), (208, 15, 1)], '9e1e26'); part(im, [(272, 0, 1), (278, 0, 1), (306, 15, 1), (280, 15, 1)], '5b1018', a); part(im, [(212, 15), (257, 11), (302, 15), (257, 21)], 'fce497')
    x, y, k = 172, 14, 1.3
    torso(im, x, y, k, 240, GREY[1], GREY[2]); part(im, [(x + 29 * k, y + 122 * k, 1), (x + 105 * k, y + 122 * k, 1), (x + 102 * k, 240, 1), (x + 32 * k, 240, 1)], '81b7e2')
    lay(im, layer(valya, x, y, k, tilt=9, mirror=True, mood='wink', talk=f in (0, 1, 3)))
    # прилавок с едой
    part(im, [(0, 222, 1), (512, 218, 1), (512, 300, 1), (0, 300, 1)], S0); stroke(im, [(0, 223), (512, 219)], 'b9c4d4', 4)
    pot(im, 50, 236, 52, ('fce497', 'debd52'), f); pot(im, 474, 234, 48, ('e3775c', '9e1e26'), f + 1)
    # половник: кулак у груди, чаша у губ
    w = (180, 226); arm(im, (x + 14 * k, y + 122 * k), (142, 220), w, k, GREY); flat(im, w, -4, k, SK, 1); cuff(im, w, -4, k, 'ffffff', 'c0a6ae')
    w = (356, 202); deg = -138
    e = (410, 226)                                         # локоть согнут остро: плечо и предплечье — двумя формами
    arm(im, (x + 112 * k, y + 122 * k), (364, 202), e, k, GREY, folds=False); arm(im, e, (384, 215), w, k, GREY, folds=False); stroke(im, [(396, 206), (392, 218), (398, 232)], GREY[3], 3, 1); stroke(im, [(404, 210), (402, 220)], GREY[3], 2, 1)
    q = axis(*front(w, deg, k), deg, 1)
    stroke(im, q((-66, 0), (34, 0)), '6a4d58', 9, 8); stroke(im, q((-66, -1), (34, -1)), 'd6c0c7', 6, 5); stroke(im, q((-66, -2), (34, -2)), 'ffffff', 1)
    o = part(im, q((26, -10), (32, -22), (48, -25), (62, -16), (66, 0), (62, 16), (48, 25), (32, 22), (26, 10)), '997d84'); part(im, q((30, -10), (36, -20), (48, -22), (58, -14), (60, 2), (44, 6), (32, 2)), 'd6c0c7', o); part(im, q((38, -14), (48, -18), (54, -10), (46, -6)), 'ffffff', o)
    grip(im, w, deg, k, SK, 1); cuff(im, w, deg, k, 'ffffff', 'c0a6ae')
    dx, dy = q((44, -25))[0]; dy += (4, 12, 30, 56)[f]
    part(im, [(dx, dy - 5), (dx + 4, dy + 2), (dx, dy + 6), (dx - 4, dy + 2)], 'c03a5b')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'valya_mock.png')
