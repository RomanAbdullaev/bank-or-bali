"""Бариста на ночной смене: бобовое зерно, волосы на резинке пальмой, один глаз спит, наклейка на лбу; фартук."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((45, 55, 53, 51, '80432e'), (72, 82, 55, 78, '80432e'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    R = BROWN
    for p in ([(66, 20), (56, 6), (40, 4), (32, 14)], [(66, 20), (62, 4), (50, 0)], [(68, 20), (74, 4), (88, 0)], [(68, 20), (84, 8), (98, 10), (102, 20)], [(67, 20), (68, 4), (70, 0)]):
        stroke(im, p, R[2], 9, 3); stroke(im, [(x - 1, y - 1) for x, y in p], R[1], 6, 2); stroke(im, [(x - 1, y - 2) for x, y in p], R[0], 2, 1)
    cloth(im, [(6, 128, 1), (10, 114), (30, 104), (50, 99), (80, 99), (100, 104), (116, 114), (122, 128, 1)], WHITE, ([(22, 128), (26, 116)], [(106, 128), (102, 116)]))
    cloth(im, [(36, 128, 1), (42, 112, 1), (88, 112, 1), (94, 128, 1)], BLUE); stroke(im, [(44, 114), (50, 100)], BLUE[1], 5, 5); stroke(im, [(86, 114), (80, 100)], BLUE[2], 5, 5)
    neck(im, [(52, 82, 1), (78, 82, 1), (80, 101), (65, 110), (50, 101)], SK, [(52, 86), (79, 86), (75, 97), (57, 96)])
    ear(im, 37, 52, 17, -1, SK)
    f = head(im, [(38, 50), (42, 32), (56, 21), (76, 22), (90, 34), (96, 54), (92, 74), (82, 90), (66, 96), (52, 90), (44, 76), (46, 64)], SK, ((52, 70), (84, 70)), (72, 40))
    eye(im, 51, 54, SK, '80432e', 1, 'happy' if mood == 'laugh' else 'shut' if blink else 'open', bag=True); eye(im, 78, 56, SK, '80432e', 0, 'happy' if mood == 'laugh' else 'shut', bag=True)
    brows(im, (51, 42), (79, 44), R[2], 4, mood or 'smirk', n=8)
    nose(im, 66, 52, 20, 6, SK, turn=1)
    mouth(im, 67, 81, 10, SK, f, talk, mood, 'smirk')
    hair(im, [(38, 54, 1), (37, 34), (52, 17), (68, 13), (86, 20), (97, 36), (97, 52, 1), (90, 38), (76, 27), (60, 27), (46, 38)], R, ([(64, 15), (50, 26), (42, 42)], [(70, 15), (86, 28), (93, 42)], [(60, 17), (46, 32)]), 5); plane(im, [(58, 20), (60, 13), (75, 13), (77, 20)], 'c03a5b')
    plane(im, [(56, 30, 1), (68, 28, 1), (70, 38, 1), (58, 40, 1)], 'fce497'); stroke(im, [(59, 33), (66, 32)], '80432e', 1); stroke(im, [(60, 36), (65, 35)], '80432e', 1)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
