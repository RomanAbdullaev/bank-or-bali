"""Мэтч из «Свайпера», он: прямоугольник с идеальной бородкой, блик на темени; жёлтый худи."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[3]
EYES = ((44, 54, 49, 50, '3a1a16'), (73, 83, 49, 79, '3a1a16'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(4, 128, 1), (6, 114), (26, 103), (46, 96), (82, 96), (102, 103), (122, 114), (124, 128, 1)], YELL, ([(24, 128), (28, 114)], [(104, 128), (100, 114)]))
    neck(im, [(47, 80, 1), (81, 80, 1), (84, 102), (64, 112), (43, 102)], SK, [(47, 84), (81, 84), (77, 97), (52, 96)])
    cloth(im, [(36, 94, 1), (50, 100), (64, 110), (78, 100), (92, 94, 1), (100, 106, 1), (84, 118), (64, 124), (44, 118), (28, 106, 1)], YELL, ([(40, 100), (64, 118), (90, 100)],))
    stroke(im, [(54, 116), (52, 128)], 'ffffff', 2, 2); stroke(im, [(75, 116), (77, 128)], 'ffffff', 2, 2)
    ear(im, 36, 44, 18, -1, SK); ear(im, 93, 44, 18, 1, SK)
    f = head(im, [(36, 40), (38, 20), (50, 9), (78, 9), (91, 20), (93, 40), (92, 74), (84, 90), (64, 97), (45, 90), (37, 74)], SK, ((47, 64), (82, 64)), (62, 26))
    plane(im, [(48, 16), (58, 11), (70, 13), (62, 18)], 'ffc6b5', f); im.rect(54, 13, 6, 2, 'ffffff')
    hair(im, [(36, 50, 1), (41, 64), (46, 72), (54, 68), (64, 67), (74, 68), (83, 72), (88, 64), (94, 50, 1), (94, 76), (85, 93), (64, 101), (44, 93), (35, 76)], BLACK, ([(44, 80), (52, 92)], [(84, 80), (76, 92)], [(60, 92), (62, 99)]), 5)
    plane(im, [(53, 76), (64, 73), (76, 76), (72, 86), (64, 88), (56, 86)], SK[2])
    eyes(im, (50, 50), (79, 50), SK, blink, mood, iris='3a1a16')
    brows(im, (50, 39), (79, 39), '161a26', 5, mood or 'smirk', n=9)
    nose(im, 64, 46, 20, 9, SK)
    mouth(im, 64, 79, 10, SK, f, talk or mood is None, mood, 'smile')
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
