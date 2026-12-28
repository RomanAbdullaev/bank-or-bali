"""«Т-Коин», экран 1: Фил за складным столиком протягивает монету и тычет в график, пробивший лист.

Рисунок — утверждённый кадр (lunch_fil_1.png, пиксель в пиксель из docs/art/chars/shot-fil.png), его не перерисовывать.
Здесь только движение и тон кожи героя: нулевой кадр с тоном 1 совпадает с утверждённым полностью.
Движется: дождь; голубь на урне моргает — он слушает внимательнее героя.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pix import Img, load_png, rgb  # noqa: E402

W, H = 512, 300
RAIN = '6f82a0'
STREET = {'415069', '5b6d89', '37435a', '2f3749', '161a26', '2a3042', '53647f', '4c5c77'}
# свет, основной, тень, глубокая тень — голова героя со спины
SKIN = ('ffc6b5', 'f8a691', 'd78579', 'cb7053')
SKINS = {2: ('f8a691', 'd78579', 'cb7053', '94432e'), 3: ('cd8d59', 'ae6942', 'a26342', '80432e'), 4: ('a26342', '94432e', '80432e', '6c2418')}

BASE = ['%02x%02x%02x' % tuple(c[:3]) for c in load_png(os.path.join(HERE, 'lunch_fil_1.png')).px]


def at(x, y):
    return BASE[y * W + x]


def open_air(x, y):
    """Улица, а не голубь и не герой: их куртка и перья тех же цветов."""
    return not (x < 60 and y > 143) and not (x > 355 and y > 85)


def drops():
    return [(x, y) for y in range(H) for x in range(W) if at(x, y) == RAIN and open_air(x, y)]


def draw(f=0, skin=1, lady=False):
    f, skin = int(f) % 4, int(skin)
    px = list(BASE)
    if f:
        rain = drops()
        for x, y in rain:                      # стена под каплей — как рядом с ней
            a = b = x
            while a > 0 and at(a, y) == RAIN:
                a -= 1
            while b < W - 1 and at(b, y) == RAIN:
                b += 1
            px[y * W + x] = at(a, y) if at(a, y) in STREET else at(b, y)
        clean = list(px)
        for x, y in rain:                      # капля летит вниз и влево
            x, y = x - 3 * f, y + 11 * f
            if 0 <= x and y < H and open_air(x, y) and clean[y * W + x] in STREET:
                px[y * W + x] = RAIN
    if f == 3:                                 # голубь моргает
        for y in range(149, 154):
            for x in range(42, 47):
                if at(x, y) in ('debd52', '2a191c'):
                    px[y * W + x] = '8797b0' if y == 151 else '415069'
    if skin != 1:
        to = dict(zip(SKIN, SKINS[skin]))
        for y in range(130, 210):
            for x in range(410, 474):
                px[y * W + x] = to.get(px[y * W + x], px[y * W + x])
    im = Img(W, H)
    for i, c in enumerate(px):
        im.set(i % W, i // W, rgb(c))
    if lady:                                   # тот же кадр, волосы собраны в хвост
        from shots.arms import tail_
        tail_(im, 455, 187, 1.05, [(436, 150), (491, 150), (489, 168), (478, 181), (464, 189), (446, 190), (436, 172)], (432, 165), f)
    return im


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'lunch_fil_1.png')
