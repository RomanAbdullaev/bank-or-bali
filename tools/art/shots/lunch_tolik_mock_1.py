"""«Курилка знает всё», экран 1: Толик животом на перилах изображает того, кто застрял в узком окне туалета.

Что видит зритель: 1) сплющенное лицо между ладонями — это рама; 2) над головой дрыгаются ноги в коричневых ботинках героя; 3) двое охранников со спины.
Движутся ноги, рот и дым.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_tolik  # noqa: E402
from shots.body import arm, cuff, flat  # noqa: E402
from shots.common import SKINS, lay, layer, letters, part  # noqa: E402
from shots.porch import H, S0, S1, S2, S3, W, window, yard  # noqa: E402
from shots.smoke import BLACK, NAVY, back, cig, wisp  # noqa: E402

SK = SKINS[1]


def leg(im, s, u, x=262):
    """Нога вверх от таза за спиной: s — сторона, u — взмах."""
    def q(*p):
        return [(x + (a + u) * s, b - abs(u) * .4) + tuple(h) for a, b, *h in p]
    hip = [(x + 6 * s, 118), (x + 50 * s, 112)]
    o = part(im, [hip[0], hip[1]] + q((78, 70), (84, 36), (58, 34), (46, 66)), NAVY[1]); part(im, [hip[1]] + q((78, 70), (84, 36), (72, 35), (64, 70)), NAVY[2], o); stroke(im, q((52, 74), (62, 66), (76, 72)), NAVY[3], 3, 1, o); stroke(im, q((56, 40), (62, 60)), NAVY[0], 3, 1, o)
    stroke(im, q((58, 36), (84, 38)), NAVY[3], 5, 5)
    b = part(im, q((56, 34), (58, 14), (72, 8), (100, 2), (118, 8), (116, 18), (90, 24), (85, 36)), '80432e'); part(im, q((60, 16), (72, 10), (98, 4), (92, 12), (72, 18)), 'cd8d59', b); part(im, q((85, 36), (90, 24), (116, 18), (112, 24), (92, 32)), '6c2418', b)
    stroke(im, q((56, 12), (74, 4), (102, -3), (120, 5)), '2a191c', 6, 6)                 # подошва кверху
    for i in range(3):
        stroke(im, q((70 + i * 8, 24 - i * 2), (76 + i * 8, 16 - i * 2)), 'ffe5ce', 2)


def draw(f=0):
    f = int(f) % 4
    im = Img(W, H)
    yard(im, 348); window(im)
    # пол крыльца
    part(im, [(0, 226, 1), (512, 226, 1), (512, 300, 1), (0, 300, 1)], S1); stroke(im, [(0, 227), (512, 227)], S0, 3)
    u = (0, 10, 2, -8)[f]
    leg(im, -1, u); leg(im, 1, -u)
    part(im, [(196, 130), (206, 104), (236, 92), (290, 92), (320, 104), (330, 130), (320, 160), (206, 160)], BLACK[1]); part(im, [(206, 108), (236, 94), (290, 94), (262, 102), (222, 112)], BLACK[0])
    x, y, k = 188, 88, 1.14
    lay(im, layer(npc_tolik, x, y, k, tilt=-9 + (0, 2, 0, -2)[f], mood='stuck', talk=f in (1, 2)))
    part(im, [(x + 6, y + 126 * k, 1), (x + 124 * k, y + 126 * k, 1), (x + 122 * k, 250, 1), (x + 10, 250, 1)], BLACK[1])
    # перила: он лежит на них животом
    for px in (20, 132, 392, 498):
        part(im, [(px - 4, 246, 1), (px + 4, 246, 1), (px + 4, 300, 1), (px - 4, 300, 1)], S2); stroke(im, [(px - 2, 246), (px - 2, 300)], S0, 2)
    im.rect(0, 238, W, 13, S3); im.rect(0, 236, W, 5, 'b9c4d4')
    # ладони — боковины узкого окна
    for s in (-1, 1):
        w = (262 + 82 * s, 196); arm(im, (262 + 56 * s, 214), (262 + 106 * s, 238), w, k, BLACK)
        flat(im, w, -90 - 5 * s, k, SK, -s); cuff(im, w, -90 - 5 * s, k, BLACK[0], BLACK[2])
    # рама, которую видят все
    if f != 3:
        for a, b in (((190, 74), (334, 74)), ((190, 74), (190, 128)), ((334, 74), (334, 128))):
            n = 6 if a[1] == b[1] else 3
            for i in range(n):
                p, q = [(a[0] + (b[0] - a[0]) * (i + t) / n, a[1] + (b[1] - a[1]) * (i + t) / n) for t in (.15, .7)]; stroke(im, [p, q], 'fce497', 3, 3)
    # зрители
    back(im, 58, 118, .98, SKINS[2], BLACK, cap=NAVY, collar=BLACK[2]); back(im, 450, 122, .98, SKINS[3], BLACK, cap=NAVY, collar=BLACK[2])
    for a, c in ((58, 118), (450, 122)):
        letters(im, 'ОXРАНА', lambda u, v, a=a, c=c: (a - 40 + u, c + 104 + v), 3, 'debd52')
    cig(im, (92, 176), (112, 170)); wisp(im, 114, 166, f, 90); cig(im, (416, 180), (396, 175)); wisp(im, 393, 171, f + 1, 90)
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'tolik_mock.png')
