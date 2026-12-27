"""«Последняя котлета», экран 2: дуэль. Две вилки над одной котлетой, Римма Аркадьевна смотрит в упор.
Сзади Кирилл и Лёша боятся дышать. Движутся вилки и искра между ними.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_kirill, npc_lesha, npc_rimma  # noqa: E402
from shots.canteen import hall, poster, table  # noqa: E402
from shots.common import SKINS, cutlet, glint, lay, layer, part  # noqa: E402
from shots.body import arm, cuff, front, grip, torso  # noqa: E402
from shots.cutlets import H, HERO, R1, R2, R3, RED, W, fork, plate  # noqa: E402


def draw(f=0, skin=1):
    f, sk = int(f) % 4, SKINS[int(skin)]
    im = Img(W, H)
    hall(im, 206, 96, 96, 36, 300, 142)
    poster(im, 214, 44, .4)
    lay(im, layer(npc_kirill, 14, 60, .78, tilt=6, props=False)); lay(im, layer(npc_lesha, 116, 68, .74, tilt=-8, mood='clench'))
    table(im, 14, 232, 168, 12, 40)
    d = (0, 1, 0, -1)[f]
    x, y, k = 346, 2, 1.26
    arm(im, (x + 112 * k, y + 120 * k), (x + 120 * k, 212), (x + 98 * k, 250), k, (R1, R2, R3, '3a1a16')); torso(im, x, y, k, 196, R1, R2)
    lay(im, layer(npc_rimma, x, y, k, tilt=-6, mood='duel'))
    # стол дуэли
    part(im, [(0, 192, 1), (512, 186, 1), (512, 300, 1), (0, 300, 1)], 'ae6942'); stroke(im, [(0, 193), (512, 187)], 'debd52', 3)
    for a, b in (((60, 192), (-60, 300)), ((170, 191), (130, 300)), ((290, 190), (330, 300)), ((410, 189), (540, 300))):
        stroke(im, [a, b], '94432e', 1, 2)
    plate(im, 158, 228, 78, '80432e'); cutlet(im, 158, 216, 1.2)
    # Римма: рука из плеча, локоть на столе
    w = (316 + d, 218); arm(im, (x + 18 * k, y + 123 * k), (x + 10 * k, 230), w, k, RED)
    a, b = front(w, 183, k); fork(im, 182 + d, b - 4, 183, 1.1, a - 170); grip(im, w, 183, k, SKINS[1], -1, 'c03a5b', True); cuff(im, w, 183, k, R3, '3a1a16')
    # герой ближе к зрителю, рука крупнее
    w = (28 - d, 222); arm(im, (-90, 330), (-34, 250), w, 1.36, HERO)
    a, b = front(w, -5, 1.36); fork(im, 134 - d, b - 5, -3, 1.1, 60); grip(im, w, -5, 1.36, sk); cuff(im, w, -5, 1.36, 'ffffff', 'c0a6ae')
    glint(im, 158, 178, (4, 9, 13, 7)[f], 'fce497')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'cutlet.png')
