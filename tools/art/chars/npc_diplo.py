"""Человек с дипломатом: шляпа и поднятый ворот, между ними полоска лица; усы ровнее линейки."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((44, 56, 54, 49, '2a191c'), (66, 78, 54, 71, '2a191c'))


def draw(talk=False, blink=False, mood=None, props=True):
    im = Img(128, 128)
    cloth(im, [(4, 128, 1), (8, 112), (28, 100), (62, 94), (100, 100), (120, 112), (124, 128, 1)], TAN, ([(22, 128), (30, 110)], [(104, 128), (98, 110)]))
    f = head(im, [(38, 40), (42, 26), (84, 26), (88, 42), (87, 66), (82, 84), (64, 94), (46, 84), (38, 64)], SK, ((44, 70), (78, 69)), None)
    ear(im, 88, 50, 17, 1, SK)
    nose(im, 58, 48, 26, 6, SK, hook=-3, turn=-3)
    G = '2a191c'
    for a, b in ((38, 57), (63, 84)):
        plane(im, [(a, 47, 1), (b, 47, 1), (b - 2, 60), (a + 4, 60)], G)
        stroke(im, [(a + 3, 57), (a + 8, 49)], '5b6d89', 3, 2)
    stroke(im, [(37, 47), (88, 47)], G, 3); stroke(im, [(56, 51), (64, 51)], G, 2)
    if mood in ('shock', 'laugh'):
        stroke(im, [(40, 41), (50, 38)], '402b2f', 3, 2); stroke(im, [(68, 38), (80, 41)], '402b2f', 3, 2)
    im.rect(43, 77, 32, 4, '402b2f'); im.rect(43, 77, 32, 1, '6a4d58')
    if talk:
        plane(im, [(52, 83), (60, 82), (67, 83), (64, 89), (55, 89)], '6c2418', f)
    else:
        stroke(im, [(52, 85), (67, 85)], SK[5], 2)
    W = ('e0a377', 'cd8d59', 'ae6942', '80432e')
    cloth(im, [(20, 128, 1), (20, 100), (29, 70, 1), (40, 78), (50, 92), (62, 102, 1), (60, 128, 1)], W, ([(32, 78), (38, 96), (52, 112)],))
    cloth(im, [(62, 102, 1), (76, 94), (88, 78), (98, 68, 1), (106, 98), (106, 128, 1), (60, 128, 1)], W, ([(95, 76), (88, 96), (72, 112)],))
    im.rect(66, 114, 4, 4, '80432e')
    B = ('6a4d58', '402b2f', '2a191c', '161a26')
    vol(im, [(35, 36, 1), (36, 14), (50, 8), (63, 13), (76, 7), (90, 14), (92, 36, 1)], B); im.rect(35, 28, 57, 8, '9e1e26'); im.rect(80, 28, 12, 8, '5b1018')
    vol(im, [(14, 36), (36, 33), (92, 33), (112, 35), (108, 43), (64, 42), (18, 44)], B, 5)
    if not props:
        return im
    plane(im, [(84, 106, 1), (128, 100, 1), (128, 128, 1), (88, 128, 1)], '402b2f'); stroke(im, [(84, 107), (128, 101)], '6a4d58', 3); im.rect(94, 111, 9, 6, 'debd52'); im.rect(97, 113, 3, 2, '80432e')
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
