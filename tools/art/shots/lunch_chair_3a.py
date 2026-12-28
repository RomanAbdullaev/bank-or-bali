"""«Председатель в кадре», развязка «Сесть рядом»: свежий плакат на стене, герой на нём — плечо.

Что видит зритель: 1) председатель и котлета, снятая как звезда; 2) плечо у самого обреза и стрелка от руки «ВЫ»; 3) лозунг «ВМЕСТЕ!».
Через секунду плакат разгладят, и на плечо ляжет скотч. Крупность — предмет: плакат во весь кадр.
Планы: Кирилл с кружкой — передний, плакат — средний, стена в лучах вспышки — задний.
Движется: лучи вспышки гаснут, блик на зубах.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from chars import chair, npc_kirill  # noqa: E402
import lang  # noqa: E402
from pix import Img  # noqa: E402
from planes import plane, stroke  # noqa: E402
from shots.common import spot, cutlet, glint, lay, layer, letters, part  # noqa: E402

W, H = 512, 300
B0, B1, B2, B3, B4 = 'b86640', '94432e', '80432e', '6c2418', '3a1a16'


def draw(f=0):
    im = Img(W, H, B2)
    plane(im, [(0, 196, 1), (512, 214, 1), (512, 300, 1), (0, 300, 1)], B3); stroke(im, [(0, 196), (512, 214)], B0, 4)
    for i in range(12):                                   # лучи вспышки по стене
        a = i * math.pi / 6 + .2; w = (.13, .1, .07, .1)[f]
        plane(im, [(256, 110, 1), (256 + 420 * math.cos(a - w), 110 + 420 * math.sin(a - w), 1), (256 + 420 * math.cos(a + w), 110 + 420 * math.sin(a + w), 1)], B1)

    def at(u, v):                                         # плакат чуть перекошен
        return (92 + u + v * .03, 10 + v - u * .025)

    def poly(*p):
        return [at(*q[:2]) + (1,) for q in p]
    part(im, [(x + 7, y + 8, 1) for x, y, _ in poly((0, 0), (344, 0), (344, 236), (0, 236))], B4)
    p = part(im, poly((0, 0), (344, 0), (344, 236), (0, 236)), 'ffecdb')
    s = part(im, poly((10, 10), (334, 10), (334, 186), (10, 186)), '81b7e2', p); part(im, [at(10, 150), at(90, 110), at(200, 70), at(334, 50), at(334, 186), at(10, 186)], '456fa6', s)
    lay(im, layer(chair, 104, 12, 1.5, tilt=9, mood='laugh'), s)
    # плечо героя срезано краем снимка
    h = part(im, [at(262, 190), at(270, 140), at(290, 118), at(318, 108), at(340, 104), at(340, 190)], '5b6d89', s); part(im, [at(272, 142), at(292, 121), at(318, 112), at(300, 130), at(284, 158)], '8797b0', h); stroke(im, [at(312, 128), at(306, 150), at(312, 178)], '2f3749', 4, 1, h); stroke(im, [at(284, 150), at(292, 170)], '2f3749', 3, 1, h)
    part(im, [at(322, 109), at(340, 92), at(340, 118), at(328, 118)], 'eee2e6', s)
    # котлета — в резкости и с бликом
    x, y = at(250, 128); x, y = int(x), int(y)
    stroke(im, [(x + 2, y + 60), (x, y)], '997d84', 6, 5, s); stroke(im, [(x, y + 60), (x - 2, y)], 'eee2e6', 2, 2, s)
    cutlet(im, x, y - 4, 1.35)
    for d in (-10, -3, 4, 11):
        stroke(im, [(x + d, y + 22), (x + d - 1, y + 6)], 'd6c0c7', 3, 2)
    stroke(im, [(x - 12, y + 23), (x + 13, y + 23)], '997d84', 4)
    letters(im, 'ЧЕСТНО - ЗНАЧИТ', lambda u, v: at(24 + u, 194 + v), 2, 'c03a5b'); letters(im, 'ВМЕСТЕ!', lambda u, v: at(176 + u, 192 + v), 4 if lang.EN else 5, '9e1e26')
    # от руки: стрелка и «ВЫ»
    letters(im, 'ВЫ', lambda u, v: at(281 + u, 32 + v - u * .1), 4, 'c03a5b')
    stroke(im, [at(302, 58), at(296, 76), at(306, 98)], 'c03a5b', 3, 3); stroke(im, [at(297, 90), at(306, 100), at(312, 88)], 'c03a5b', 3, 2)
    # скотч
    for u, v in ((-4, -2), (326, -4), (-6, 222)):
        plane(im, poly((u, v + 10), (u + 18, v), (u + 26, v + 10), (u + 8, v + 20)), 'fce497'); stroke(im, [at(u + 5, v + 11), at(u + 19, v + 4)], 'ffffff', 1)
    # фотограф любуется работой
    part(im, [(-10, 270, 1), (76, 270, 1), (78, 300, 1), (-10, 300, 1)], '402b2f')
    lay(im, layer(npc_kirill, -52, 124, 1.18, tilt=-6, mood='smirk'))
    x, y = spot(chair, 104, 12, 1.5, ((60, 79), (68, 81), (77, 81), (85, 77))[f], 9); glint(im, x, y, (4, 8, 11, 6)[f])
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'chair.png')
