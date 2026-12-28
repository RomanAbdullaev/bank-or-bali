"""Свидание, он: жёлудь — узкая макушка, широкие скулы; толстые линзы, глаза на пол-лица; жёлтый шарф, зелёное пальто."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((41, 51, 55, 47, '5e6c37'), (73, 83, 55, 79, '5e6c37'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(4, 128, 1), (8, 114), (28, 104), (100, 104), (118, 114), (124, 128, 1)], GREEN, ([(24, 128), (28, 114)], [(104, 128), (100, 114)]))
    ear(im, 30, 54, 17, -1, SK); ear(im, 97, 54, 17, 1, SK)
    f = head(im, [(32, 58), (42, 32), (54, 18), (72, 18), (86, 32), (96, 58), (92, 76), (80, 90), (64, 97), (48, 90), (36, 76)], SK, ((42, 74), (84, 74)), (62, 34))
    for x, l in ((47, 0), (79, 0)):
        n = [(x + 14 * c, 56 + 13 * s) for c, s in ((-1, 0), (-.8, -.7), (0, -1), (.8, -.7), (1, 0), (.8, .7), (0, 1), (-.8, .7))]
        plane(im, n, 'b9d9f0')
    eyes(im, (47, 56), (79, 56), SK, blink, mood, iris='5e6c37', big=3)
    for x in (47, 79):
        n = [(x + 15 * c, 56 + 14 * s) for c, s in ((-1, 0), (-.75, -.72), (0, -1), (.75, -.72), (1, 0), (.75, .72), (0, 1), (-.75, .72), (-1, 0))]
        stroke(im, n, '2a191c', 3, 3); stroke(im, [(x - 9, 50), (x - 4, 45)], 'ffffff', 2, 1)
    stroke(im, [(60, 55), (66, 55)], '2a191c', 3, 3)
    brows(im, (47, 38), (79, 38), '6c2418', 4, mood or 'sad', n=7)
    nose(im, 63, 58, 18, 6, SK)
    mouth(im, 64, 84, 10, SK, f, talk, mood, 'smile')
    hair(im, [(36, 48, 1), (38, 28), (50, 10), (60, 4), (66, 10), (78, 8), (90, 28), (93, 48, 1), (84, 34), (70, 26), (56, 30), (44, 36)], BROWN, ([(58, 8), (46, 22), (40, 38)], [(66, 10), (80, 22), (88, 38)], [(60, 12), (56, 26)]))
    Y = YELL
    for a, b, y in ((30, 98, 114), (34, 94, 101)):
        vol(im, [(a, y - 6), (64, y), (b, y - 7), (b + 3, y + 2), (b - 4, y + 9), (64, y + 13), (a + 4, y + 9), (a - 3, y + 2)], Y, 6)
        for j in range(6):
            stroke(im, [(a + 8 + j * 11, y - 1), (a + 11 + j * 11, y + 9)], Y[3], 1.4, 1)
    vol(im, [(38, 112, 1), (54, 112, 1), (52, 128, 1), (34, 128, 1)], Y, 5)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
