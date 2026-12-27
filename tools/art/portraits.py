"""Портреты 128×128 ×1 в манере дизайнера (tools/art/hand/faces): объём тремя-четырьмя тонами, свет сверху слева,
контур — темнее своего же цвета, без чёрной обводки. Тот же словарь внешности, что у faces.py (look)."""
import zlib
from pix import Img, rgb

S = 128

# Рампы: светлый → тёмный. Цвета — из рисунков дизайнера (и пара своих там, где у него нет роли: фиолетовый).
SKIN = {
    '1': ('ffecdb', 'ffc6b5', 'f8a691', 'd78579', '94432e'),
    '2': ('ffc6b5', 'f8a691', 'd78579', 'bf694c', '80432e'),
    '3': ('cd8d59', 'ae6942', 'a26342', '80432e', '55160c'),
    '4': ('a26342', '94432e', '80432e', '6c2418', '2a191c'),
}
HAIR = {
    'black': ('415069', '2f2a36', '221a22', '161016'),
    'dark': ('80543f', '5a382c', '432820', '2a191c'),
    'brown': ('ae6942', '99543a', '80432e', '55160c'),
    'blond': ('fce497', 'debd52', 'cd8d59', 'ae6942'),
    'red': ('cb7053', 'b86640', '94432e', '6c2418'),
    'grey': ('eee2e6', 'd6c0c7', 'c0a6ae', '997d84'),
    'white': ('ffffff', 'eee2e6', 'd6c0c7', 'c0a6ae'),
}
CLOTH = {
    'night': ('6a4d58', '402b2f', '2d1b1e', '2a191c'), 'ink': ('6a4d58', '402b2f', '2d1b1e', '2a191c'),
    'slate1': ('6a4d58', '402b2f', '2d1b1e', '2a191c'), 'slate2': ('6a4d58', '402b2f', '2d1b1e', '2a191c'),
    'slate3': ('997d84', '6a4d58', '402b2f', '2a191c'), 'slate4': ('c0a6ae', '997d84', '6a4d58', '402b2f'),
    'mist': ('d6c0c7', 'c0a6ae', '997d84', '6a4d58'), 'fog': ('eee2e6', 'd6c0c7', 'c0a6ae', '997d84'),
    'white': ('ffffff', 'eee2e6', 'd6c0c7', 'c0a6ae'), 'paper': ('ffffff', 'ffe5ce', 'd6c0c7', 'c0a6ae'),
    'papers': ('ffe5ce', 'd6c0c7', 'c0a6ae', '997d84'),
    'blue': ('81b7e2', '456fa6', '263b84', '060546'), 'cyan': ('ffffff', '81b7e2', '456fa6', '263b84'),
    'uv': ('81b7e2', '456fa6', '263b84', '060546'), 'violet': ('b9a2ff', '9b7bff', '6a52c0', '263b84'),
    'green': ('919445', '5e6c37', '3c4a31', '2a191c'), 'greend': ('5e6c37', '3c4a31', '2d1b1e', '2a191c'),
    'red': ('c03a5b', '9e1e26', '820f0f', '5b1018'), 'redl': ('e3775c', 'c03a5b', '9e1e26', '820f0f'),
    'redd': ('c03a5b', '9e1e26', '820f0f', '5b1018'),
    'woodl': ('ae6942', '99543a', '80432e', '55160c'), 'wood': ('94432e', '80432e', '6c2418', '2a191c'),
    'woodd': ('80432e', '6c2418', '530d0d', '2a191c'),
    'brass': ('ffc086', 'cd8d59', 'ae6942', '80432e'), 'gold': ('fce497', 'debd52', 'cd8d59', 'ae6942'),
    'yellow': ('fce497', 'debd52', 'cd8d59', 'ae6942'), 'lamp': ('fff0d9', 'fce497', 'debd52', 'cd8d59'),
}
IRIS = {'blue': ('4f86c6', '263b84'), 'green': ('6f9a3e', '3c4a31'), 'brown': ('99543a', '55160c'),
        'grey': ('997d84', '6a4d58'), 'hazel': ('cd8d59', '80432e')}
# форма глаза: полуширина, полувысота, полуширина радужки, наклон (внешний угол: + вниз, - вверх)
EYE = {'big': (8.5, 5.5, 3, 0), 'small': (5, 2.6, 2, 0), 'narrow': (8, 2.2, 2, 0), 'round': (6, 5, 2.5, 0),
       'droopy': (7.5, 3.4, 2.5, 2.5), 'cat': (8, 3.4, 2.5, -3)}
LIP_W = {'narrow': 6, 'medium': 10, 'wide': 15, 'full': 10, 'thin': 11}
# голова: полуширина, полувысота, центр по y, показатель кривой сверху и снизу (меньше 2 — острый подбородок, больше — квадратный)
HEAD = {'oval': (29, 38, 50, 2, 2), 'round': (33, 36, 51, 2.1, 2.2), 'square': (31, 37, 50, 2.2, 3.4),
        'long': (26, 41, 51, 2.1, 2.4), 'heart': (31, 39, 50, 2.1, 1.55)}
