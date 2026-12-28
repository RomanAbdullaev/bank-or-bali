"""«Последняя котлета», экран 3б: котлета на вилке огромная, как трофей. В глубине Римма Аркадьевна пишет в блокнот, не глядя в него: глядит на вас.
На открытой странице красная линия идёт вниз. Движутся перо, пар и пюре.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_rimma  # noqa: E402
from shots.canteen import hall, poster  # noqa: E402
from shots.common import SKINS, cutlet, glint, lay, layer, part  # noqa: E402
from shots.body import torso  # noqa: E402
from shots.arms import aim, hold, hold_wrist, place, rest, sleeve_, write  # noqa: E402
from shots.cutlets import H, HERO, R1, R2, R3, RED, W, fork, plate  # noqa: E402


def draw(f=0, skin=1):
    f, sk = int(f) % 4, SKINS[int(skin)]
    im = Img(W, H)
    hall(im, 360, 84, 250, 20, 470, 132)
    poster(im, 262, 34, .36)
    x, y, k = 322, 16, 1.06
    torso(im, x, y, k, 190, R1, R2); lay(im, layer(npc_rimma, x, y, k, tilt=-4, mood='cold'))
    part(im, [(216, 178, 1), (512, 174, 1), (512, 240, 1), (188, 244, 1)], '94432e'); stroke(im, [(216, 178), (512, 174)], 'cd8d59', 3); part(im, [(188, 244, 1), (512, 240, 1), (512, 256, 1), (188, 260, 1)], '3a1a16')
    # блокнот: кривая зарплаты вниз
    part(im, [(344, 200, 1), (432, 197, 1), (440, 239, 1), (334, 242, 1)], '263b84'); o = part(im, [(348, 198, 1), (428, 195, 1), (436, 235, 1), (338, 238, 1)], 'ffecdb'); stroke(im, [(349, 199), (428, 196)], '2a191c', 3)
    for v in (209, 219, 229):
        stroke(im, [(346 - (v - 209) * .25, v), (430 + (v - 209) * .15, v - 3)], 'c0a6ae', 1, 1, o)
    d, e = ((0, 0), (4, 3), (8, 6), (3, 2))[f]
    p = [(366, 205), (376, 209), (385, 206), (394, 216), (400 + d, 216 + e)]; stroke(im, p, 'c03a5b', 4, 4, o)
    # руки из плеч: левая держит страницу, правая пишет
    w = (310, 218); sleeve_(im, (x + 28 * k, y + 126 * k), (284, 206), w, k, RED); rest(im, place(*w, 2, k, -1), SKINS[1], k, 'c03a5b')
    w = aim(p[-1], 168, k, 1, (62, 2)); sleeve_(im, (x + 100 * k, y + 126 * k), (494, 212), w, k, RED); write(im, place(*w, 168, k, 1), SKINS[1], k, ('c03a5b', '2a191c', '5b1018'), 'c03a5b')
    # наш стол и пюре
    part(im, [(0, 208, 1), (232, 214, 1), (270, 300, 1), (0, 300, 1)], 'ae6942'); stroke(im, [(0, 208), (232, 214)], 'debd52', 3); plate(im, 62, 236, 84, '80432e')
    m = part(im, [(8, 232), (20, 214), (46, 204), (66, 208), (88, 206), (108, 218), (116, 232), (90, 242), (32, 242)], 'fce497'); part(im, [(88, 208), (108, 218), (116, 232), (90, 242), (50, 242), (92, 230)], 'debd52', m); stroke(im, [(30, 224), (52, 214), (74, 220), (92, 216)], 'debd52', 3, 2, m); part(im, [(48, 214), (62, 210), (76, 215), (62, 221)], 'ffc086', m)
    # трофей
    for i in range(12):                                    # лучи славы
        a = math.radians(i * 30 + 8); b = a + .24
        part(im, [(126, 88, 1)] + [(126 + 150 * math.cos(t), 88 + 112 * math.sin(t), 1) for t in (a, b)], '94432e', {(x, y) for y in range(206) for x in range(248)})
    part(im, [(126 + a * 2.7, 88 + b * 2.7) for a, b in ((-33, 2), (-26, -14), (-6, -21), (15, -19), (32, -7), (33, 9), (17, 20), (-9, 21), (-28, 14))], 'cd8d59')
    h = (156, 214); w = hold_wrist(h, -138, 1.4, 5); sleeve_(im, (400, 460), (280, 330), w, 1.4, HERO, ('ffffff', 'c0a6ae')); hold(im, h, -100, -138, 1.4, sk, lambda: fork(im, 128, 64, -100, 1.7, 118), 5); cutlet(im, 126, 88, 2.7)
    for x in (112, 124, 136, 148):                         # зубцы проткнули насквозь
        stroke(im, [(x - 4, 142), (x - 6, 122)], 'd6c0c7', 5, 3)
    stroke(im, [(107, 143), (145, 140)], '997d84', 6, 6)
    for i, x in enumerate((84, 128, 168)):
        a = (4, 6, -4, -6)[(f + i) % 4]; stroke(im, [(x, 34), (x + a, 24), (x - a, 13), (x + a, 2)], 'eee2e6', 4, 1)
    glint(im, 88, 66, (3, 7, 10, 6)[f], 'ffecdb')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'cutlet.png')
