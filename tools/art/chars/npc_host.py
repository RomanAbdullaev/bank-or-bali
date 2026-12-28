"""Ведущий: перевёрнутая груша, брови до висков, рот на всю ширину; жёлтый пиджак в блёстках, бабочка."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((42, 52, 45, 48, '456fa6'), (74, 84, 45, 80, '456fa6'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(2, 128, 1), (4, 112), (24, 101), (48, 95), (82, 95), (104, 101), (124, 112), (126, 128, 1)], YELL, ([(24, 128), (28, 112)], [(104, 128), (100, 112)]))
    for i in range(26):
        x, y = 8 + (i * 29) % 112, 104 + (i * 17) % 24
        plane(im, [(x - 2.4, y), (x, y - 2.4), (x + 2.4, y), (x, y + 2.4)], ('ffffff', 'ae6942', 'fce497')[i % 3])
    plane(im, [(46, 94, 1), (84, 94, 1), (66, 128, 1), (62, 128, 1)], 'ffffff'); neck(im, [(50, 80, 1), (79, 80, 1), (80, 97), (64, 103), (48, 97)], SK, [(50, 84), (79, 84), (75, 94), (56, 94)])
    plane(im, [(64, 106), (50, 99, 1), (48, 113, 1)], '9e1e26'); plane(im, [(64, 106), (79, 99, 1), (81, 113, 1)], '820f0f'); plane(im, [(60, 103), (68, 103), (68, 110), (60, 110)], 'c03a5b')
    ear(im, 28, 42, 18, -1, SK); ear(im, 99, 42, 18, 1, SK)
    f = head(im, [(29, 44), (32, 22), (50, 12), (80, 12), (97, 23), (100, 44), (92, 62), (84, 82), (74, 92), (55, 92), (45, 82), (36, 62)], SK, ((44, 62), (84, 62)), (64, 26))
    eyes(im, (48, 46), (80, 46), SK, blink, mood, 'wide' if mood is None else 'open', iris='456fa6')
    for s, x in ((-1, 48), (1, 80)):
        stroke(im, [(x - 9 * s, 38), (x + 2 * s, 31), (x + 19 * s, 26)], '161a26', 6, 2)
    nose(im, 64, 42, 20, 7, SK)
    mouth(im, 64, 74, 19, SK, f, talk, mood or 'laugh')
    stroke(im, [(49, 68), (56, 65), (64, 67), (72, 65), (79, 68)], '161a26', 3, 2)
    hair(im, [(28, 42, 1), (27, 20), (42, 5), (68, 1), (92, 7), (103, 22), (101, 42, 1), (95, 24), (76, 18), (50, 16), (36, 26)], BLACK, ([(48, 6), (70, 10), (94, 20)], [(44, 8), (64, 14), (86, 18)], [(54, 4), (76, 6), (96, 16)], [(38, 12), (32, 28)]))
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
