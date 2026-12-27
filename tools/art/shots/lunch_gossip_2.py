"""«Сплетни Снежаночки», экран 2: придвинулась; пилка указывает на этажи начальства.

Что видит зритель: 1) её лицо; 2) пилка, ведущая взгляд вверх; 3) единственный горящий этаж, где тоже слушают — один с биноклем.
Через секунду наверху задёрнут штору. Крупно, взгляд снизу; точка схода здания — над кадром. Планы: рука — передний, лицо — средний, банк — задний.
Движется: пилка постукивает по воздуху, она говорит.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from shots.common import part  # noqa: E402
from shots.snezh import cuff, grip, limb, nailfile, woman  # noqa: E402

W, H = 512, 300


def draw(f=0):
    im = Img(W, H, '80432e')
    im.rect(0, 206, W, 94, '6c2418'); im.rect(0, 203, W, 4, 'b86640')
    # окно столовой: двор и башня банка
    im.rect(14, 0, 232, 196, '3a1a16'); g = part(im, [(20, 0, 1), (240, 0, 1), (240, 188, 1), (20, 188, 1)], '263b84'); part(im, [(20, 110), (120, 90), (240, 116), (240, 190), (20, 190)], '456fa6', g)

    def at(u, v):                                          # фасад сужается кверху
        w = 88 - 26 * (1 - v)
        return (126 + (u - .5) * 2 * w, 2 + 186 * v)
    part(im, [at(0, 0) + (1,), at(1, 0) + (1,), at(1, 1) + (1,), at(0, 1) + (1,)], '415069', g); part(im, [at(.82, 0) + (1,), at(1, 0) + (1,), at(1, 1) + (1,), at(.82, 1) + (1,)], '2f3749', g)
    v = .05
    for r, h in enumerate((.25, .14, .15, .16, .17)):
        for c in range(4):
            u = .06 + c * .235
            w = part(im, [at(u, v) + (1,), at(u + .18, v) + (1,), at(u + .18, v + h * .78) + (1,), at(u, v + h * .78) + (1,)], 'fce497' if r == 0 else '1d2333', g)
            if r == 0:
                x, y = at(u + .09, v + h * .42)
                if c == 3:                                 # штора
                    for i in range(4):
                        stroke(im, [(x - 9 + i * 6, at(0, v)[1]), (x - 10 + i * 6, at(0, v + h * .8)[1])], '9e1e26', 4, 4, w)
                else:
                    part(im, [(x - 11, y + 24), (x - 9, y + 11), (x, y + 7), (x + 9, y + 11), (x + 11, y + 24)], '2a191c', w); part(im, [(x - 5, y), (x, y - 7), (x + 5, y), (x + 3, y + 8), (x - 3, y + 8)], '2a191c', w)
                    if c == 1:
                        part(im, [(x - 7, y - 1, 1), (x + 7, y - 1, 1), (x + 8, y + 5, 1), (x - 8, y + 5, 1)], '6a4d58'); im.rect(int(x) - 6, int(y) + 1, 4, 3, '81b7e2'); im.rect(int(x) + 3, int(y) + 1, 4, 3, '81b7e2')
            elif (r, c) != (3, 1):
                stroke(im, [at(u + .02, v + h * .7), at(u + .1, v + .02)], '2f3749', 3, 3, w)
        stroke(im, [at(0, v + h * .92), at(1, v + h * .92)], '5b6d89', 2)
        v += h
    im.rect(128, 0, 4, 188, '6c2418'); im.rect(8, 188, 244, 9, 'b86640'); im.rect(8, 188, 244, 2, 'cd8d59')
    # она придвинулась
    woman(im, 226, -12, 2.12, tilt=-7, mood='sly', talk=f in (0, 2))
    # рука с пилкой вверх
    d = (0, -3, 0, 2)[f]
    limb(im, (264, 238), (176, 246), (166, 198 + d), 2.12)
    grip(im, 165, 196 + d, 1.85, -10, tool=lambda q: nailfile(im, (160, 150 + d), (130, 52 + d), 14)); cuff(im, (166, 197 + d), -10, 2.12)
    for a, b in (((118, 46), (112, 38)), ((129, 41), (128, 31)), ((142, 45), (147, 37))):
        if f % 2:
            stroke(im, [(a[0], a[1] + d), (b[0], b[1] + d)], 'ffffff', 3, 2)
    im.rect(0, 262, W, 38, 'ae6942'); im.rect(0, 261, W, 2, 'debd52')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'gossip.png')