SCLERA, PUPIL, SHINE = 'ffffff', '060546', 'ffffff'
LIPS = ('c03a5b', '9e1e26', '820f0f', '5b1018')
MOUTH_IN, TEETH, TONGUE = '5b1018', 'fff0d9', 'c03a5b'

DARKER = {}
for _r in list(SKIN.values()) + list(HAIR.values()) + list(CLOTH.values()) + [LIPS]:
    for _a, _b in zip(_r, _r[1:]):
        DARKER.setdefault(_a, _b)


def ramp(table, key, default):
    return table.get(key) or table[default]


def blob(im, cx, cy, rx, ry, r, mask=None):
    """Объём: основной тон, тень полумесяцем справа внизу, узкий блик по краю слева сверху. r — рампа светлый→тёмный."""
    k = max(2.0, min(rx, ry) * .2)
    inside = lambda x, y, dx=0, dy=0: ((x + .5 - cx - dx) / rx) ** 2 + ((y + .5 - cy - dy) / ry) ** 2 <= 1
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not inside(x, y) or (mask is not None and not mask(x, y)):
                continue
            if not inside(x, y, -k, -k * .8):
                c = r[2]
            elif not inside(x, y, k * .35, k * .35):
                c = r[0]
            else:
                c = r[1]
            im.set(x, y, c)


def ell(im, cx, cy, rx, ry, c, mask=None):
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and (mask is None or mask(x, y)):
                im.set(x, y, c)


def ring(im, cx, cy, rx, ry, t, c):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            o = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
            i = ((x + .5 - cx) / max(.1, rx - t)) ** 2 + ((y + .5 - cy) / max(.1, ry - t)) ** 2
            if o <= 1 < i:
                im.set(x, y, c)


def thick(im, pts, c, w=2):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            im.rect(int(x - w / 2 + .5), int(y - w / 2 + .5), w, w, c)


def seed_of(lk):
    return zlib.crc32(repr(sorted((k, str(v)) for k, v in lk.items() if k not in ('talk', 'blink'))).encode())


class Head:
    def __init__(self, shape, fat):
        self.rx, self.ry, self.cy, self.top, self.jaw = HEAD.get(shape, HEAD['oval'])
        self.cx = 64
        if fat:
            self.rx += 3
            self.jaw = max(self.jaw, 2.3)

    def inside(self, x, y, pad=0, dx=0, dy=0):
        u = abs(x + .5 - self.cx - dx) / (self.rx + pad)
        v = (y + .5 - self.cy - dy) / (self.ry + pad)
        n = self.jaw if v > 0 else self.top
        return u ** n + abs(v) ** n <= 1

    def paint(self, im, r):
        for y in range(S):
            for x in range(S):
                if self.inside(x, y):
                    im.set(x, y, r[2] if not self.inside(x, y, 0, -6, -5) else r[0] if not self.inside(x, y, 0, 2, 2) else r[1])


def braid(im, pts, r, hr, tie):
    """Коса: звенья внахлёст, у каждого — тень снизу; на конце резинка."""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        blob(im, x + (2 if i % 2 else -2), y, r, r * .8, hr)
        thick(im, [(x - r + 2, y + 1), (x, y + 4), (x + r - 2, y + 1)], hr[3], 1)
    x, y = pts[-1]
    im.rect(int(x - 4), int(y + 4), 9, 3, tie)


def draw_nose(im, kind, sk):
    """Возвращает низ носа."""
    if kind == 'small':
        thick(im, [(61, 63), (64, 64), (67, 63)], sk[3], 2); im.rect(62, 59, 3, 2, sk[0])
        return 65
    if kind == 'long':
        thick(im, [(68, 48), (69, 62), (71, 68), (66, 71)], sk[3], 2); im.rect(59, 69, 4, 2, sk[3])
        im.rect(62, 52, 3, 14, sk[0])
        return 71
    if kind == 'wide':
        ell(im, 64, 63, 11, 5, sk[2]); ell(im, 63, 61, 6, 5, sk[1]); im.rect(60, 58, 4, 3, sk[0])
        im.rect(57, 65, 5, 2, sk[4]); im.rect(67, 65, 5, 2, sk[4])
        thick(im, [(53, 62), (54, 66)], sk[3], 2); thick(im, [(75, 62), (74, 66)], sk[3], 2)
        return 67
    if kind == 'hook':
        thick(im, [(67, 47), (72, 54), (71, 62), (67, 69), (62, 68)], sk[3], 2); im.rect(64, 50, 3, 7, sk[0]); im.rect(62, 60, 3, 5, sk[0])
        im.rect(58, 65, 3, 2, sk[3])
        return 70
    if kind == 'snub':
        ell(im, 64, 61, 6, 5, sk[2]); ell(im, 63, 60, 5, 4, sk[1]); im.rect(61, 57, 3, 2, sk[0])
        im.rect(60, 63, 3, 2, sk[4]); im.rect(66, 63, 3, 2, sk[4])
        return 65
    thick(im, [(67, 52), (69, 62), (66, 65)], sk[3], 2)
    im.rect(58, 65, 4, 2, sk[3]); im.rect(67, 65, 4, 2, sk[3]); im.rect(61, 56, 3, 6, sk[0])
    return 67


