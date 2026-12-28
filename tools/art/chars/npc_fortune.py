"""Гадалка: тюрбан с пером выше головы, один глаз подведён больше другого; бордовая шаль, серьги."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from chars import face  # noqa: E402
from chars.face import *  # noqa: E402, F401, F403

USES = (face,)
SK = SKIN[2]
EYES = ((46, 56, 59, 52, '5e6c37'), (71, 81, 59, 77, '5e6c37'))


def draw(talk=False, blink=False, mood=None):
    im = Img(128, 128)
    stroke(im, [(70, 22), (82, 8), (100, 0)], '3f3170', 11, 2); stroke(im, [(69, 21), (81, 7), (98, 0)], '81b7e2', 7, 1); stroke(im, [(70, 22), (84, 6)], 'ffecdb', 1.6, 1)
    cloth(im, [(4, 128, 1), (8, 112), (28, 102), (100, 102), (118, 112), (124, 128, 1)], RED, ([(24, 128), (40, 108)], [(104, 128), (90, 108)], [(40, 128), (54, 112)]))
    neck(im, [(53, 84, 1), (77, 84, 1), (80, 102), (65, 114), (49, 102)], SK, [(53, 88), (78, 88), (75, 98), (58, 97)])
    cloth(im, [(30, 101, 1), (50, 98), (64, 122), (56, 128, 1), (20, 128, 1)], RED); cloth(im, [(99, 101, 1), (80, 98), (66, 122), (74, 128, 1), (110, 128, 1)], RED)
    for i in range(9):
        import math
        im.rect(49 + i * 4, 104 + 9 * math.sin(i * .39), 4, 4, 'fce497')
    f = head(im, [(40, 54), (42, 40), (64, 34), (86, 40), (90, 54), (89, 70), (80, 86), (72, 95), (60, 95), (50, 86), (41, 70)], SK, ((48, 74), (82, 74)), None)
    plane(im, [(66, 60), (72, 52), (82, 51), (92, 56), (86, 66), (74, 68)], '6f55b8', f); plane(im, [(44, 60), (50, 55), (58, 57), (58, 64), (48, 65)], '6f55b8', f)
    eyes(im, (52, 60), (77, 60), SK, blink, mood, iris='5e6c37', look=1, lash=True)
    stroke(im, [(84, 60), (94, 53)], '2a191c', 3, 1)
    brows(im, (52, 49), (78, 47), '2a191c', 3, mood or 'smirk', n=8)
    nose(im, 65, 56, 22, 6, SK, hook=3, turn=1); im.rect(78, 82, 2, 2, '3a1a16')
    mouth(im, 65, 85, 10, SK, f, talk, mood, 'smirk', '9e1e26')
    age(im, f, SK, 1, 6)
    vol(im, [(36, 54, 1), (30, 32), (40, 16), (62, 9), (86, 14), (99, 30), (93, 54, 1), (84, 44), (64, 40), (46, 44)], VIOL)
    for p in ([(38, 48), (52, 28), (84, 14)], [(48, 42), (64, 26), (94, 24)], [(64, 39), (78, 32), (97, 34)], [(33, 34), (50, 18), (70, 11)]):
        stroke(im, p, VIOL[3], 2, 1)
    plane(im, [(58, 30), (65, 21), (72, 30), (65, 40)], 'debd52'); plane(im, [(61, 30), (65, 25), (69, 30), (65, 36)], '9e1e26')
    for x in (37, 94):
        for i in range(10):
            im.rect(x + 6 * math.cos(i * .63), 80 + 8 * math.sin(i * .63), 2.4, 2.4, 'debd52')
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
