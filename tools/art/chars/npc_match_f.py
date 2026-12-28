"""Мэтч из «Свайпера», она: облако тёмных кудрей шире плеч, ямочка; жёлтая куртка."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[3]
EYES = ((45, 55, 53, 51, '3a1a16'), (70, 80, 53, 76, '3a1a16'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    R = BLACK
    C = [(30, 40, 17), (22, 58, 17), (24, 78, 16), (36, 22, 17), (54, 12, 16), (74, 11, 16), (92, 20, 17), (102, 38, 17), (107, 58, 17), (104, 78, 16), (34, 92, 13), (96, 92, 13), (64, 24, 20), (40, 60, 16), (90, 60, 16)]
    def ring(x, y, r):
        import math
        return [(x + r * math.cos(i * .785), y + r * math.sin(i * .785)) for i in range(8)]
    for x, y, r in C:
        plane(im, ring(x, y, r), R[2])
    for x, y, r in C:
        plane(im, ring(x - 2, y - 2, r * .78), R[1]); stroke(im, ring(x - 1, y - 1, r * .5)[3:7], R[0], 2, 1)
    cloth(im, [(4, 128, 1), (8, 114), (28, 105), (50, 100), (78, 100), (100, 105), (118, 114), (124, 128, 1)], YELL, ([(24, 128), (28, 116)], [(104, 128), (100, 116)], [(64, 114), (64, 128)]))
    neck(im, [(53, 80, 1), (76, 80, 1), (80, 102), (65, 114), (49, 102)], SK, [(53, 84), (77, 84), (75, 95), (60, 94)])
    cloth(im, [(44, 98, 1), (52, 98), (62, 116, 1), (50, 120, 1), (38, 106, 1)], YELL); cloth(im, [(86, 98, 1), (78, 98), (67, 116, 1), (80, 120, 1), (92, 106, 1)], YELL)
    f = head(im, [(40, 46), (46, 28), (64, 21), (82, 28), (88, 46), (87, 66), (78, 83), (64, 91), (50, 83), (41, 66)], SK, ((48, 67), (80, 67)), (64, 34))
    eyes(im, (51, 54), (76, 54), SK, blink, mood, iris='3a1a16', look=0, lash=True)
    brows(im, (51, 43), (76, 43), '161a26', 3, mood, n=8)
    nose(im, 63, 50, 20, 7, SK)
    mouth(im, 64, 77, 13, SK, f, talk or mood is None, mood, 'smile', '9e1e26')
    stroke(im, [(83, 70), (85, 76)], SK[4], 2, 1)
    for x, y, r in ((48, 24, 10), (64, 20, 11), (80, 24, 10), (40, 34, 8), (89, 35, 8)):
        plane(im, ring(x, y, r), R[1]); stroke(im, ring(x - 1, y - 1, r * .55)[3:7], R[0], 2, 1)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