def draw_facial(im, hd, kind, hr, sk, my, hw):
    """Щетина, усы, борода. Рот рисуется после."""
    if kind == 'stubble':
        for y in range(58, 96):
            for x in range(26, 102):
                if hd.inside(x, y, -1) and y > 62 + (30 - abs(x - 64)) * .28 and (x + y) % 2 == 0:
                    im.set(x, y, sk[3] if (x // 2 + y) % 3 else hr[2])
        return
    if kind in ('beard', 'fullbeard'):
        low = 112 if kind == 'fullbeard' else 100
        for y in range(54, low):
            for x in range(24, 104):
                a = abs(x + .5 - 64)
                body = hd.inside(x, y, 2) or (kind == 'fullbeard' and y > 74 and a < 25 * (1 - ((y - 74) / 38) ** 2) ** .5)
                if body and y > 57 + max(0, 24 - a) * .55:
                    im.set(x, y, hr[2] if x > 80 or y > low - 8 else hr[1])
        for i in range(9):
            x = 42 + i * 5.5
            thick(im, [(x, 80 + i % 3 * 2), (64 + (x - 64) * .8, 90 + i % 2 * 3)], hr[0 if i % 3 == 0 else 3], 1)
    if kind == 'goatee':
        ell(im, 64, my + 11, 10, 9, hr[1]); ell(im, 67, my + 13, 7, 7, hr[2]); thick(im, [(60, my + 7), (61, my + 15)], hr[0], 1)
        for s in (-1, 1):
            thick(im, [(64 + s * (hw + 2), my - 3), (64 + s * (hw + 2), my + 5), (64 + s * 8, my + 9)], hr[1], 3)
    if kind != 'none':
        w = max(12, hw + 2)
        im.poly([(64 - w, my - 2), (58, my - 7), (64, my - 6), (70, my - 7), (64 + w, my - 2), (64 + w - 3, my - 1), (64, my - 3), (64 - w + 3, my - 1)], hr[1])
        thick(im, [(64 - w + 1, my - 2), (64, my - 4), (64 + w - 1, my - 2)], hr[2], 1)
    if kind == 'handlebar':
        for s in (-1, 1):
            thick(im, [(64 + s * 5, my - 5), (64 + s * 13, my - 2), (64 + s * 20, my - 4), (64 + s * 22, my - 9)], hr[1], 3)
            thick(im, [(64 + s * 6, my - 3), (64 + s * 13, my), (64 + s * 20, my - 2)], hr[2], 1)


def portrait(lk, silhouette=False):
    g = lk.get('g', 'm')
    sk = SKIN.get(str(lk.get('skin', '1')), SKIN['1'])
    hr = ramp(HAIR, lk.get('hair'), 'brown')
    cl = ramp(CLOTH, lk.get('cloth'), 'slate3')
    fat, age = lk.get('fat', False), lk.get('age', 0) or 0
    st = lk.get('style', 'short')
    seed = seed_of(lk)
    hd = Head(lk.get('head', 'oval'), fat)
    im = Img(S, S)

    # ---------- волосы сзади (длинные, каре, кудри, хвост) ----------
    if st in ('long', 'part'):
        blob(im, 64, 64, 42, 50, hr)
        im.rect(24, 64, 80, 40, hr[2])
    elif st == 'wavy':
        blob(im, 64, 56, 40, 46, hr)
        for i in range(5):
            blob(im, 28 - i % 2 * 4, 44 + i * 13, 11, 10, hr); blob(im, 100 + i % 2 * 4, 44 + i * 13, 11, 10, hr)
    elif st == 'medium':
        blob(im, 64, 50, hd.rx + 9, 38, hr)
        im.rect(64 - hd.rx - 8, 52, (hd.rx + 8) * 2, 28, hr[2])
    elif st == 'bob':
        blob(im, 64, 50, 40, 38, hr)
        im.rect(25, 54, 78, 26, hr[2])
    elif st == 'curly' and g == 'f':
        for (cx, cy, r) in [(30, 40, 16), (98, 40, 16), (34, 66, 15), (94, 66, 15), (40, 84, 12), (88, 84, 12)]:
            blob(im, cx, cy, r, r, hr)
    elif st == 'pony':
        blob(im, 64, 46, 37, 36, hr)
        blob(im, 104, 66, 10, 24, hr); thick(im, [(103, 50), (106, 82)], hr[3], 1)

    # ---------- плечи и одежда ----------
    sw = 66 if fat else 60
    blob(im, 64, 136, sw, 42, cl)
    thick(im, [(40, 112), (46, 128)], cl[2], 1); thick(im, [(88, 112), (82, 128)], cl[2], 1)  # складки
    col = lk.get('collar', 'shirt')
    # шея
    nk = 15 if fat else 12
    im.rect(64 - nk, 78, nk * 2, 20, sk[2])
    im.rect(64 - nk, 78, 5, 20, sk[1])
    ell(im, 64, 97, nk + 1, 5, sk[3])
    if col in ('shirt', 'tie'):
        sh = CLOTH['white']
        im.poly([(46, 92), (64, 112), (82, 92), (84, 102), (64, 124), (44, 102)], sh[1])
        im.poly([(64, 112), (82, 92), (84, 102), (64, 124)], sh[2])
        thick(im, [(46, 92), (64, 112), (82, 92)], sh[3], 1)
        im.poly([(56, 104), (64, 112), (72, 104), (72, 128), (56, 128)], sh[1])
        if col == 'tie':
            tr = ramp(CLOTH, lk.get('tie'), 'red')
            im.poly([(59, 104), (69, 104), (66, 112), (62, 112)], tr[1])
            im.poly([(62, 112), (66, 112), (71, 128), (57, 128)], tr[1])
            im.poly([(64, 112), (66, 112), (71, 128), (64, 128)], tr[2])
            thick(im, [(61, 114), (59, 126)], tr[0], 1)
    elif col == 'scarf':
        scr = ramp(CLOTH, lk.get('hatc'), 'red')
        blob(im, 64, 98, 34, 11, scr)
        blob(im, 78, 114, 9, 16, scr)
        for x in range(40, 90, 8):
            thick(im, [(x, 92), (x + 4, 104)], scr[3], 1)
    elif col == 'hoodie':
        blob(im, 64, 98, 40, 12, cl)
        ell(im, 64, 96, 24, 6, cl[3])
        for x in (54, 74):
            thick(im, [(x, 100), (x + (1 if x > 64 else -1), 124)], CLOTH['fog'][1], 2)
    else:  # футболка
        ell(im, 64, 95, 17, 7, sk[2])
        ring(im, 64, 95, 18, 8, 2, cl[2])
    if lk.get('badge'):
        bd = CLOTH['gold']
        im.rect(92, 110, 9, 11, bd[1]); im.rect(92, 110, 9, 2, bd[0]); im.rect(99, 110, 2, 11, bd[2])
    if lk.get('apron'):
        ap = CLOTH['white']
        im.rect(42, 106, 44, 22, ap[1]); im.rect(42, 106, 44, 2, ap[0]); im.rect(80, 106, 6, 22, ap[2])
    if lk.get('medals'):
        for i in range(3):
            m = CLOTH['gold'] if i != 1 else CLOTH['red']
            im.rect(32 + i * 9, 106, 4, 5, CLOTH['red'][1]); ell(im, 34 + i * 9, 116, 4, 4, m[1]); im.set(33 + i * 9, 114, m[0])
    if lk.get('chain'):
        gd = CLOTH['gold']
        for x in range(46, 83):
            y = 100 + int(((x - 64) / 18) ** 2 * -6 + 8)
            im.set(x, y, gd[1] if x % 3 else gd[0]); im.set(x, y + 1, gd[2])
    if lk.get('pearls'):
        for x in range(46, 84, 4):
            y = 98 + int(8 - ((x - 64) / 18) ** 2 * 6)
            ell(im, x, y, 2, 2, 'ffffff'); im.set(x + 1, y + 1, 'd6c0c7')

    # ---------- голова (отдельный слой: пригодится, чтобы вырезать линию волос) ----------
    head = Img(S, S)
    hd.paint(head, sk)
    if fat:
        ell(head, 64, 80, 22, 9, sk[2]); ell(head, 62, 79, 20, 7, sk[1])
    # уши
    for ex, side in ((hd.cx - hd.rx, -1), (hd.cx + hd.rx, 1)):
        ell(head, ex + side * 1, 54, 6, 9, sk[2] if side > 0 else sk[1])
        ell(head, ex + side * 2, 55, 3, 5, sk[3])
    # подбородок и скулы — мягкая тень справа внизу
    for (cx, cy) in ((46, 60), (82, 60)):  # скулы — мягкий полутон, как у дизайнера
        for y in range(cy - 5, cy + 6):
            for x in range(cx - 7, cx + 8):
                if (x + y) % 2 == 0 and ((x - cx) / 7) ** 2 + ((y - cy) / 5) ** 2 <= 1:
                    head.set(x, y, sk[2])
    for y in range(30, 46):
        for x in range(46, 60):
            if (x * 3 + y) % 7 == 0:
                head.set(x, y, sk[0])
    im.blit(head, 0, 0)

    # ---------- волосы сверху ----------
    def carve(cx, cy, rx, ry):
        """Лоб: вернуть пиксели головы внутри овала (линия волос)."""
        for y in range(S):
            for x in range(S):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and head.get(x, y) is not None:
                    im.set(x, y, head.get(x, y))

    rng = seed
    if st == 'bald':
        ell(im, 64 - hd.rx + 4, 50, 6, 14, hr[1]); ell(im, 64 + hd.rx - 4, 50, 6, 14, hr[2])
        for i in range(6):
            thick(im, [(36 + i % 2 * 2, 40 + i * 3), (40, 44 + i * 3)], hr[3], 1)
        if lk.get('combover'):
            for i in range(5):
                thick(im, [(42, 26 + i * 2), (60, 20 + i * 2), (84, 22 + i * 2)], hr[i % 2], 1)
    elif st == 'buzz':
        blob(im, 64, 30, hd.rx + 2, 22, (hr[2], hr[2], hr[3]))
        for i in range(40):
            rng = (rng * 1103515245 + 12345) & 0x7fffffff
            x, y = 38 + rng % 52, 14 + (rng >> 8) % 18
            im.set(x, y, hr[1])
        carve(64, 54, hd.rx - 3, 24)
    elif st == 'curly':
        for (cx, cy, r) in [(38, 30, 13), (52, 20, 14), (68, 17, 14), (84, 22, 13), (94, 36, 11), (32, 44, 10), (96, 50, 9), (64, 26, 12)]:
            blob(im, cx, cy, r, r, hr)
        carve(64, 58, hd.rx - 4, 24)
    elif st == 'mohawk':
        blob(im, 64, 16, 8, 20, hr)
        im.rect(58, 24, 12, 12, hr[2])
    elif st == 'bun':
        blob(im, 64, 30, hd.rx + 4, 24, hr)
        blob(im, 64, 8, 15, 10, hr)
        carve(64, 56, hd.rx - 4, 26)
    elif st == 'side':
        blob(im, 64, 30, hd.rx + 4, 23, hr)
        im.rect(64 - hd.rx - 3, 30, 7, 26, hr[1]); im.rect(64 + hd.rx - 4, 30, 7, 20, hr[2])
        carve(70, 56, hd.rx - 2, 25)
        for i in range(6):
            thick(im, [(40 + i * 7, 22 + i), (58 + i * 7, 30)], hr[3 if i % 2 else 0], 1)
    elif st == 'quiff':
        blob(im, 64, 30, hd.rx + 3, 20, hr)
        im.rect(64 - hd.rx - 2, 30, 5, 20, hr[2]); im.rect(64 + hd.rx - 3, 30, 5, 20, hr[2])
        carve(64, 57, hd.rx - 2, 27)
        blob(im, 56, 17, 24, 13, hr); blob(im, 78, 19, 18, 10, hr)
        for i in range(5):
            thick(im, [(40 + i * 9, 26), (46 + i * 9, 14), (58 + i * 8, 9 + i)], hr[3 if i % 2 else 0], 1)
    elif st == 'spiky':
        blob(im, 64, 30, hd.rx + 3, 20, hr)
        for i in range(7):
            x = 64 - hd.rx + i * hd.rx / 3
            im.poly([(int(x - 8), 26), (int(x + 8), 26), (int(x + (i - 3) * 2), 3 + abs(i - 3) * 4)], hr[1 if i < 5 else 2])
            thick(im, [(x + 2, 24), (x + (i - 3) * 2, 8 + abs(i - 3) * 4)], hr[3 if i % 2 else 0], 1)
        im.rect(64 - hd.rx - 2, 30, 5, 18, hr[1]); im.rect(64 + hd.rx - 3, 30, 5, 18, hr[2])
        carve(64, 58, hd.rx - 2, 27)
    elif st in ('part', 'wavy', 'medium'):  # прямой пробор, лоб открыт
        blob(im, 64, 31, hd.rx + 5, 25, hr)
        for y in range(28, 72):
            w = 11 if y < 60 else 9
            im.rect(64 - hd.rx - 9, y, w + 4, 1, hr[1]); im.rect(64 + hd.rx + 5 - w, y, w + 4, 1, hr[2])
        carve(64, 60, hd.rx - 6, 32)
        for s in (-1, 1):
            thick(im, [(64, 9), (64 + s * 16, 20), (64 + s * (hd.rx - 2), 42)], hr[0 if s < 0 else 3], 1)
        thick(im, [(64, 7), (64, 26)], hr[3], 1)
    elif st in ('braid', 'twin'):
        blob(im, 64, 30, hd.rx + 4, 24, hr)
        im.rect(64 - hd.rx - 3, 30, 6, 24, hr[1]); im.rect(64 + hd.rx - 3, 30, 6, 24, hr[2])
        carve(64, 57, hd.rx - 4, 28)
        for i in range(-2, 3):
            thick(im, [(64 + i * 4, 8 + abs(i)), (64 + i * 13, 26 + abs(i) * 3)], hr[0 if i % 2 else 3], 1)
        tie = CLOTH['red' if lk.get('cloth') not in ('red', 'redd', 'redl') else 'cyan'][1]
        right = [(100 - i * .8, 66 + i * 8) for i in range(7)]
        braid(im, right, 9, hr, tie)
        if st == 'twin':
            braid(im, [(128 - x, y) for x, y in right], 9, hr, tie)
    elif st == 'pixie':
        blob(im, 64, 30, hd.rx + 5, 24, hr)
        im.rect(64 - hd.rx - 4, 30, 8, 28, hr[1]); im.rect(64 + hd.rx - 4, 30, 8, 24, hr[2])
        carve(70, 58, hd.rx - 4, 24)
        im.poly([(38, 24), (86, 22), (62, 38), (36, 46)], hr[1])
        for i in range(4):
            thick(im, [(80 - i * 6, 20 + i), (54 - i * 4, 34 + i * 2)], hr[0 if i % 2 else 3], 1)
    else:  # short, long, bob, pony
        blob(im, 64, 30, hd.rx + 4, 23, hr)
        side = 22 if st == 'short' else 44
        im.rect(64 - hd.rx - 3, 30, 7, side, hr[1]); im.rect(64 + hd.rx - 4, 30, 7, side, hr[2])
        if st == 'long':  # чёлка набок
            carve(66, 60, hd.rx - 5, 26)
            im.poly([(36, 28), (66, 26), (52, 40), (36, 48)], hr[1])
        elif st == 'bob':  # густая прямая чёлка
            carve(64, 64, hd.rx - 5, 26)
            im.rect(64 - hd.rx + 2, 28, hd.rx * 2 - 4, 10, hr[1])
            for i in range(7):
                thick(im, [(42 + i * 7, 22), (42 + i * 7, 37)], hr[3 if i % 2 else 0], 1)
        elif st == 'pony':  # гладко назад
            carve(64, 58, hd.rx - 4, 30)
        else:
            carve(64, 57, hd.rx - 3, 25)
        for i in range(5):
            thick(im, [(42 + i * 9, 14 + (i % 2) * 2), (46 + i * 9, 24 if st == 'pony' else 29)], hr[0 if i % 2 else 3], 1)

    hat, hc = lk.get('hat'), ramp(CLOTH, lk.get('hatc'), 'red')
    if hat == 'scarf':  # платок закрывает волосы — рисуется до лица
        blob(im, 64, 40, hd.rx + 11, 34, hc)
        im.rect(64 - hd.rx - 10, 44, 14, 52, hc[1]); im.rect(64 + hd.rx - 3, 44, 14, 52, hc[2])
        carve(64, 58, hd.rx - 6, 30)
        for i in range(3):
            ell(im, 44 + i * 20, 22 + (i % 2) * 6, 3, 3, hc[0])

    # ---------- лицо ----------
    ey = 50
    gap = 13 + seed % 3
    ex = (64 - gap, 64 + gap)
    brow = hr[3] if lk.get('hair') != 'blond' else hr[2]
    iris = IRIS[lk.get('iris', 'brown')]
    erx, ery, irx, tilt = EYE[lk.get('eyeshape', 'droopy')]
    bk = lk.get('brow', 'flat')
    bw = {'thin': 1, 'thick': 4, 'arched': 2, 'flat': 3, 'short': 3}[bk] + (1 if g == 'm' and bk in ('thin', 'arched') else 0)
    by = ey - max(8, int(ery + 5))
    for i, x in enumerate(ex):
        s = -1 if i == 0 else 1  # s — наружу
        lid = lambda t, up: ey + tilt * t / 2 + up * ery * max(0, 1 - t * t) ** .5  # t: -1 внутренний угол, 1 внешний
        inn, out, mid = {'thin': (0, 1, -2), 'thick': (0, 0, -1), 'arched': (0, 1, -3), 'flat': (0, 0, 0), 'short': (1, -1, 0)}[bk]
        bl = 6 if bk == 'short' else 9
        thick(im, [(x - s * bl, by + inn), (x + s * 2, by + mid), (x + s * bl, by + out)], brow, bw)
        if lk.get('blink'):
            thick(im, [(x - s * erx, ey - tilt / 2), (x, ey + 2), (x + s * erx, ey + tilt / 2)], sk[4], 2)
            continue
        for px in range(int(x - erx - 1), int(x + erx + 2)):
            t = (px + .5 - x) * s / erx
            if abs(t) > 1:
                continue
            for py in range(int(ey - ery - 4), int(ey + ery + 5)):
                if lid(t, -1) <= py + .5 <= lid(t, 1):
                    q = ((px + .5 - x) / irx) ** 2 + ((py + .5 - ey) / max(irx, 2.5)) ** 2
                    im.set(px, py, PUPIL if q < .2 else iris[1] if q <= 1 and py < ey - 1 else iris[0] if q <= 1 else SCLERA)
        im.set(int(x - 2), int(ey - min(2, ery - 1)), SHINE)
        thick(im, [(x + s * t * erx, lid(t, -1) - 1) for t in (-1.05, -.6, 0, .6, 1.1)], sk[4], 2)
        if g == 'f':
            thick(im, [(x + s * erx, lid(1, -1) - 1), (x + s * (erx + 3), lid(1, -1) - 4)], sk[4], 1)
        if lk.get('eyes') == 'tired' or age >= 2 or lk.get('eyeshape') == 'droopy':
            thick(im, [(x - 5, ey + ery + 3), (x + 5, ey + ery + 3 + tilt * s / 3)], sk[3], 1)
    # нос
    nose_y = draw_nose(im, lk.get('nose', 'medium'), sk)
    # румянец
    if g == 'f' or lk.get('blush'):
        ell(im, 44, 64, 6, 3, sk[2]); ell(im, 84, 64, 6, 3, sk[2])
    # морщины
    if age >= 1:
        thick(im, [(55, 64), (52, 74)], sk[3], 1); thick(im, [(74, 64), (77, 74)], sk[3], 1)
    if age >= 2:
        for y in (30, 34):
            if im.get(64, y) is not None and head.get(64, y) == im.get(64, y):
                thick(im, [(52, y + 1), (64, y), (76, y + 1)], sk[3], 1)
        thick(im, [(38, 50), (40, 54)], sk[3], 1); thick(im, [(90, 50), (88, 54)], sk[3], 1)
    # рот
    my = max(74, nose_y + 6)
    lw = lk.get('lips', 'medium')
    hw = LIP_W[lw]
    red = g == 'f' and lk.get('lipstick')
    lips = LIPS if red else (sk[2], sk[3], sk[3], sk[4])
    fc = lk.get('facial', 'none')
    draw_facial(im, hd, fc, hr, sk, my, hw)
    m = lk.get('mouth', 'flat')
    if lk.get('talk'):
        tw = max(6, hw - 2)
        ell(im, 64, my + 1, tw, 5, MOUTH_IN)
        im.rect(64 - tw + 3, my - 3, tw * 2 - 6, 2, TEETH)
        ell(im, 65, my + 4, tw // 2, 2, TONGUE)
        ring(im, 64, my + 1, tw + 1, 6, 2 if lw == 'full' or red else 1, lips[1])
    elif m == 'grin':
        im.poly([(64 - hw, my - 3), (64 + hw, my - 3), (64 + hw - 4, my + 3), (64 - hw + 4, my + 3)], TEETH)
        thick(im, [(64 - hw - 1, my - 4), (64, my - 2), (64 + hw + 1, my - 4)], lips[3], 1)
        thick(im, [(64 - hw, my - 2), (64 - hw + 4, my + 3), (64, my + 5), (64 + hw - 4, my + 3), (64 + hw, my - 2)], lips[2], 2)
    else:
        u = max(2, hw // 4)
        l, r, c = {'smile': (-u, -u, 1), 'frown': (u, u, -1), 'smirk': (1, -u - 1, 0)}.get(m, (0, 0, 0))
        if red or lw == 'full':
            h = 4 if lw == 'full' else 2 if lw == 'thin' else 3
            ell(im, 64, my + 2 + c, hw - 1, h, lips[1]); ell(im, 60, my - 1 + c, hw * .6, h - 1, lips[2]); ell(im, 68, my - 1 + c, hw * .6, h - 1, lips[2])
            im.rect(60, my + 3 + c, 5, 1, lips[0])
        elif lw != 'thin' and fc not in ('beard', 'fullbeard', 'goatee'):
            thick(im, [(64 - hw // 2, my + 5 + c), (64 + hw // 2, my + 5 + c)], sk[2], 2)  # тень под губой
        line = lips[3] if fc in ('none', 'stubble', 'mustache', 'handlebar') or red else sk[2]
        thick(im, [(64 - hw, my + l), (64 - hw // 2, my + c), (64 + hw // 2, my + c), (64 + hw, my + r)], line, 1 if lw == 'thin' else 2)
    # очки
    gl = lk.get('glasses')
    if gl:
        gc = ramp(CLOTH, lk.get('glassc'), 'night')
        for x in ex:
            if gl == 'round':
                ring(im, x, ey, 11, 10, 2, gc[2])
            else:
                im.frame(x - 12, ey - 8, 24, 16, gc[2]); im.frame(x - 11, ey - 7, 22, 14, gc[1])
            thick(im, [(x - 7, ey - 5), (x - 4, ey - 7)], '81b7e2', 1)
        thick(im, [(ex[0] + 11, ey - 2), (ex[1] - 11, ey - 2)], gc[2], 2)
    if lk.get('sunglasses'):
        for x in ex:
            im.rect(x - 12, ey - 7, 24, 14, '2a191c'); im.rect(x - 10, ey - 5, 6, 2, '6a4d58')
        im.rect(ex[0] + 12, ey - 4, ex[1] - ex[0] - 24, 2, '2a191c')

    # ---------- головной убор ----------
    if hat == 'beanie':
        blob(im, 64, 26, hd.rx + 7, 22, hc)
        im.rect(64 - hd.rx - 6, 28, (hd.rx + 6) * 2, 11, hc[2]); im.rect(64 - hd.rx - 6, 28, (hd.rx + 6) * 2, 2, hc[1])
        blob(im, 64, 4, 7, 5, CLOTH['white'])
    elif hat == 'cap':
        blob(im, 64, 26, hd.rx + 4, 18, hc)
        im.rect(64 - hd.rx - 3, 28, (hd.rx + 3) * 2, 7, hc[2])
        im.poly([(60, 30), (108, 30), (104, 38), (60, 36)], hc[1]); im.hline(60, 104, 37, hc[3])
    elif hat == 'sunhat':  # широкополая соломенная с красной лентой
        blob(im, 64, 18, 30, 17, hc)
        im.rect(35, 21, 58, 6, '9e1e26'); im.rect(35, 21, 58, 1, 'c03a5b')
        ell(im, 64, 32, 56, 6, hc[2]); ell(im, 64, 30, 55, 4, hc[1]); im.rect(36, 27, 56, 1, hc[3])
    elif hat == 'balaclava':  # вязаная маска: прорези для глаз и рта
        K = ('415069', '222838', '161a26', '2a191c')
        eyes = [(x, y, im.get(x, y)) for y in range(ey - 8, ey + 8) for x in range(ex[0] - 13, ex[1] + 14) if ((x - 64) / (gap + 13.5)) ** 2 + ((y - ey) / 8.0) ** 2 <= 1]
        mouth = [(x, y, im.get(x, y)) for y in range(my - 6, my + 9) for x in range(64 - hw - 4, 64 + hw + 5) if ((x - 64) / (hw + 3.5)) ** 2 + ((y - my - 1) / 6.5) ** 2 <= 1]
        blob(im, 64, 50, hd.rx + 9, 47, (K[1], K[1], K[2], K[3]))
        im.poly([(64 - hd.rx + 2, 80), (64 + hd.rx - 2, 80), (64 + hd.rx + 4, 106), (64 - hd.rx - 4, 106)], K[1])
        for i in range(-4, 5):  # вязка
            thick(im, [(64 + i * 8, 8 + abs(i) * 3), (64 + i * 9, 34)], K[2], 1); thick(im, [(64 + i * 8, 84), (64 + i * 9, 104)], K[2], 1)
        im.rect(64 - hd.rx - 3, 98, (hd.rx + 3) * 2, 3, K[2])
        for hole in (eyes, mouth):
            pts = {(x, y) for x, y, _ in hole}
            for x, y, p in hole:
                im.set(x, y, p if all((x + dx, y + dy) in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) else K[3])
    elif hat == 'wizard':
        im.poly([(28, 34), (100, 34), (72, -4)], hc[1]); im.poly([(72, -4), (100, 34), (80, 34)], hc[2])
        im.rect(18, 30, 92, 7, hc[2]); ell(im, 68, 14, 3, 3, 'fce497')
    elif hat == 'fedora':
        im.rect(14, 28, 100, 6, hc[2]); im.rect(14, 28, 100, 2, hc[1])
        blob(im, 64, 20, 30, 13, hc); im.rect(34, 22, 60, 5, hc[3])
    elif hat == 'officer':
        im.rect(24, 16, 80, 16, hc[1]); im.rect(24, 16, 80, 3, hc[0])
        im.rect(20, 30, 88, 6, '2a191c'); blob(im, 64, 22, 6, 5, CLOTH['gold'])
    elif hat == 'chef':
        im.rect(36, 12, 56, 22, 'ffffff'); im.rect(80, 12, 12, 22, 'eee2e6')
        blob(im, 64, 10, 32, 12, CLOTH['white'])
    if lk.get('shadow'):
        for y in range(10, 90):
            for x in range(20, 110):
                if im.get(x, y) is not None and (x + y) % 2 == 0:
                    im.set(x, y, '2a191c')
    acc = lk.get('acc')
    if acc == 'owl':
        blob(im, 104, 112, 12, 15, CLOTH['woodl']); im.rect(98, 106, 4, 4, 'fce497'); im.rect(108, 106, 4, 4, 'fce497')
        im.set(99, 107, '2a191c'); im.set(109, 107, '2a191c'); im.poly([(103, 112), (107, 112), (105, 116)], 'debd52')
    elif acc == 'pistol':  # ствол смотрит на игрока, рука в перчатке
        import hands
        glove = ('5b6d89', '415069', '2f3749', '222838', '2a191c')
        hands.grip(im, 98, 108, glove, ('2f3749', '222838', '161a26', '2a191c'), (128, 150), k=.9, cuff='ink', wide=False)
        im.rect(82, 84, 20, 24, '2a191c'); im.rect(84, 86, 16, 20, '415069'); im.rect(84, 86, 16, 3, '8797b0'); im.rect(97, 89, 3, 17, '2f3749')
        ell(im, 92, 96, 6, 6, '2a191c'); ring(im, 92, 96, 6, 6, 1, 'b9c4d4'); im.rect(90, 81, 4, 4, '2a191c')
    elif acc == 'phone':
        im.rect(96, 102, 13, 22, '2a191c'); im.rect(98, 104, 9, 15, '81b7e2'); im.rect(98, 104, 9, 3, 'ffffff')
    elif acc == 'cat':
        blob(im, 102, 116, 16, 12, CLOTH['brass'])
        im.poly([(90, 108), (94, 98), (98, 108)], 'cd8d59'); im.poly([(106, 108), (110, 98), (114, 108)], 'cd8d59')
        im.set(97, 112, '2a191c'); im.set(107, 112, '2a191c')

    # ---------- контур: крайний пиксель — темнее своего цвета ----------
    edge = []
    for y in range(S):
        for x in range(S):
            p = im.px[y * S + x]
            if p is None:
                continue
            if any(im.get(x + dx, y + dy) is None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) and 0 < x < S - 1 and 0 < y < S - 1:
                edge.append((x, y, p))
    for x, y, p in edge:
        h = '%02x%02x%02x' % p[:3]
        im.set(x, y, DARKER.get(h, '2a191c'))
    if silhouette:
        night = rgb('night')
        im.px = [night if p is not None else None for p in im.px]
    return im
