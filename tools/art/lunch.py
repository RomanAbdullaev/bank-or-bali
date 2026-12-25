"""Кадры обеденных кат-сцен 320×180 (показываются ×2). Сценарии — docs/lunch-scenes.md.

Имя кадра — код из сценария через дефис: lunch-cutlet-1. Низ кадра (ниже строки ≈115) закрывает окно диалога.
Кадры, где видны руки героя, рисуются для каждого тона кожи: lunch-cutlet-2-s1 … -s4.
"""
import traits
from faces import NAMED
from pix import Img, shrink
from portraits import SKIN, blob, portrait, thick

W, H = 320, 180
STEEL = ('ffffff', 'b9c4d4', '8797b0', '5b6d89')
MEAT = ('cd8d59', '99543a', '80432e', '402b2f')
CHINA = ('ffffff', 'ffffff', 'b9c4d4', '8797b0')


def bust(key, **extra):
    """Портрет персонажа 128×128 — то же лицо, что в окне диалога."""
    return portrait(dict(traits.single(NAMED[key], key), **extra))


# ---------- предметы ----------
def cutlet(im, cx, cy, rx, ry, seed=1):
    """Котлета: корочка, поджаристые крапины, блик жира."""
    blob(im, cx, cy + 2, rx + 1, ry + 1, ('402b2f',) * 4)
    blob(im, cx, cy, rx, ry, MEAT)
    k = seed
    for _ in range(int(rx * ry / 9)):
        k = (k * 1103515245 + 12345) % 2147483648
        dx, dy = (k >> 8) % int(rx * 2) - rx, (k >> 18) % int(ry * 2) - ry
        if (dx / (rx - 3)) ** 2 + (dy / (ry - 2)) ** 2 < 1:
            im.rect(cx + dx, cy + dy, 2, 1, 'woodd' if k % 3 else 'brass')
    thick(im, [(cx - rx * .55, cy - ry * .5), (cx - rx * .1, cy - ry * .68)], 'ffe5ce', 2)


def plate(im, cx, cy, rx, ry):
    im.ellipse(cx, cy + 3, rx + 1, ry + 1, 'ink')
    blob(im, cx, cy, rx, ry, CHINA)
    im.ellipse(cx, cy - 1, rx * .74, ry * .68, 'fog'); im.ellipse(cx, cy, rx * .72, ry * .64, 'white')


