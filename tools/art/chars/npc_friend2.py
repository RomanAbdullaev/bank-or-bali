"""Подруга Лена: длинная шея, высокий хвост фонтаном, щербинка, бровь дугой; бирюзовая майка, одна серьга-кольцо."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((48, 58, 49, 54, '456fa6'), (71, 81, 49, 77, '456fa6'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    R = YELL
    for p in ([(66, 16), (50, 4), (30, 8), (22, 30), (28, 48)], [(68, 16), (62, 0), (42, 0), (34, 16), (36, 34)], [(68, 16), (78, 0), (96, 4), (102, 22), (98, 42)], [(68, 16), (90, 8), (108, 22), (108, 46)], [(66, 14), (70, 2), (60, 0)]):
        stroke(im, p, R[2], 12, 3); stroke(im, [(x - 1, y - 1) for x, y in p], R[1], 9, 2); stroke(im, [(x - 2, y - 2) for x, y in p], R[0], 3, 1)
    cloth(im, [(14, 128, 1), (18, 118), (36, 110), (54, 104), (76, 104), (94, 110), (112, 118), (116, 128, 1)], SK[1:5])
    cloth(im, [(26, 128, 1), (34, 111, 1), (42, 109, 1), (50, 121), (66, 126), (82, 121), (88, 109, 1), (96, 111, 1), (104, 128, 1)], ('81b7e2', '3d9a9a', '456fa6', '263b84'))
    neck(im, [(54, 74, 1), (76, 74, 1), (78, 106), (65, 114), (52, 106)], SK, [(54, 78), (77, 78), (75, 90), (60, 88)])
    stroke(im, [(40, 113), (52, 111), (62, 116)], SK[4], 2, 1); stroke(im, [(90, 113), (80, 111), (69, 116)], SK[4], 2, 1)
    ear(im, 45, 47, 15, -1, SK)
    f = head(im, [(45, 42), (49, 26), (64, 19), (82, 25), (88, 42), (87, 62), (78, 80), (66, 87), (55, 80), (46, 64)], SK, ((51, 62), (81, 62)), (66, 32))
    eyes(im, (54, 50), (77, 50), SK, blink, mood, iris='456fa6', look=1, lash=True)
    brows(im, (54, 41), (77, 39), 'ae6942', 3, mood or 'smirk', n=7)
    nose(im, 66, 47, 18, 5, SK, turn=1)
    mouth(im, 66, 72, 11, SK, f, talk or mood is None, mood, 'smile', 'c03a5b')
    if (talk or mood in (None, 'laugh')):
        im.rect(66, 72, 2, 4, '6c2418')
    hair(im, [(43, 48, 1), (43, 28), (56, 14), (70, 12), (86, 19), (91, 34), (90, 48, 1), (84, 32), (72, 24), (58, 28), (49, 36)], R, ([(66, 14), (52, 24), (46, 38)], [(70, 14), (84, 26)], [(62, 15), (50, 28)]), 5)
    part = [(60, 18), (62, 10), (74, 10), (76, 18)]; plane(im, part, 'c03a5b')
    for i in range(10):
        import math
        im.rect(40 + 6 * math.cos(i * .63), 70 + 7 * math.sin(i * .63), 2, 2, 'debd52')
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
