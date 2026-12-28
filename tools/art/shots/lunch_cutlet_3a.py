"""«Последняя котлета», экран 3а: Римма Аркадьевна режет котлету на равные доли по линейке. Рядом счёты и ведомость «ЗАРПЛАТА Х2».
Движутся нож и костяшка на счётах.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_rimma  # noqa: E402
from shots.canteen import hall, sheet  # noqa: E402
from shots.common import SKINS, lay, layer, letters, part  # noqa: E402
from shots.body import torso  # noqa: E402
from shots.arms import pinch_, place, sleeve_  # noqa: E402
from shots.cutlets import H, R1, R2, R3, RED, W, fork, knife, plate  # noqa: E402


def draw(f=0):
    im = Img(W, H)
    hall(im, 250, 60, 130, 6, 370, 128)
    px, py, k = 187, -2, 1.08
    torso(im, px, py, k, 186, R1, R2); lay(im, layer(npc_rimma, px, py, k, tilt=6, mood='count'))
    part(im, [(0, 184, 1), (512, 184, 1), (512, 300, 1), (0, 300, 1)], 'ae6942'); stroke(im, [(0, 185), (512, 185)], 'debd52', 3)
    for a, b in (((40, 186), (-60, 300)), ((130, 186), (90, 300)), ((370, 186), (410, 300)), ((460, 186), (560, 300))):
        stroke(im, [a, b], '94432e', 1, 2)
    # ведомость прислонена к графину
    g = part(im, [(38, 84), (62, 84), (62, 110), (84, 136), (86, 188), (16, 188), (18, 136), (38, 110)], '81b7e2'); part(im, [(62, 110), (84, 136), (86, 188), (66, 188), (66, 140)], '456fa6', g); stroke(im, [(28, 140), (28, 180)], 'ffffff', 4, 3, g); part(im, [(34, 74, 1), (66, 74, 1), (64, 88, 1), (36, 88, 1)], 'debd52')
    q = [(8, 120), (128, 114), (134, 204), (12, 212)]; part(im, [(x + 5, y + 4, 1) for x, y in q], '80432e'); at = sheet(im, q, 0)
    letters(im, 'ЗАРПЛАТА', lambda u, v: at(.08 + u / 118, .1 + v / 90), 2, '415069'); letters(im, '2', lambda u, v: at(.52 + u / 118, .38 + v / 90), 8, '9e1e26'); stroke(im, [at(.16, .4), at(.42, .8)], '9e1e26', 8, 8); stroke(im, [at(.42, .4), at(.16, .8)], '9e1e26', 8, 8)
    for v in (.27, .9):
        stroke(im, [at(.08, v), at(.9, v)], '997d84', 2)
    # счёты
    o = part(im, [(392, 96, 1), (500, 90, 1), (508, 206, 1), (396, 214, 1)], '80432e'); part(im, [(402, 105, 1), (491, 100, 1), (497, 197, 1), (405, 204, 1)], '3a1a16', o); stroke(im, [(393, 97), (500, 91)], 'cd8d59', 3)
    for i in range(6):
        y = 114 + i * 16; stroke(im, [(402, y), (495, y - 5)], 'debd52', 1)
        n = (3, 6, 2, 5, 4, 7)[i]
        for j in range(8):
            x = 407 + j * 7.5 + (22 if j >= n else 0)
            if i == 2 and j == 2:
                x -= (0, 7, 16, 7)[f]
            part(im, [(x, y - 5.5 - j * .4), (x + 3, y - 7 - j * .4), (x + 6, y - 5 - j * .4), (x + 6, y + 4 - j * .4), (x + 3, y + 6 - j * .4), (x, y + 4 - j * .4)], '2a191c' if j in (3, 4) else 'c03a5b')
    # тарелка, линейка, доли
    plate(im, 256, 226, 96, '80432e')
    d = (0, 3, 6, 3)[f]
    for i in range(5):
        x = 221 + i * 15; hgt = (13, 19, 21, 19, 13)[i]
        c = part(im, [(x, 219 - hgt, 1), (x + 12, 219 - hgt, 1), (x + 12, 229, 1), (x, 229, 1)] if 0 < i < 4 else ([(x + 12, 205, 1), (x + 12, 229, 1), (x + 3, 228), (x - 3, 218), (x + 3, 208)] if i == 0 else [(x, 205, 1), (x, 229, 1), (x + 9, 228), (x + 15, 218), (x + 9, 208)]), '94432e')
        part(im, [(x, 219 - hgt, 1), (x + 12, 219 - hgt, 1), (x + 12, 225 - hgt, 1), (x, 226 - hgt, 1)], 'b86640', c); part(im, [(x, 224, 1), (x + 12, 224, 1), (x + 12, 230, 1), (x, 230, 1)], '6c2418', c)
        im.rect(x + 5, 214, 3, 2, 'e3775c'); im.rect(x + 8, 219, 2, 2, '5b1018')
    r = part(im, [(196, 234, 1), (318, 234, 1), (320, 246, 1), (194, 246, 1)], 'fce497'); stroke(im, [(194, 246), (320, 246)], 'ae6942', 2)
    for i in range(25):
        stroke(im, [(198 + i * 4.9, 235), (198 + i * 4.9, 242 if i % 4 == 0 else 238)], '80432e', 1, 1, r)
    # обе руки из плеч, локти на столе, приборы сходятся над тарелкой
    w = (152, 196); sleeve_(im, (px + 28 * k, py + 126 * k), (128, 208), w, k, RED); q = place(*w, 18, k, -1); a = q((54, 4))[0]; pinch_(im, q, SKINS[1], k, lambda: fork(im, a[0] + 30, a[1] + 10, 18, .9, 78), 'c03a5b')
    w = (354 - d, 176 + d * .5); sleeve_(im, (px + 100 * k, py + 126 * k), (384, 206), w, k, RED); q = place(*w, 150, k, 1); b = q((54, 4))[0]; pinch_(im, q, SKINS[1], k, lambda: knife(im, b[0] - 41, b[1] + 24, 150, .9, 92), 'c03a5b')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'cutlet.png')
