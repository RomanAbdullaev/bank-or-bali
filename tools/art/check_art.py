"""Приёмка портретов 128×128 по порогам, снятым с рисунков дизайнера (docs/art-characters.md, «Приёмка»).

python3 tools/art/check_art.py портрет.png [ещё.png …] — код выхода 1, если что-то не прошло.
Проверка ловит типовой брак, но не заменяет просмотр глазами рядом с эталоном.
"""
import os
import sys

from pix import load_png

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = [os.path.join(HERE, 'hand', 'faces', n) for n in ('palych.png', 'c_granny.png')]
SKIN = {'ffecdb', 'ffebdb', 'ffe9dc', 'ffc6b5', 'fec6b4', 'fecdaf', 'f8a691', 'e9ac9a', 'd78579', 'cb7053', 'bf694c',
        'cd8d59', 'ae6942', 'a26342', '94432e', '80432e', '6c2418'}


def grid(path):
    im = load_png(path)
    return im, [[None if im.px[y * im.w + x] is None else '%02x%02x%02x' % im.px[y * im.w + x][:3] for x in range(im.w)] for y in range(im.h)]


def mirror(g, y0, y1, x0, x1, key=lambda c: c, span=20):
    """Наибольшая доля совпадений с собственным отражением по всем осям рядом с центром."""
    best, w = 0, x1 - x0
    for d in range(-span, span + 1):
        n = ok = 0
        for y in range(y0, y1):
            r = [key(c) for c in g[y][x0:x1]]
            for x in range(max(0, d), w + min(0, d)):
                n += 1
                ok += r[x] == r[w - 1 + d - x]
        best = max(best, ok / n)
    return best


def checker(g):
    """Узлы шахматного дизеринга 3×3."""
    h, w, n = len(g), len(g[0]), 0
    for y in range(h - 2):
        for x in range(w - 2):
            a, b = g[y][x], g[y][x + 1]
            n += a is not None and b is not None and a != b and all(g[y + j][x + i] == (b if (i + j) % 2 else a) for j in range(3) for i in range(3))
    return n


def largest_skin(g):
    """Доля самого большого одноцветного пятна кожи."""
    h, w = min(105, len(g)), len(g[0])
    todo = {(x, y) for y in range(h) for x in range(w) if g[y][x] in SKIN}
    total, best = len(todo), 0
    while todo:
        q, n = [todo.pop()], 0
        while q:
            x, y = q.pop()
            n += 1
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in todo and g[p[1]][p[0]] == g[y][x]:
                    todo.discard(p)
                    q.append(p)
        best = max(best, n)
    return best / max(1, total)


def shoulders(a, b):
    """Совпадение силуэтов плеч, строки 100–127."""
    i = u = 0
    for y in range(100, 128):
        for p, q in zip(a[y], b[y]):
            i += p is not None and q is not None
            u += p is not None or q is not None
    return i / u


def check(path, others=()):
    im, g = grid(path)
    if (im.w, im.h) != (128, 128):
        return [('холст 128×128', '%d×%d' % (im.w, im.h), False)]
    px = [p for p in im.px if p is not None]
    ys = [y for y in range(128) if any(g[y])]
    colors = len({p[:3] for p in px})
    m, s, c, k = mirror(g, 20, 100, 24, 104), mirror(g, 0, 128, 0, 128, bool, 12), checker(g), largest_skin(g)
    out = [('альфа только 0 или 255', '', all(p[3] == 255 for p in px)),
           ('цветов 18–32', colors, 18 <= colors <= 32),
           ('макушка не выше строки 4, низ до 127', '%d–%d' % (ys[0], ys[-1]), ys[0] >= 4 and ys[-1] == 127),
           ('зеркальность лица ≤ 57 %', '%.1f %%' % (m * 100), m <= .57),
           ('зеркальность силуэта ≤ 97 %', '%.1f %%' % (s * 100), s <= .97),
           ('шахматный дизеринг ≤ 10 узлов', c, c <= 10),
           ('крупнейшее пятно кожи ≤ 50 %', '%.1f %%' % (k * 100), k <= .5)]
    for name, o in others:
        v = shoulders(g, o)
        if v > .97:
            out.append(('плечи не повторяют ' + name, '%.1f %%' % (v * 100), False))
    return out


if __name__ == '__main__':
    paths = sys.argv[1:] or REFS
    grids = [(os.path.basename(p), grid(p)[1]) for p in dict.fromkeys(paths + REFS)]
    bad = 0
    for p in paths:
        res = check(p, [o for o in grids if o[0] != os.path.basename(p) and len(o[1]) == 128])
        fails = [r for r in res if not r[2]]
        bad += bool(fails)
        print('%s  %s' % ('OK  ' if not fails else 'БРАК', p))
        for r in res:
            print('   %s %s: %s' % ('+' if r[2] else '-', r[0], r[1]))
    sys.exit(1 if bad else 0)
