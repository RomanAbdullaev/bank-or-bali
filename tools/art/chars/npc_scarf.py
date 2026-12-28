"""Человек в шарфе: шапка до бровей, шарф до носа, между ними круглые от ужаса глаза."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((44, 54, 51, 50, '456fa6'), (72, 82, 51, 78, '456fa6'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(4, 128, 1), (8, 114), (28, 103), (100, 103), (118, 114), (124, 128, 1)], SLATE, ([(24, 128), (28, 114)], [(104, 128), (100, 114)]))
    f = head(im, [(34, 50), (40, 26), (64, 18), (88, 26), (95, 50), (92, 76), (64, 90), (38, 76)], SK, ((44, 62), (84, 62)), None)
    eyes(im, (50, 52), (78, 52), SK, blink, mood or 'shock', iris='456fa6', look=-1, big=1)
    brows(im, (50, 42), (78, 42), '6c2418', 4, mood or 'shock', n=8)
    nose(im, 63, 50, 18, 6, SK, turn=-1)
    vol(im, [(32, 40, 1), (32, 20), (46, 6), (66, 2), (86, 7), (98, 22), (97, 40, 1), (64, 34)], SLATE)
    for x in range(40, 96, 9):
        stroke(im, [(x, 32), (x + (64 - x) * .3, 8)], SLATE[3], 1.4, 1)
    vol(im, [(30, 38, 1), (64, 31), (99, 38, 1), (99, 47, 1), (64, 41), (30, 47, 1)], ('b9c4d4', '8797b0', '5b6d89'), 5)
    vol(im, [(20, 64, 1), (36, 62), (54, 70), (70, 70), (92, 61), (106, 64, 1), (102, 84), (84, 94), (44, 94), (26, 84)], RED); vol(im, [(24, 84), (46, 92), (84, 92), (104, 84), (106, 98), (90, 110), (64, 114), (38, 110), (22, 98)], RED)
    for i in range(7):
        stroke(im, [(30 + i * 11, 70 + (0, 2, 4, 5, 4, 2, 0)[i]), (33 + i * 10.5, 86 + (0, 2, 4, 5, 4, 2, 0)[i])], RED[3], 1.6, 1)
    vol(im, [(92, 90, 1), (110, 84, 1), (120, 58), (124, 36, 1), (108, 34, 1), (102, 58)], RED)
    for i in range(4):
        stroke(im, [(109 + i * 4, 35), (110 + i * 4, 27)], 'c03a5b', 2, 1)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
