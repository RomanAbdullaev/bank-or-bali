"""Киборг-убийца: наковальня — плоский верх, челюсть вперёд; одна линза светится, другая треснула; кожаный ворот, клёпаная заплатка."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
STEEL = ('b9c4d4', '8797b0', '5b6d89', '415069')
SK = SKIN[1]
EYES = ((44, 54, 49, 50, '9e1e26'), (74, 84, 49, 80, '9e1e26'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(0, 128, 1), (2, 112), (24, 100), (104, 100), (126, 112), (128, 128, 1)], BLACK, ([(22, 128), (26, 112)], [(106, 128), (102, 112)]))
    neck(im, [(42, 82, 1), (86, 82, 1), (90, 106), (64, 118), (38, 106)], SK, [(42, 88), (86, 88), (82, 100), (48, 100)])
    plane(im, [(26, 100, 1), (42, 88, 1), (58, 118, 1), (44, 128, 1), (22, 112, 1)], BLACK[1]); plane(im, [(102, 100, 1), (88, 88, 1), (70, 118, 1), (84, 128, 1), (106, 112, 1)], BLACK[2]); stroke(im, [(42, 89), (57, 117)], BLACK[0], 2, 2)
    ear(im, 34, 46, 17, -1, SK); ear(im, 95, 46, 17, 1, SK)
    f = head(im, [(34, 20, 1), (94, 18, 1), (96, 50), (94, 66), (102, 78), (98, 94), (84, 102), (46, 102), (34, 94), (32, 76), (36, 62)], SK, ((46, 70), (84, 72)), (62, 30))
    stroke(im, [(56, 96), (66, 94), (76, 96)], SK[4], 2, 1, f); stroke(im, [(66, 90), (66, 100)], SK[4], 2, 1, f)
    plane(im, [(78, 66, 1), (96, 62, 1), (98, 82, 1), (82, 86, 1)], STEEL[1]); plane(im, [(78, 66, 1), (96, 62, 1), (96, 66, 1), (79, 70, 1)], STEEL[0])
    for p in ((81, 69), (92, 66), (94, 78), (84, 82)):
        im.rect(p[0], p[1], 2, 2, STEEL[3])
    brows(im, (50, 40), (80, 40), '2a191c', 6, 'angry', n=11)
    for i, x in enumerate((49, 80)):
        g = [(x - 14, 44, 1), (x + 14, 43, 1), (x + 12, 58), (x - 10, 59)]; plane(im, g, '161a26'); m = mask(im, g)
        if i == 0:
            plane(im, [(x - 8, 51), (x, 45), (x + 8, 51), (x, 57)], '9e1e26' if blink else 'c03a5b', m); plane(im, [(x - 3, 51), (x, 48), (x + 3, 51), (x, 54)], '5b1018' if blink else 'ffecdb', m)
        else:
            stroke(im, [(x - 4, 44), (x + 1, 51), (x - 5, 58)], 'b9c4d4', 1.4, 1, m); stroke(im, [(x + 1, 51), (x + 11, 47)], 'b9c4d4', 1.4, 1, m)
    stroke(im, [(34, 45), (95, 44)], '161a26', 3, 3)
    nose(im, 65, 50, 22, 8, SK)
    mouth(im, 62, 86, 13, SK, f, talk, mood, 'flat')
    hair(im, [(32, 40, 1), (32, 12, 1), (40, 8, 1), (92, 6, 1), (97, 12, 1), (96, 38, 1), (90, 24, 1), (38, 26, 1)], BLACK, [[(40 + i * 8, 10), (39 + i * 8, 23)] for i in range(7)], 5)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
