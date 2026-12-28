"""Палыч для кат-сцен: тот же человек, что на утверждённом портрете tools/art/hand/faces/palych.png, но плоскостями, чтобы менять размер, позу, выражение и пиджак."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[1]
EYES = ((52, 62, 50, 55, '456fa6'), (76, 86, 50, 80, '456fa6'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    return coat(im, talk, blink, mood)


JACKETS = {None: BLACK, 'classic': (BLUE[1], '263b84', '222838', '161a26'), 'white': WHITE, 'motley': VIOL}
jacket = None


def coat(im, talk, blink, mood):
    J = JACKETS[jacket]
    body = cloth(im, [(2, 128, 1), (4, 108), (18, 96), (44, 88), (92, 88), (112, 96), (124, 108), (126, 128, 1)], J, ([(20, 128), (24, 112)], [(108, 128), (104, 112)], [(34, 104), (46, 112)]))
    if jacket == 'motley':
        for i in range(60):
            x, y = 6 + i % 10 * 13 + i // 10 % 2 * 6, 88 + i // 10 * 8
            plane(im, [(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)], ('c03a5b', 'debd52', '8fe3a0', '81b7e2', 'e3775c')[i % 5], body)
    neck(im, [(48, 80, 1), (90, 80, 1), (92, 98), (70, 112), (48, 98)], SK)
    vol(im, [(44, 92, 1), (56, 98), (70, 112, 1), (66, 128, 1), (50, 128, 1)], WHITE, 5); vol(im, [(94, 92, 1), (84, 98), (70, 112, 1), (76, 128, 1), (90, 128, 1)], WHITE, 5); vol(im, [(64, 108, 1), (76, 108, 1), (79, 128, 1), (62, 128, 1)], RED, 5)
    ear(im, 98, 48, 20, 1, SK)
    f = head(im, [(40, 44), (43, 24), (56, 12), (74, 9), (92, 17), (100, 36), (100, 62), (96, 84), (82, 98), (62, 99), (46, 88), (39, 68)], SK, ((47, 68), (85, 66)), (62, 24))
    ear(im, 39, 48, 19, -1, SK)
    stroke(im, [(46, 88), (62, 95), (82, 93), (96, 80)], SK[4], 2, 1, f); stroke(im, [(54, 99), (70, 102), (86, 97)], SK[3], 3, 1); age(im, f, SK, 2, -4, 66)
    eyes(im, (56, 51), (80, 51), SK, blink, mood, iris='456fa6', look=-1, bag=True)
    brows(im, (55, 41), (81, 40), 'c0a6ae', 4, mood, 4, 8)
    nose(im, 66, 46, 23, 8, SK, turn=-2)
    mouth(im, 65, 80, 14, SK, f, talk, mood, 'grin')
    hair(im, [(38, 50, 1), (35, 38), (39, 24), (46, 30), (44, 42)], GREY, (), 3); hair(im, [(94, 26), (102, 26), (107, 42), (101, 52, 1), (97, 40)], GREY, (), 4)
    for i in range(6):                                     # зачёс
        stroke(im, [(98 - i * 2, 22 + i), (80, 8 + i * 2.6), (56, 11 + i * 2.6), (44, 22 + i * 1.6)], ('eee2e6', 'c0a6ae', 'ffffff')[i % 3], 3 - i * .3, 1)
    L = J
    vol(im, [(44, 90, 1), (30, 98, 1), (34, 112, 1), (28, 114, 1), (56, 128, 1), (60, 126)], L, 4); vol(im, [(94, 90, 1), (110, 98, 1), (104, 112, 1), (110, 115, 1), (84, 128, 1), (80, 124)], L, 4)
    im.rect(38, 112, 6, 5, 'debd52'); im.rect(39, 113, 2, 2, 'fce497')
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
