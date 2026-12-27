"""«Новая прошивка», экран 3в: Кирилл захлопнул ноутбук и прижал к себе, на крышке динозавр; вторая рука — за крышкой.
Провод выдернут и висит из форточки. Движутся рот и искры на конце провода.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401

from shots.common import finger, glint, part  # noqa: E402
from shots.porch import K0, K1, K2, N, S0, S1, S2, S3, S4, SK, H, W, cable, cuff, dino, kirill, sleeve, window, yard  # noqa: E402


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
    dino(im, lambda u, w: at(62 + u, 6 + w), 1.9)
    # левая рука от плеча обнимает снизу
    sleeve(im, [(150, 178), (186, 166), (210, 184), (214, 214), (262, 222, 1), (264, 250, 1), (204, 256), (164, 240), (146, 210)], [(150, 214), (170, 228), (206, 236), (262, 236), (264, 250), (204, 256), (164, 240)], ([(196, 184), (204, 200), (198, 216)], [(214, 214), (224, 224), (222, 236)]), ([(158, 184), (184, 174)],))
    h = part(im, [(260, 224), (280, 218), (296, 220), (300, 236), (288, 248), (262, 250)], SK[1]); part(im, [(262, 240), (296, 236), (288, 250), (262, 252)], SK[2], h)
    for i in range(4):
        finger(im, (288, 220 + i * 7), (310, 214 + i * 7), (326 - i * 3, 217 + i * 6), 10, SK)
    cuff(im, (260, 221), (263, 251), 10)
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else '3c.png')
