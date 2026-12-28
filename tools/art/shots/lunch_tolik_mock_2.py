"""«Курилка знает всё», экран 2: Толик хохочет до слёз и хлопает героя по плечу, фуражка съехала на ухо.

Движутся рука на плече, слёзы, рот и фуражка.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_tolik  # noqa: E402
from shots.body import arm, cuff, flat  # noqa: E402
from shots.common import SKINS, lay, layer, part  # noqa: E402
from shots.porch import H, W, window, yard  # noqa: E402
from shots.smoke import BLACK, back, cap, puff, wisp  # noqa: E402
from shots.view import View  # noqa: E402

SK = SKINS[1]


def draw(f=0, skin=1):
    f, sk = int(f) % 4, SKINS[int(skin)]
    im = Img(W, H)
    yard(im, 300); window(im, 20, 96, -60, 60)
    wisp(im, 306, 200, f, 120, '6f82a0'); puff(im, 326, 40 - f * 2, 26, ('8797b0', '6f82a0', '5b6d89'))
    x, y, k = 48, 22 + (0, 3, 0, 2)[f], 1.62; t = -10
    o = part(im, [(x + 1, y + 122 * k, 1), (x + 127 * k, y + 122 * k, 1), (x + 124 * k, 300, 1), (x - 6, 300, 1)], BLACK[1]); part(im, [(x + 112 * k, y + 120 * k, 1), (x + 128 * k, y + 120 * k, 1), (x + 126 * k, 300, 1), (x + 104 * k, 300, 1)], BLACK[2], o)
    lay(im, layer(npc_tolik, x, y, k, tilt=t, mood='laugh', talk=f != 2)); cap(im, x, y, k, t, 6, 4 + (0, 1, 0, 2)[f], 13 + (0, 2, 0, -2)[f])
    # слёзы
    v = View(im, npc_tolik, x, y, k, t); d = (0, 5, 11, 18)[f]
    for a, b in ((40, 58 + d), (88, 56 + (d + 8) % 20)):
        p, q = v.pt((a, b)); part(im, [(p, q - 7), (p + 5, q + 2), (p, q + 7), (p - 5, q + 2)], '81b7e2'); im.rect(int(p) - 1, int(q), 2, 3, 'ffffff')
    # герой со спины и рука на его плече
    back(im, 440, 62, 1.28, sk)
    b = (0, -14, -5, 0)[f]; w = (322, 206 + b)
    arm(im, (x + 112 * k, y + 118 * k), (266, 250), w, k, BLACK); flat(im, w, -16, k * .96, SK, 1); cuff(im, w, -16, k, BLACK[0], BLACK[2])
    if f in (0, 3):
        for a, c in (((338, 164), (328, 148)), ((358, 156), (356, 138)), ((378, 156), (386, 140))):
            stroke(im, [a, c], 'fce497', 4, 2)
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'tolik_mock.png')