def steam(im, x, y, f, h=26):
    for i in range(h):
        if (i + f * 3) % 9 < 6:
            im.rect(x + (0, 1, 2, 2, 1, 0, -1, -1)[((i + f * 4) // 2) % 8], y - i, 2, 1, 'fog' if i < h * .6 else 'mist')


def tiles(im, y1, c='slate4', c2='slate3'):
    """Кафель за раздачей."""
    im.rect(0, 0, W, y1, c)
    for y in range(0, y1, 12):
        im.hline(0, W - 1, y, c2)
        for x in range((y // 12 % 2) * 12, W, 24):
            im.vline(x, y, min(y1 - 1, y + 11), c2)


def fork(im, tip, tail, up=True):
    """Вилка от зубцов tip к концу ручки tail."""
    (x0, y0), (x1, y1) = tip, tail
    n = max(1.0, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    px, py = -uy, ux
    at = lambda a, b: (x0 + ux * a + px * b, y0 + uy * a + py * b)
    for c, w in (('ink', 4), ('fog', 2)):
        thick(im, [at(24, 0), (x1, y1)], c, w + 1)
        for b in (-6, -2, 2, 6):
            thick(im, [at(0, b), at(15, b)], c, w)
        thick(im, [at(15, -6), at(19, -4), at(24, 0), at(19, 4), at(15, 6)], c, w + 1)
        thick(im, [at(15, -5), at(15, 5)], c, w + 1)
    thick(im, [at(26, -1), at(n - 4, -1)], 'white', 1)


def knife(im, tip, tail):
    (x0, y0), (x1, y1) = tip, tail
    mx, my = x0 + (x1 - x0) * .62, y0 + (y1 - y0) * .62
    thick(im, [(x0, y0), (mx, my)], 'ink', 8); thick(im, [(mx, my), (x1, y1)], 'ink', 7)
    thick(im, [(x0, y0), (mx, my)], 'fog', 5); thick(im, [(x0 - 1, y0 - 1), (mx - 1, my - 1)], 'white', 2)
    thick(im, [(mx, my), (x1, y1)], 'woodd', 5)


def limb(im, pts, c, w):
    """Рукав: линия с круглыми концами и сгибами."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 2) + 1
        for i in range(n + 1):
            im.ellipse(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w / 2, w / 2, c)


def fist(im, x, y, sk, sleeve, frm, ring=False, flip=False, cuff='white'):
    """Кулак, сжимающий прибор: рукав от точки frm, манжета, костяшки, большой палец. flip — правая сторона кадра."""
    s = -1 if flip else 1
    ex, ey = frm
    dx, dy = x - ex, y - ey
    n = (dx * dx + dy * dy) ** .5
    ux, uy = dx / n, dy / n
    wx, wy = x - ux * 12, y - uy * 12
    limb(im, [(ex, ey), (wx, wy)], 'ink', 28); limb(im, [(ex, ey), (wx, wy)], sleeve[1], 26)
    thick(im, [(ex - s, ey - 9), (wx - s, wy - 9)], sleeve[0], 3); limb(im, [(ex, ey + 8), (wx, wy + 8)], sleeve[2], 7)
    if cuff:
        thick(im, [(wx, wy), (wx + ux * 4, wy + uy * 4)], 'ink', 27); thick(im, [(wx, wy), (wx + ux * 4, wy + uy * 4)], cuff, 25)
    blob(im, x, y, 15, 13, (sk[4],) * 4); blob(im, x, y, 14, 12, sk)
    for i in range(4):  # пальцы
        fx, fy = x + s * (7 - i * 1), y - 9 + i * 6
        blob(im, fx, fy, 7, 4, (sk[4],) * 4); blob(im, fx, fy, 6, 3, sk)
    if ring:
        rx, ry = x + s * 7, y - 3
        im.rect(rx - 1, ry - 4, 4, 8, 'gold'); im.rect(rx - 1, ry - 6, 5, 4, 'ink'); im.rect(rx, ry - 6, 3, 3, 'redl'); im.set(rx, ry - 6, 'white')
    blob(im, x - s * 2, y - 11, 9, 5, (sk[4],) * 4); blob(im, x - s * 2, y - 11, 8, 4, sk)


def sleeve_to(im, shoulder, elbow, sleeve):
    """Плечо → локоть: верхняя часть рукава, предплечье рисует fist(frm=локоть)."""
    limb(im, [shoulder, elbow], 'ink', 28); limb(im, [shoulder, elbow], sleeve[1], 26)
    thick(im, [(shoulder[0], shoulder[1] - 10), (elbow[0], elbow[1] - 10)], sleeve[0], 3)


def holder(im, x, y, f, s=1):
    """Мундштук Риммы с незажжённой сигаретой (в столовой не курят)."""
    b = 1 if f == 2 else 0
    thick(im, [(x, y), (x + s * 22, y + 5 + b)], 'ink', 3); thick(im, [(x + s * 14, y + 3 + b), (x + s * 17, y + 4 + b)], 'gold', 3)
    thick(im, [(x + s * 23, y + 5 + b), (x + s * 34, y + 8 + b)], 'white', 3)


HERO_SLEEVE = ('8797b0', '5b6d89', '415069', '2f3749')
RIMMA_SLEEVE = ('c03a5b', '9e1e26', '820f0f', '5b1018')


# ================= Последняя котлета =================
def cutlet_1(f):
    """Поднос на раздаче: крошки и одна котлета под лучом. За подносом — тётя Валя."""
    im = Img(W, H, 'slate3')
    tiles(im, 104, 'slate3', 'slate2')
    # вытяжка с лампой
    im.rect(104, 0, 112, 10, 'ink'); im.rect(106, 0, 108, 8, 'slate4'); im.rect(106, 0, 108, 2, 'mist')
    im.rect(140, 8, 40, 4, 'ink'); im.rect(142, 8, 36, 3, 'lamp')
    im.blit(bust('valya', blink=f == 3), 190, -14)
    # пустые кастрюли слева
    for x, h in ((14, 34), (62, 24)):
        im.rect(x - 1, 102 - h - 1, 44, h + 8, 'ink'); im.rect(x, 102 - h, 42, h + 7, 'mist'); im.rect(x, 102 - h, 6, h + 7, 'fog'); im.rect(x + 34, 102 - h, 8, h + 7, 'slate4')
        im.rect(x - 3, 99 - h, 48, 5, 'ink'); im.rect(x - 2, 100 - h, 46, 3, 'fog')
    # прилавок
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 95, W, 85, 'mist'); im.rect(0, 95, W, 3, 'white'); im.rect(0, 142, W, 38, 'slate4')
    im.rect(0, 140, W, 2, 'slate2')
    # поднос в перспективе
    im.poly([(66, 99), (254, 99), (280, 135), (40, 135)], 'ink'); im.poly([(68, 100), (252, 100), (277, 133), (43, 133)], 'fog')
    im.poly([(76, 103), (244, 103), (264, 129), (56, 129)], 'slate4'); im.poly([(78, 105), (242, 105), (261, 129), (59, 129)], 'mist')
    # луч: пятно света и конус
    im.ellipse(160, 117, 50, 11, 'papers'); im.ellipse(160, 117, 42, 9, 'lamp')
    for y in range(12, 109):
        w = 18 + (y - 12) * 28 // 97
        for x in range(160 - w, 160 + w):
            if (x + y * 2 + f % 2) % 4 == 0 and not (x > 206):
                im.set(x, y, 'lamp')
    # следы бывших котлет и крошки
    for x, y in ((92, 113), (222, 111), (234, 122), (84, 123)):
        im.ellipse(x, y, 11, 3, 'slate4'); im.ellipse(x - 1, y - 1, 9, 2, 'brass'); im.ellipse(x - 1, y - 1, 7, 1.5, 'mist')
    for i in range(26):
        x, y = 70 + (i * 53) % 184, 107 + (i * 17) % 20
        im.rect(x, y, 2, 1, 'woodl' if i % 3 else 'wood')
    cutlet(im, 160, 114, 25, 11, 7)
    steam(im, 150, 100, f, 24); steam(im, 168, 98, (f + 2) % 4, 20)
    return im


def cutlet_2(f, skin='1'):
    """Дуэль: две вилки над котлетой, над ними — прищур Риммы."""
    im = Img(W, H, 'slate2')
    tiles(im, 96, 'slate2', 'slate1')
    # «скоростные» лучи дуэли за головой
    for x0, x1 in ((0, 40), (60, 88), (232, 260), (280, 320)):
        im.dither_rect(x0, 0, x1 - x0, 94, 'slate3', 2)
    im.blit(bust('npc_rimma', eyeshape='narrow'), 182, -20)
    holder(im, 242, 57, f, -1)
    # стол
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 96, W, 84, 'woodl'); im.rect(0, 96, W, 2, 'brass')
    for y in range(108, 180, 13):
        im.hline(0, W - 1, y, 'wood')
    plate(im, 132, 118, 52, 16)
    cutlet(im, 132, 115, 24, 10, 7)
    a, b = ((0, 0), (1, -1), (0, 0), (-1, 0))[f], ((0, 0), (-1, 0), (1, -1), (0, 0))[f]
    fork(im, (116 + a[0], 107 + a[1]), (36 + a[0], 92 + a[1]))
    fist(im, 48 + a[0], 96 + a[1], SKIN[skin], HERO_SLEEVE, (-30, 128))
    sleeve_to(im, (278, 92), (252, 110), RIMMA_SLEEVE)
    fork(im, (149 + b[0], 107 + b[1]), (214 + b[0], 95 + b[1]))
    fist(im, 206 + b[0], 98 + b[1], SKIN['1'], RIMMA_SLEEVE, (250, 110), ring=True, flip=True, cuff=None)
    return im


def cutlet_3a(f):
    """Римма режет котлету на равные доли, как ведомость. Рядом счёты."""
    im = Img(W, H, 'slate3')
    tiles(im, 96, 'slate3', 'slate2')
    im.rect(20, 12, 62, 46, 'ink'); im.rect(22, 14, 58, 42, 'paper')
    for y in range(22, 52, 7):
        im.hline(28, 58 - y % 9, y, 'slate4'); im.hline(66, 73, y, 'red')
    im.blit(bust('npc_rimma', mouth='smirk', blink=f == 2), 96, -20)
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 96, W, 84, 'woodl'); im.rect(0, 96, W, 2, 'brass')
    for y in range(108, 180, 13):
        im.hline(0, W - 1, y, 'wood')
    # счёты
    im.rect(262, 104, 58, 32, 'ink'); im.rect(264, 106, 54, 28, 'woodd'); im.rect(267, 109, 48, 22, 'paper')
    for i, k in enumerate((3, 5, 2, 4)):
        y = 111 + i * 5
        im.hline(267, 314, y + 1, 'slate3')
        for j in range(7):
            im.rect(268 + j * 5 + (12 if j >= k else 0), y, 4, 3, 'ink' if j in (3,) else 'red')
    plate(im, 160, 118, 58, 17)
    # четыре равные доли
    c = Img(W, H); cutlet(c, 160, 115, 30, 11, 7)
    for i in range(4):
        x0 = 130 + i * 15
        for y in range(98, 132):
            for x in range(x0 - 2, x0 + 17):
                p = c.get(x, y)
                if p is not None and (x0 <= x < x0 + 15 or (i == 0 and x < x0) or (i == 3 and x >= x0 + 15)):
                    im.set(x + (i * 2 - 3) * 2, y, p)
    dy = (0, 1, 2, 1)[f]
    sleeve_to(im, (212, 92), (246, 108), RIMMA_SLEEVE)
    knife(im, (173, 116 + dy), (232, 86 + dy))
    fist(im, 225, 90 + dy, SKIN['1'], RIMMA_SLEEVE, (250, 108), ring=True, flip=True, cuff=None)
    sleeve_to(im, (108, 92), (74, 108), RIMMA_SLEEVE)
    fork(im, (130, 110), (88, 82))
    fist(im, 95, 88, SKIN['1'], RIMMA_SLEEVE, (70, 108), cuff=None)
    return im


def cutlet_3b(f, skin='1'):
    """Котлета на вилке крупно, в глубине Римма не глядя пишет в блокнот."""
    im = Img(W, H, 'slate2')
    tiles(im, 80, 'slate2', 'slate1')
    im.rect(178, 0, 126, 6, 'slate4'); im.rect(182, 6, 118, 2, 'lamp')
    # Римма вдалеке за столиком
    r = shrink(bust('npc_rimma', eyeshape='narrow', mouth='frown'), (0, 0, 128, 128), 88, 88)
    im.blit(r, 200, 4)
    im.rect(168, 86, 152, 94, 'ink'); im.rect(168, 88, 152, 92, 'wood'); im.rect(168, 88, 152, 2, 'woodl')
    # блокнот и рука с карандашом
    im.poly([(206, 92), (262, 92), (268, 112), (200, 112)], 'ink'); im.poly([(208, 93), (260, 93), (266, 111), (203, 111)], 'paper')
    for i in range(4):
        im.hline(212 - i, 236 + (i * 11) % 18, 96 + i * 4, 'slate4')
    hx = (246, 249, 252, 249)[f]
    thick(im, [(hx - 8, 106), (hx + 6, 88)], 'ink', 4); thick(im, [(hx - 6, 104), (hx + 6, 88)], 'gold', 2)
    blob(im, hx + 6, 99, 9, 7, (SKIN['1'][4],) * 4); blob(im, hx + 6, 99, 8, 6, SKIN['1'])
    limb(im, [(hx + 18, 100), (288, 102), (282, 88)], 'ink', 16); limb(im, [(hx + 18, 100), (288, 102), (282, 86)], RIMMA_SLEEVE[2], 14); limb(im, [(hx + 18, 98), (287, 99), (281, 84)], RIMMA_SLEEVE[1], 10)
    # передний план: тарелка с пюре, вилка с котлетой
    im.rect(0, 112, 176, 68, 'ink'); im.rect(0, 114, 174, 66, 'woodl'); im.rect(0, 114, 174, 2, 'brass')
    plate(im, 58, 122, 54, 14); blob(im, 46, 113, 28, 11, ('ffffff', 'fce497', 'debd52', 'cd8d59'))
    thick(im, [(32, 110), (44, 107), (58, 110)], 'debd52', 1)
    dy = (0, -1, -1, 0)[f]
    fork(im, (92, 58 + dy), (150, 124 + dy))
    fist(im, 142, 114 + dy, SKIN[skin], HERO_SLEEVE, (186, 176), flip=True)
    cutlet(im, 84, 50 + dy, 44, 24, 7)
    for i, (x, y) in enumerate(((58, 78), (92, 82))):  # капля жира
        if (f + i * 2) % 4 < 3:
            im.rect(x, y + ((f + i * 2) % 4) * 7, 2, 3, 'gold')
    steam(im, 66, 24, f, 20); steam(im, 98, 24, (f + 2) % 4, 18)
    return im


SKINS = '1234'


def all_lunch():
    """(имя, номер кадра 0–3, картинка)."""
    for f in range(4):
        yield 'lunch-cutlet-1', f, cutlet_1(f)
        yield 'lunch-cutlet-3a', f, cutlet_3a(f)
        for s in SKINS:
            yield 'lunch-cutlet-2-s' + s, f, cutlet_2(f, s)
            yield 'lunch-cutlet-3b-s' + s, f, cutlet_3b(f, s)
