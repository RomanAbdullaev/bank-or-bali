"""«Курилка знает всё», развязка: курилка в дыму, видны трясущиеся плечи, угольки сигарет и силуэт героя. На перилах голубь: теперь и он в курсе.

Движутся клубы, плечи и «ХА».
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from shots.common import letters, part, pigeon  # noqa: E402
from shots.porch import H, S0, S1, S2, S3, W, window, yard  # noqa: E402
from shots.smoke import back, back_f, puff  # noqa: E402

DIM = ('5b6d89', '415069', '2f3749', '222838')
INK = ('402b2f', '2a191c', '161a26', '161a26')


def draw(f=0, lady=False):
    f = int(f) % 4
    im = Img(W, H)
    yard(im); window(im)
    for i, (x, y, r) in enumerate(((60, 60, 50), (300, 24, 46), (446, 60, 52), (180, 112, 50), (380, 122, 46))):
        puff(im, x + (0, 3, 5, 3)[(f + i) % 4], y, r, ('5b6d89', '415069', '415069'))
    # охрана: плечи трясутся не в такт
    for i, (x, y, k) in enumerate(((78, 74, .95), (184, 92, .82), (436, 66, 1.0))):
        back(im, x, y + (0, 5, 0, 5)[(f + i) % 4], k, (DIM[0], DIM[1], DIM[2], DIM[3]), DIM, DIM, cap=(DIM[1], DIM[2], DIM[3], DIM[3]), collar=DIM[2])
    stroke(im, [(0, 206), (512, 206)], S3, 12, 12); stroke(im, [(0, 203), (512, 203)], S0, 4, 4)
    pigeon(im, 356, 6)
    for i, (x, y, r) in enumerate(((14, 226, 56), (138, 236, 54), (474, 230, 58), (360, 256, 44))):
        puff(im, x + (0, 4, 7, 4)[(f + i) % 4], y, r)
    # герой: чёрный силуэт стоит посреди этого
    (back_f if lady else back)(im, 290, 84, 1.06, INK, INK, INK, collar='402b2f')
    for i, (x, y, r) in enumerate(((226, 270, 48), (338, 278, 46), (70, 282, 58), (446, 286, 56))):
        puff(im, x + (0, -4, -7, -4)[(f + i) % 4], y, r, ('eee2e6', 'b9c4d4', '8797b0'))
    for x, y in ((118, 150), (226, 146), (482, 128)):        # угольки в дыму
        part(im, [(x - 4, y), (x, y - 4), (x + 4, y), (x, y + 4)], 'e3775c'); im.rect(x - 1, y - 1, 3, 3, 'fce497')
    for i, (x, y, k) in enumerate(((34, 30, 5), (134, 48, 4), (232, 20, 6), (336, 40, 4), (420, 16, 5))):
        if (f + i) % 4 != 3:
            letters(im, 'XА', lambda u, v, x=x, y=y: (x + u, y + v - (f + i) % 4 * 2), k, 'eee2e6')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'tolik_mock.png')
