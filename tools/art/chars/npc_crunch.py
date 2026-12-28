"""Хрустящий сосед: щёки шире плеч, крошечный рот, крошки, полное счастье; зелёная футболка."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((42, 52, 47, 48, '456fa6'), (74, 84, 47, 80, '456fa6'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    cloth(im, [(10, 128, 1), (14, 116), (32, 106), (96, 106), (112, 116), (118, 128, 1)], GREEN, ([(28, 128), (32, 116)], [(100, 128), (96, 116)]))
    ear(im, 26, 46, 18, -1, SK); ear(im, 102, 46, 18, 1, SK)
    f = head(im, [(28, 48), (34, 26), (52, 16), (78, 16), (95, 27), (101, 48), (114, 68), (112, 88), (94, 104), (64, 110), (34, 104), (16, 88), (14, 68)], SK, ((32, 74), (94, 74)), (64, 30))
    for x in (32, 96):
        plane(im, [(x - 11, 74), (x, 67), (x + 11, 74), (x, 84)], 'e3775c', f); plane(im, [(x - 8, 72), (x - 1, 68), (x + 4, 72), (x - 2, 77)], 'ffc6b5', f)
    eyes(im, (48, 48), (80, 48), SK, blink, mood, 'happy' if mood is None else 'open', iris='456fa6')
    brows(im, (48, 38), (80, 38), '94432e', 5, mood or 'laugh', n=8)
    nose(im, 64, 48, 18, 7, SK)
    mouth(im, 64, 80, 6, SK, f, talk, mood, 'smile')
    stroke(im, [(44, 98), (64, 103), (84, 98)], SK[4], 2, 1, f)
    for x, y in ((44, 84), (50, 90), (56, 92), (76, 91), (84, 86), (38, 90), (90, 92), (70, 95), (30, 112), (60, 116), (88, 114), (74, 120)):
        im.rect(x, y, 3, 2, 'fce497'); im.rect(x, y + 2, 2, 1, 'debd52')
    hair(im, [(28, 48, 1), (28, 26), (42, 9), (66, 4), (90, 10), (102, 28), (102, 48, 1), (94, 34), (84, 26, 1), (74, 30, 1), (66, 24, 1), (54, 30, 1), (46, 25, 1), (35, 36)], BROWN, ([(60, 6), (46, 22)], [(70, 6), (84, 22)], [(50, 10), (36, 28)], [(80, 10), (96, 30)]))
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
