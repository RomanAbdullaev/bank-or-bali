"""«Новая прошивка», экран 3в: Кирилл захлопнул ноутбук и прижал к себе, на крышке динозавр; вторая рука — за крышкой.
Провод выдернут и висит из форточки. Движутся рот и искры на конце провода.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401

from shots.common import glint, part  # noqa: E402
from shots.body import arm, cuff, flat  # noqa: E402
from shots.porch import K0, K1, K2, N, S0, S1, S2, S3, S4, SK, H, W, cable, dino, kirill, window, yard  # noqa: E402


def draw(f=0):
    im = Img(W, H)
    yard(im, 430)
    v = window(im, 30, 118, -60, 84); a = (0, 2, 0, -2)[f]
    cable(im, [v, (112, 34), (124, 80), (112 + a, 130), (120 + a, 164)], 5); im.rect(116 + a, 162, 9, 12, 'debd52'); im.rect(118 + a, 174, 2, 5, 'eee2e6'); im.rect(122 + a, 174, 2, 5, 'eee2e6')
    if f % 2:
        glint(im, 120 + a, 184, 7, 'fce497')
    # туловище
    b = part(im, [(136, 220), (150, 176), (200, 156), (300, 170), (350, 214), (356, 300, 1), (130, 300, 1)], K1); part(im, [(300, 172), (350, 214), (356, 300), (310, 300)], K2, b)
    kirill(im, 140, -14, 1.66, tilt=-10, talk=f in (0, 2), blink=True)
    # ноутбук крышкой к нам
    def at(u, w):
        return (252 + u + w * .1, 146 + w - u * .1)
    def q(*p):
        return [at(x, y) + (1,) for x, y in p]
    part(im, [(x + 5, y + 7, 1) for x, y, _ in q((0, 0), (196, 0), (196, 118), (0, 118))], K2)
    part(im, q((0, 112), (196, 112), (196, 124), (0, 124)), S4); o = part(im, q((0, 0), (196, 0), (196, 114), (0, 114)), S2); part(im, q((0, 0), (110, 0), (50, 114), (0, 114)), S1, o); stroke(im, [at(1, 2), at(195, 2)], S0, 4, 4, o)
    stroke(im, [at(172, 12), at(186, 28), at(180, 42)], S4, 2, 1, o)
    dino(im, lambda u, w: at(84 + u, 4 + w), 1.75)
    # левая рука от плеча обнимает снизу
    w = (252, 232); arm(im, (180, 190), (190, 244), w, 1.66, (K0, K1, K2, N)); flat(im, w, -6, 1.66, SK, -1); cuff(im, w, -6, 1.66, K0, K2)
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else '3c.png')
