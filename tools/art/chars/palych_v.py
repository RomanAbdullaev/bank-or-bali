"""Палыч для кат-сцен — рисунок дизайнера tools/art/hand/faces/palych.png, пиксель в пиксель. ЕГО ЛИЦО НЕ ПЕРЕРИСОВЫВАТЬ.

Кадр берёт этот же рисунок в нужном масштабе (raster → shots.common.layer). Меняется только ткань пиджака: сцена «Пиджак для Палыча».
Мимики нет: talk и blink рисунок не меняют; грустный рот ('flat') — тот же, что был в первых обедах (lunch_kit.palych).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img, load_png  # noqa: E402

raster = True
USES = ()
JACKETS = {'classic': ('456fa6', '263b84', '222838'), 'white': ('ffffff', 'eee2e6', 'c0a6ae'), 'motley': ('b0a0ff', '9b7bff', '7456b8')}
DOTS = ('c03a5b', 'debd52', '8fe3a0', '81b7e2', 'e3775c')
CLOTH = ('402b2f', '2a191c', '1c1117', '161a26')
SAD = ('flat', 'shock', 'angry')
jacket = None


def draw(talk=False, blink=False, mood=None):
    import lunch_kit
    im = lunch_kit.palych(None, 'flat' if mood in SAD else None)
    if jacket:
        r = JACKETS[jacket]
        for y in range(84, 128):
            for x in range(128):
                p = im.get(x, y)
                if p is None or max(p[:3]) >= 90 or (p[0] > 70 and p[1] < 30):
                    continue
                v = sum(p[:3]); c = r[0 if v > 215 else 1 if v > 90 else 2]
                if jacket == 'motley':
                    j = y // 9; u, w = (x + j % 2 * 6) % 13 - 6, y % 9 - 4
                    if abs(u) + abs(w) <= 3:
                        c = DOTS[((x + j % 2 * 6) // 13 + j) % 5]
                im.set(x, y, c)
    return im



def pin(m, on):
    """Значок на лацкане: у рисунка он там, где в кадре начинается рукав, поэтому переезжает ближе к вороту."""
    from shots.common import part
    im, k = m.im, m.k; e = lambda x, y, r: [(m.x + (x + r * math.cos(i * math.tau / 14)) * k, m.y + (y + r * math.sin(i * math.tau / 14)) * k) for i in range(14)]
    part(im, e(25, 129, 7.5), m.cloth[1]); part(im, e(39, 126, 5.4), 'ae6942'); part(im, e(38.6, 125.4, 4.8), 'debd52'); part(im, e(37.4, 124, 2.2), 'fff0d9')


def below(m):
    """Продолжение рисунка ниже его края: ворс ткани, рубашка, галстук и значок не обрываются по линейке."""
    from shots.common import part
    if m.y + 129 * m.k >= m.bottom:
        return
    im, k = m.im, m.k

    def q(*p):
        return [(m.x + a * k, m.y + b * k) + tuple(h) for a, b, *h in p]
    if m.cloth is CLOTH:
        for y in range(int(m.y + 127 * k), min(m.bottom, im.h)):
            for x in range(max(0, int(m.x)), min(im.w, int(m.x + 128 * k))):
                p = im.px[y * im.w + x]; p = p if isinstance(p, str) else p and '%02x%02x%02x' % tuple(p[:3])
                if p == CLOTH[1] and (x // 2 * 7919 + y // 2 * 104729 + x // 2 * (y // 2) * 31) % 17 < 2:
                    im.set(x, y, CLOTH[0])
    o = part(im, q((53, 126, 1), (97, 126, 1), (90, 146), (77, 172, 1), (64, 148)), 'eee2e6'); part(im, q((88, 126), (97, 126), (90, 146), (77, 172), (80, 150)), 'd6c0c7', o)
    t = part(im, q((70, 126, 1), (82, 126, 1), (87, 150), (78, 170, 1), (70, 152)), '820f0f', o); part(im, q((74, 126), (82, 126), (84, 148), (77, 162), (75, 146)), '9e1e26', t)
    part(im, [(m.x + (25 + 6 * math.cos(i * math.tau / 12)) * k, m.y + (129 + 6 * math.sin(i * math.tau / 12)) * k) for i in range(12)], 'debd52', {(x, y) for y in range(int(m.y + 127.5 * k), im.h) for x in range(im.w)}); part(im, q((22, 127), (28, 127), (27, 130), (23, 130)), 'fff0d9')


def scaled(im, k, at, w, h):
    """Рисунок в масштабе k: at(x, y) — точка рисунка для точки кадра. Лесенки сглажены по правилу EPX, новых цветов нет."""
    n, src = 4, [im.px, im.w, im.h]
    for _ in range(2):
        px, W, H = src; out = [None] * (W * H * 4)
        for y in range(H):
            for x in range(W):
                p = px[y * W + x]; a = px[(y - 1) * W + x] if y else p; d = px[(y + 1) * W + x] if y < H - 1 else p
                c = px[y * W + x - 1] if x else p; b = px[y * W + x + 1] if x < W - 1 else p
                i = 2 * y * 2 * W + 2 * x
                out[i] = a if c == a and c != d and a != b else p
                out[i + 1] = b if a == b and a != c and b != d else p
                out[i + 2 * W] = c if d == c and d != b and c != a else p
                out[i + 2 * W + 1] = d if b == d and b != a and d != c else p
        src = [out, W * 2, H * 2]
    o = Img(w, h); px, W, H = src
    for y in range(h):
        for x in range(w):
            u, v = at(x + .5, y + .5); i, j = int(u * n), int(v * n)
            if u >= 0 and v >= 0 and i < W and j < H:
                o.px[y * w + x] = px[j * W + i]
    return o


if __name__ == '__main__':
    draw().save(sys.argv[1] if len(sys.argv) > 1 else 'face.png')
