"""«Сплетни Снежаночки», развязка «Не надо»: снова ногти, а папка придвинута к себе.

Что видит зритель: 1) растопыренная кисть с красным лаком; 2) пилка; 3) «СЕКРЕТНО» под её локтем, из папки торчит чей-то галстук.
Через секунду она подует на ногти. Деталь: лица нет, только губы трубочкой у верхнего края. Планы: флакон — передний, руки — средний, жакет — задний.
Движется: пилка и пыль.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from shots.body import solid  # noqa: E402
from shots.common import part  # noqa: E402
from shots.snezh import P2, cuff, grip, lacquer, limb, nailfile, secret, spread, woman  # noqa: E402

W, H = 512, 300


def draw(f=0):
    im = Img(W, H, '80432e')
    im.rect(0, 96, W, 80, '6c2418'); im.rect(0, 93, W, 4, 'b86640')
    woman(im, 99, -185, 2.3, bottom=170, tilt=-4, mood='stern')
    part(im, [(0, 152, 1), (W, 146, 1), (W, H, 1), (0, H, 1)], 'ae6942'); stroke(im, [(0, 152), (W, 146)], 'debd52', 2)
    for i in range(-4, 14):
        stroke(im, [(250 + (i * 56 - 250) * .8, 153), (i * 56 - (250 - i * 56) * .25, 300)], '80432e', 1, 2)
    # папка у локтя, из неё торчит галстук
    part(im, [(404, 190), (438, 184), (474, 196), (482, 226), (468, 232), (452, 210), (410, 206)], '456fa6'); stroke(im, [(430, 188), (464, 200), (474, 226)], '81b7e2', 3, 2)
    secret(im, [(300, 186), (430, 180), (450, 228), (306, 236)], 3)
    # левая кисть растопырена
    part(im, [(96, 158), (132, 160), (128, 184), (92, 184)], P2); part(im, [(392, 112), (426, 114), (430, 144), (392, 146)], P2)
    limb(im, (150, 88), (62, 188), (126, 212), 2.3); spread(im, 124, 211, 1.95, 74, flip=True); cuff(im, (126, 212), 74, 2.3)
    # правая с пилкой
    d = (0, 7, 0, -7)[f]
    limb(im, (356, 100), (446, 160), (388 + d, 150), 2.3)
    grip(im, 386 + d, 150, 1.95, -84, tool=lambda q: nailfile(im, (322 + d, 128), (226 + d, 154), 14)); cuff(im, (387 + d, 150), -84, 2.3)
    for i in range(7):
        x, y = 222 + (i * 17) % 50, 176 + (i * 19 + f * 11) % 44; im.rect(x, y, 2, 2, 'ffffff')
    lacquer(im, 484, 252, 1.3)
    solid(im, (0, 100, 298, 300), (298, 100, 460, 180), (455, 150, 512, 300))
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'gossip.png')
