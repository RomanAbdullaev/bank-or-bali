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
    'black': ('6a4d58', '402b2f', '2d1b1e', '2a191c'),
    'dark': ('6a4d58', '402b2f', '2d1b1e', '2a191c'),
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
IRIS = [('456fa6', '263b84'), ('5e6c37', '3c4a31'), ('99543a', '55160c'), ('997d84', '6a4d58'), ('81b7e2', '456fa6')]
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
    def __init__(self, fat):
        self.cx, self.cy = 64, 50
        self.rx, self.ry = (33, 38) if fat else (29, 38)

    def inside(self, x, y, pad=0):
        return ((x + .5 - self.cx) / (self.rx + pad)) ** 2 + ((y + .5 - self.cy) / (self.ry + pad)) ** 2 <= 1


def portrait(lk, silhouette=False):
    g = lk.get('g', 'm')
    sk = SKIN.get(str(lk.get('skin', '1')), SKIN['1'])
    hr = ramp(HAIR, lk.get('hair'), 'brown')
    cl = ramp(CLOTH, lk.get('cloth'), 'slate3')
    fat, age = lk.get('fat', False), lk.get('age', 0) or 0
    st = lk.get('style', 'short')
    seed = seed_of(lk)
    hd = Head(fat)
    im = Img(S, S)

    # ---------- волосы сзади (длинные, каре, кудри, хвост) ----------
    if st in ('long', 'bob', 'curly', 'pony') and (g == 'f' or st == 'long'):
        if st == 'long':
            blob(im, 64, 64, 42, 50, hr)
            im.rect(24, 64, 80, 40, hr[2])
        elif st == 'bob':
            blob(im, 64, 50, 40, 38, hr)
        elif st == 'curly':
            for (cx, cy, r) in [(30, 40, 16), (98, 40, 16), (34, 66, 15), (94, 66, 15), (40, 84, 12), (88, 84, 12)]:
                blob(im, cx, cy, r, r, hr)
        else:
            blob(im, 64, 46, 37, 36, hr)
            blob(im, 104, 66, 10, 22, hr)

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
    blob(head, hd.cx, hd.cy, hd.rx, hd.ry, sk)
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
    else:  # short, long, bob, pony
        blob(im, 64, 30, hd.rx + 4, 23, hr)
        side = 26 if st == 'short' else 44
        im.rect(64 - hd.rx - 3, 30, 7, side, hr[1]); im.rect(64 + hd.rx - 4, 30, 7, side, hr[2])
        if st in ('long', 'bob', 'pony'):
            carve(66, 60, hd.rx - 5, 24)
            im.poly([(36, 30), (62, 30), (54, 44), (38, 46)], hr[1])
        else:
            carve(64, 57, hd.rx - 3, 25)
        for i in range(5):
            thick(im, [(42 + i * 9, 16 + (i % 2) * 2), (46 + i * 9, 30)], hr[0 if i % 2 else 3], 1)

    hat, hc = lk.get('hat'), ramp(CLOTH, lk.get('hatc'), 'red')
    if hat == 'scarf':  # платок закрывает волосы — рисуется до лица
        blob(im, 64, 40, hd.rx + 11, 34, hc)
        im.rect(64 - hd.rx - 10, 44, 14, 52, hc[1]); im.rect(64 + hd.rx - 3, 44, 14, 52, hc[2])
        carve(64, 58, hd.rx - 6, 30)
        for i in range(3):
            ell(im, 44 + i * 20, 22 + (i % 2) * 6, 3, 3, hc[0])

    # ---------- лицо ----------
    ey = 50
    ex = (50, 78)
    brow = hr[3] if lk.get('hair') not in ('grey', 'white') else hr[3]
    iris = IRIS[seed % len(IRIS)]
    for i, x in enumerate(ex):
        s = -1 if i == 0 else 1
        # брови
        thick(im, [(x - 9, ey - 9 + (1 if s < 0 else 2)), (x, ey - 11), (x + 9, ey - 9 + (2 if s < 0 else 1))], brow, 3 if age >= 2 or g == 'm' else 2)
        if lk.get('blink'):
            thick(im, [(x - 7, ey), (x, ey + 2), (x + 7, ey)], sk[4], 2)
            if g == 'f':
                im.set(x + s * 8, ey - 1, sk[4])
            continue
        r = 4 if lk.get('eyes') == 'wide' else 3
        ell(im, x, ey, 7, r, SCLERA)
        im.rect(x - 2, ey - r + 1, 4, r * 2 - 1, iris[0]); im.rect(x - 2, ey - r + 1, 4, 2, iris[1])
        im.rect(x - 1, ey - 1, 2, 2, PUPIL); im.set(x - 2, ey - r + 1, SHINE)
        thick(im, [(x - 8, ey - r + 1), (x, ey - r - 1), (x + 8, ey - r + 1)], sk[4], 2)  # веко
        if g == 'f':
            im.set(x + s * 9, ey - r, sk[4]); im.set(x + s * 10, ey - r - 1, sk[4])
        if lk.get('eyes') == 'tired' or age >= 2:
            thick(im, [(x - 6, ey + r + 2), (x + 6, ey + r + 2)], sk[3], 1)
    # нос
    thick(im, [(67, 52), (69, 62), (66, 65)], sk[3], 2)
    im.rect(58, 65, 4, 2, sk[3]); im.rect(67, 65, 4, 2, sk[3])
    im.rect(61, 56, 3, 6, sk[0])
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
    my = 74
    lips = LIPS if g == 'f' and (seed >> 4) % 2 else (sk[3], sk[3], sk[4], sk[4])
    m = lk.get('mouth', 'flat')
    if lk.get('talk'):
        ell(im, 64, my, 8, 5, MOUTH_IN)
        im.rect(58, my - 4, 12, 2, TEETH)
        ell(im, 65, my + 3, 4, 2, TONGUE)
        ring(im, 64, my, 9, 6, 1, lips[1])
    elif m == 'grin':
        im.rect(54, my - 3, 20, 6, TEETH)
        im.hline(54, 73, my, 'eee2e6')
        thick(im, [(52, my - 4), (64, my - 3), (76, my - 4)], lips[2], 1)
        thick(im, [(53, my + 3), (64, my + 5), (75, my + 3)], lips[2], 1)
    else:
        c = {'smile': [(53, my - 3), (58, my), (64, my + 1), (70, my), (75, my - 3)],
             'frown': [(53, my + 2), (58, my - 1), (64, my - 1), (70, my - 1), (75, my + 2)]}.get(m, [(54, my), (64, my), (74, my)])
        if lips is LIPS:
            ell(im, 64, my + 2, 8, 3, lips[1]); ell(im, 64, my - 1, 8, 2, lips[2])
        thick(im, c, lips[2] if lips is not LIPS else lips[3], 2)
    # борода и усы
    if lk.get('beard'):
        for y in range(56, 100):
            for x in range(26, 102):
                if hd.inside(x, y, 1) and y > 58 + abs(x - 64) * .15 and not (abs(x - 64) < 10 and my - 5 < y < my + 5):
                    im.set(x, y, hr[1] if (x + y) % 5 else hr[2])
        if lk.get('talk'):
            ell(im, 64, my, 7, 4, MOUTH_IN)
    if lk.get('mustache') or lk.get('beard'):
        im.poly([(50, my - 4), (64, my - 9), (78, my - 4), (76, my - 1), (64, my - 5), (52, my - 1)], hr[1])
        thick(im, [(52, my - 2), (64, my - 6), (76, my - 2)], hr[2], 1)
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
