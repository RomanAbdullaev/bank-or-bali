"""Заготовки для кадров кат-сцен обеда и вечера 320×180 (показываются ×2): предметы, руки, люди, буквы.

Сценарии — docs/lunch-scenes.md.

Имя кадра — код из сценария через дефис: lunch-cutlet-1. Низ кадра (ниже строки ≈115) закрывает окно диалога.
Кадры, где видны руки героя, рисуются для каждого тона кожи: lunch-cutlet-2-s1 … -s4.
"""
import os

import chars
import traits
from faces import NAMED
from pix import Img, load_png, rgb, shrink
from portraits import CLOTH, HAIR, SKIN, blob, portrait, thick

W, H = 320, 180
STEEL = ('ffffff', 'b9c4d4', '8797b0', '5b6d89')
MEAT = ('cd8d59', '99543a', '80432e', '402b2f')
CHINA = ('ffffff', 'ffffff', 'b9c4d4', '8797b0')


def bust(key, **extra):
    """Портрет персонажа 128×128 — то же лицо, что в окне диалога. У рисунков из chars/ меняются только речь и моргание."""
    if chars.has(key):
        return chars.draw(key, extra.get('talk'), extra.get('blink'))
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


def room(im, line=94, c='slate3', c2='slate2'):
    """Кафельная стена и деревянный стол от строки line."""
    tiles(im, line + 2, c, c2)
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 2, W, H - line - 2, 'woodl'); im.rect(0, line + 2, W, 2, 'brass')
    for y in range(line + 14, H, 13):
        im.hline(0, W - 1, y, 'wood')


FONT = dict(zip('АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', (
    '010101111101101 111100111101111 110101110101111 111100100100100 011011011111101 111100110100111 10101101010111011010110101 111001011001111 '
    '101101111111101 111101111111101 101101110101101 011101101101101 10001110111010110001 101101111101101 111101101101111 111101101101101 '
    '111101111100100 111100100100111 111010010010010 101101111001111 010111111111010 101101010101101 101101101111001 101101111001001 '
    '10101101011010110101 11111 110010011011011 10001100011110110101 100100111101111 111001011001111 10010101011110110101 111101111101101').split()))
FONT.update({
    'Д': '01100110011011111001', 'Ж': '1010101110001000111010101', 'И': '10011011101111011001', 'Й': '01101001101111011001', 'Л': '01110101010101011001',
    'М': '1000111011101011000110001', 'Ш': '1010110101101011010111111', 'Щ': '10101101011010111111''00001', 'Ы': '1000110001111011010111101', 'Ю': '1001010101111011010110010',
    'Ц': '10101010101011110001', 'Ф': '0111010101101010111000100', 'Ъ': '11000100011001010110', 'Й': '01101001101111011001',
    '!': '11101', '-': '000000111000000', '—': '000111000', ' ': '0000000000', '0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001011001111', '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001010010010', 'I': '111010010010111', 'S': '111100111001111', '?': '111001011000010', '8': '111101111101111'})


def glyph(ch):
    g = FONT[{'Ё': 'Е'}.get(ch, ch)]
    if ch == '—':
        return ['000', '000', '111', '000', '000']
    w = len(g) // 5
    return [g[i * w:i * w + w] for i in range(5)]


def text(im, s, x, y, c, k=1):
    """Надпись заглавными, буквы 5 строк высотой, масштаб k. Возвращает ширину."""
    x0 = x
    for ch in s:
        g = glyph('И' if ch == 'Й' else ch)
        if ch == 'Й':  # кратка — над буквой
            im.rect(x + k, y - 2 * k, 2 * k, k, c)
        if ch == 'Ё':
            im.rect(x, y - 2 * k, k, k, c); im.rect(x + 2 * k, y - 2 * k, k, k, c)
        for gy, row in enumerate(g):
            for gx, v in enumerate(row):
                if v == '1':
                    im.rect(x + gx * k, y + gy * k, k, k, c)
        x += (len(g[0]) + 1) * k
    return x - x0 - k


def text_mid(im, s, cx, y, c, k=1):
    text(im, s, cx - sum((len(glyph(ch)[0]) + 1) * k for ch in s) // 2, y, c, k)


def silhouette(img, c='night'):
    o = Img(img.w, img.h)
    o.px = [rgb(c) if p is not None else None for p in img.px]
    return o


HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand', 'faces')


def palych(jacket=None, mouth=None):
    """Палыч — рисунок дизайнера; пиджак можно сменить, улыбку — убрать."""
    im = load_png(os.path.join(HAND, 'palych.png'))
    if jacket:
        for y in range(84, 128):
            for x in range(128):
                p = im.get(x, y)
                if p is None or max(p[:3]) >= 90 or (p[0] > 70 and p[1] < 30):
                    continue
                v = sum(p[:3])
                if jacket == 'motley':
                    c = ('redl', 'yellow', 'blue', 'green', 'violet', 'brass')[(x // 7 + y // 7 * 2) % 6] if x % 7 and y % 7 else 'ink'
                else:
                    r = {'classic': ('263b84', '2f3749', '222838'), 'white': ('ffffff', 'b9c4d4', '8797b0')}[jacket]
                    c = r[0 if v > 150 else 1 if v > 105 else 2]
                    if jacket == 'white':
                        c = 'white' if v > 95 else 'fog'
                im.set(x, y, c)
    if mouth == 'flat':
        im.ellipse(65, 73, 18, 7, 'f8a691'); thick(im, [(52, 74), (78, 74)], '94432e', 2); thick(im, [(58, 80), (72, 80)], 'd78579', 1)
    return im


def mini(img, w):
    """Портрет, уменьшенный до w×w, — человек в глубине кадра."""
    return shrink(img, (0, 0, 128, 128), w, w)


def behind(im, img, x, y, line=94):
    """Портрет за столом: ниже кромки стола не рисуется."""
    for yy in range(max(0, min(img.h, line - y))):
        for xx in range(img.w):
            q = img.get(xx, yy)
            if q is not None:
                im.set(x + xx, y + yy, q)


def torso(im, x, y, w, bottom, c):
    """Плечи и спина: покатые плечи, ниже — прямо."""
    h = w * .3
    im.ellipse(x, y + h, w / 2, h, c); im.rect(x - w / 2, y + h, w, max(0, bottom - y - h), c)


def shade(im, x, y, w, c='night', bottom=H):
    """Тёмная фигура на переднем плане: x — середина, y — макушка, w — ширина плеч."""
    r = w * .2
    im.ellipse(x, y + r * 1.25, r, r * 1.25, c); im.rect(x - r * .45, y + r * 2, r * .9, r, c); torso(im, x, y + r * 2.6, w, bottom, c)


def back(im, x, y, w, hair, cloth, curly=False, bottom=130, neck='skin2'):
    """Человек со спины: x — середина, y — макушка, w — ширина плеч."""
    r = w * .22
    torso(im, x, y + r * 2.4 - 1, w + 2, bottom + 1, 'ink'); torso(im, x, y + r * 2.4, w, bottom, cloth[1])
    im.rect(x + w * .34, y + r * 2.4 + w * .3, w * .16, bottom - y - r * 2.4 - w * .3, cloth[2]); im.vline(x, y + r * 3.4, bottom - 4, cloth[2])
    im.rect(x - w * .1, y + r * 1.8, w * .2, r * .9, neck)
    if curly:
        for dx, dy in ((-.8, .8), (.8, .8), (-.5, .2), (.5, .2), (0, 0), (-.4, 1.2), (.4, 1.2), (0, .8)):
            blob(im, x + dx * r, y + r + dy * r * .7, r * .62, r * .62, hair)
    else:
        blob(im, x, y + r * 1.1, r, r * 1.15, hair)


def folder(im, x, y, w, c, papers=True):
    im.rect(x - 1, y - 1, w + 2, 11, 'ink'); im.rect(x, y, w, 9, c[1]); im.rect(x, y, w, 2, c[0]); im.rect(x, y + 7, w, 2, c[2])
    if papers:
        im.rect(x + w - 3, y + 2, 5, 5, 'paper')
    im.rect(x + 8, y + 3, 16, 4, 'paper')


def glass(im, x, y, w=26, h=36, f=0, ripple=False):
    """Гранёный стакан компота."""
    im.rect(x - 1, y - 1, w + 2, h + 2, 'ink'); im.rect(x, y, w, h, 'fog'); im.rect(x + 2, y + 7, w - 4, h - 9, 'red'); im.rect(x + 2, y + 7, w - 4, 2, 'redl')
    for k in range(x + 6, x + w - 2, 6):
        im.vline(k, y + 9, y + h - 3, 'redd')
    im.vline(x + 3, y + 2, y + h - 4, 'white')
    im.ellipse(x + w * .55, y + h - 8, 4, 3, 'wood')
    if ripple:
        d = (2, 5, 8, 5)[f]
        im.hline(x + w // 2 - d, x + w // 2 - d + 2, y + 8, 'white'); im.hline(x + w // 2 + d - 2, x + w // 2 + d, y + 8, 'white')


def phone(im, x, y, w, h, screen='night'):
    im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x - 1, y - 1, w + 2, h + 2, 'slate2'); im.rect(x + 1, y + 3, w - 2, h - 8, screen); im.rect(x + w // 2 - 3, y + h - 3, 6, 1, 'slate4')


def finger(im, tip, base, sk, w=9):
    """Вытянутый указательный палец."""
    limb(im, [base, tip], (sk[4]), w + 2); limb(im, [base, tip], sk[1], w)
    limb(im, [(base[0], base[1] + w * .25), (tip[0], tip[1] + w * .25)], sk[2], w * .4)


def poster(im, x, y, w, h):
    """Плакат председателя «Честно — значит вместе!»."""
    im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, 'paper'); im.rect(x + 3, y + 3, w - 6, h - 24, 'cyan')
    m = shrink(bust('chair'), (14, 4, 100, 100), min(w - 10, h - 26), min(w - 10, h - 26))
    im.blit(m, x + (w - m.w) // 2, y + h - 21 - m.h)
    text_mid(im, 'ЧЕСТНО —', x + w // 2, y + h - 18, 'red'); text_mid(im, 'ВМЕСТЕ!', x + w // 2, y + h - 10, 'ink')


def star(im, x, y, r, c='white'):
    im.vline(x, y - r, y + r, c); im.hline(x - r, x + r, y, c); im.rect(x - 1, y - 1, 3, 3, c)


def skin_ramp(key):
    return SKIN[str(NAMED[key].get('skin', '1'))]


def cloth_ramp(c):
    return CLOTH.get(c, CLOTH['slate3'])


def hair_ramp(c):
    return HAIR[c]


# ---------- улица и двор ----------
def drops(im, f, c='mist', n=130, y1=H, seed=3):
    """Косой дождь: четыре фазы без скачка на стыке."""
    k = seed
    for _ in range(n):
        k = (k * 1103515245 + 12345) % 2147483648
        x, y = (k >> 8) % W, ((k >> 16) + f * (H // 4)) % H
        if y < y1:
            im.line(x, y, x - 1, y + 4, c)


def yard(im, line=96):
    """Крыльцо курилки: кирпич, бетонный парапет с перилами от строки line."""
    im.rect(0, 0, W, line, 'slate2')
    for y in range(0, line, 9):
        im.hline(0, W - 1, y, 'slate1')
        for x in range((y // 9 % 2) * 11, W, 22):
            im.vline(x, y, min(line - 1, y + 8), 'slate1')
    parapet(im, line)


def parapet(im, line=96):
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 1, W, 5, 'mist'); im.rect(0, line + 1, W, 1, 'fog'); im.rect(0, line + 7, W, H - line - 7, 'slate3')
    for x in range(20, W, 56):
        im.vline(x, line + 7, H - 1, 'slate2')
    for x, y in ((40, 118), (150, 126), (236, 114), (290, 130)):
        im.hline(x, x + 9, y, 'slate4')


def urn(im, x, y):
    im.poly([(x - 13, y), (x + 13, y), (x + 10, y + 34), (x - 10, y + 34)], 'ink'); im.poly([(x - 11, y + 2), (x + 11, y + 2), (x + 8, y + 32), (x - 8, y + 32)], 'slate4')
    im.ellipse(x, y, 13, 4, 'ink'); im.ellipse(x, y, 11, 3, 'slate1')


def puff(im, x, y, r, c='fog', c2='mist'):
    """Клуб дыма."""
    for dx, dy, k in ((-.7, .2, .7), (.7, .25, .65), (-.2, -.45, .75), (.35, -.3, .7), (0, .2, .9)):
        im.ellipse(x + dx * r, y + dy * r + 1, k * r + 1, k * r * .8 + 1, c2)
    for dx, dy, k in ((-.7, .2, .7), (.7, .25, .65), (-.2, -.45, .75), (.35, -.3, .7), (0, .2, .9)):
        im.ellipse(x + dx * r, y + dy * r, k * r, k * r * .8, c)


def palm(im, x, y, sk, sleeve, frm, flip=False):
    """Раскрытая ладонь вверх, пальцы влево (flip — вправо)."""
    s = -1 if flip else 1
    limb(im, [frm, (x + s * 34, y + 6)], 'ink', 32); limb(im, [frm, (x + s * 34, y + 6)], sleeve[1], 30)
    limb(im, [(x + s * 30, y + 5), (x + s * 26, y + 4)], 'ink', 30); limb(im, [(x + s * 30, y + 5), (x + s * 26, y + 4)], 'white', 28)
    for k in (3, 2, 1, 0):
        a, b = (x - s * 8, y - 4 + k * 5), (x - s * (44 - abs(k - 1) * 4), y - 8 + k * 7)
        limb(im, [a, b], sk[4], 11); limb(im, [a, b], sk[1], 9); limb(im, [(a[0], a[1] + 2), (b[0], b[1] + 2)], sk[2], 4)
    blob(im, x + s * 6, y + 4, 27, 17, (sk[4],) * 4); blob(im, x + s * 6, y + 4, 26, 16, sk)
    im.ellipse(x + s * 2, y + 2, 16, 8, sk[2])
    limb(im, [(x + s * 14, y - 8), (x - s * 4, y - 18)], sk[4], 11); limb(im, [(x + s * 14, y - 8), (x - s * 4, y - 18)], sk[1], 9)


def stander(im, x, y, w, cloth, legs, bottom=H, pockets=False):
    """Человек в рост спереди без головы: x — середина, y — плечи."""
    waist = y + int(w * .95)
    torso(im, x, y, w + 2, waist + 1, 'ink'); torso(im, x, y, w, waist, cloth[1]); im.vline(x, y + 6, waist, cloth[2])
    for s in (-1, 1):
        limb(im, [(x + s * w * .48, y + w * .28), (x + s * w * .62, waist - 4)], 'ink', w * .22 + 2); limb(im, [(x + s * w * .48, y + w * .28), (x + s * w * .62, waist - 4)], cloth[1], w * .22)
    im.rect(x - w * .42 - 1, waist, w * .84 + 2, bottom - waist, 'ink'); im.rect(x - w * .42, waist, w * .84, bottom - waist, legs); im.vline(x, waist + 10, bottom, 'ink')
    if pockets:
        for s in (-1, 1):
            a = x + s * w * .3
            im.poly([(a - 6, waist + 5), (a + 6, waist + 5), (a + s * 5 + 5, waist + 22), (a + s * 5 - 6, waist + 22)], 'ink'); im.poly([(a - 5, waist + 6), (a + 5, waist + 6), (a + s * 5 + 4, waist + 20), (a + s * 5 - 5, waist + 20)], 'white')


def cat(im, x, y, c=None, asleep=False, blink=False):
    """Кошка: морда 44×36, x, y — середина морды."""
    c = c or HAIR['blond']
    for s in (-1, 1):
        im.poly([(x + s * 21, y - 2), (x + s * 19, y - 25), (x + s * 5, y - 14)], 'ink'); im.poly([(x + s * 19, y - 4), (x + s * 18, y - 21), (x + s * 7, y - 13)], c[1]); im.poly([(x + s * 17, y - 9), (x + s * 17, y - 17), (x + s * 11, y - 12)], 'redl')
    blob(im, x, y, 23, 18, ('2a191c',) * 4); blob(im, x, y, 22, 17, c)
    for k in (-5, 0, 5):
        im.vline(x + k, y - 16, y - 10, c[2])
    for s in (-1, 1):
        if asleep or blink:
            im.hline(x + s * 10 - 4, x + s * 10 + 4, y - 1, 'ink'); im.set(x + s * 10 - 4, y - 2, 'ink'); im.set(x + s * 10 + 4, y - 2, 'ink')
        else:
            im.ellipse(x + s * 10, y - 1, 6, 6, 'ink'); im.ellipse(x + s * 10, y - 1, 5, 5, 'yellow'); im.rect(x + s * 10 - 1, y - 5, 3, 9, 'ink'); im.set(x + s * 10 + 1, y - 4, 'white')
        for k in (0, 4):
            im.line(x + s * 14, y + 7 + k // 2, x + s * 28, y + 5 + k, 'white')
    im.rect(x - 2, y + 5, 5, 3, 'redl'); im.vline(x, y + 8, y + 10, 'ink'); im.hline(x - 4, x - 1, y + 11, 'ink'); im.hline(x + 1, x + 4, y + 11, 'ink')


def cactus(im, x, y, k=1.0, c=('91e896', '566b35', '3e4d23')):
    """Кактус в горшке: x — середина, y — низ горшка."""
    a = lambda v: v * k
    def arm(pts, w):
        limb(im, pts, 'ink', a(w) + 2)
        limb(im, pts, c[1], a(w))
        limb(im, [(p[0] - a(w) * .22, p[1]) for p in pts], c[0], max(1, a(2)))
    arm([(x - a(6), y - a(34)), (x - a(18), y - a(36)), (x - a(18), y - a(48))], 8); arm([(x + a(6), y - a(28)), (x + a(17), y - a(30)), (x + a(17), y - a(40))], 8)
    arm([(x, y - a(18)), (x, y - a(56))], 18)
    for i in range(6):
        im.hline(int(x - a(12) + i % 2 * a(18)), int(x - a(9) + i % 2 * a(18)), int(y - a(24 + i * 6)), 'lamp')
    blob(im, x, y - a(66), a(5) + 1, a(4) + 1, CLOTH['redl'])
    im.poly([(x - a(16) - 1, y - a(21)), (x + a(16) + 1, y - a(21)), (x + a(11) + 1, y + 1), (x - a(11) - 1, y + 1)], 'ink'); im.poly([(x - a(15), y - a(20)), (x + a(15), y - a(20)), (x + a(10), y), (x - a(10), y)], 'woodl'); im.rect(x - a(16), y - a(20), a(32), a(5), 'brass')


def rubik(im, x, y, s=9):
    """Кубик Рубика: собрана одна грань — передняя. x, y — левый верх передней грани."""
    n = s * 3
    im.poly([(x - 1, y), (x + n * .5, y - n * .4), (x + n * 1.5 + 1, y - n * .4), (x + n * 1.5 + 1, y + n * .6), (x + n, y + n + 1), (x - 1, y + n + 1)], 'ink')
    mix = ('blue', 'white', 'green', 'yellow', 'brass', 'blue', 'white', 'green', 'brass')
    for r in range(3):
        for c in range(3):
            im.rect(x + c * s + 1, y + r * s + 1, s - 2, s - 2, 'redl')
            tx, ty = x + c * s + (2 - r) * n / 6 + 1, y - (3 - r) * n * .4 / 3 + 1
            im.poly([(tx + n / 6, ty), (tx + n / 6 + s - 2, ty), (tx + s - 2, ty + n * .4 / 3 - 1), (tx, ty + n * .4 / 3 - 1)], mix[r * 3 + c])
            sx, sy = x + n + c * n / 6 + 1, y + r * s - c * n * .4 / 3
            im.poly([(sx, sy + 1), (sx + n / 6 - 1, sy - n * .4 / 3 + 1), (sx + n / 6 - 1, sy - n * .4 / 3 + s - 1), (sx, sy + s - 1)], mix[(r * 2 + c * 5 + 3) % 9])


def box(im, x, y, w, h):
    """Картонная коробка спереди, клапаны раскрыты."""
    im.poly([(x, y), (x - 16, y - 12), (x + w * .4, y - 9), (x + w * .5, y)], 'ink'); im.poly([(x + w, y), (x + w + 16, y - 12), (x + w * .6, y - 9), (x + w * .5, y)], 'ink')
    im.poly([(x + 1, y), (x - 13, y - 11), (x + w * .38, y - 8), (x + w * .48, y)], 'gold'); im.poly([(x + w - 1, y), (x + w + 13, y - 11), (x + w * .62, y - 8), (x + w * .52, y)], 'gold')
    im.rect(x - 1, y - 1, w + 2, h + 2, 'ink'); im.rect(x, y, w, h, 'brass'); im.rect(x, y, w, 3, 'gold'); im.rect(x + w * .44, y, w * .12, h, 'lamp'); im.rect(x + w - 6, y + 3, 6, h - 3, 'woodl')


def bill(im, x, y, w=54, h=26, tilt=0):
    im.poly([(x - 1, y - 1), (x + w + 1, y - 1 + tilt), (x + w + 1, y + h + 1 + tilt), (x - 1, y + h + 1)], 'ink'); im.poly([(x, y), (x + w, y + tilt), (x + w, y + h + tilt), (x, y + h)], 'green')
    im.poly([(x + 3, y + 3), (x + w - 3, y + 3 + tilt), (x + w - 3, y + h - 3 + tilt), (x + 3, y + h - 3)], 'phos')
    im.ellipse(x + w / 2, y + h / 2 + tilt / 2, h * .32, h * .32, 'greend'); text(im, '100', x + 5, y + h // 2 - 2, 'greend')


def terminal(im, x, y, w, h, screen='night'):
    im.rect(x - 9, y - 9, w + 18, h + 18, 'ink'); im.rect(x - 7, y - 7, w + 14, h + 14, 'papers'); im.rect(x - 7, y - 7, w + 14, 2, 'white'); im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, screen)
    for yy in range(y + 1, y + h, 3):
        im.hline(x, x + w - 1, yy, 'greend' if screen == 'night' else 'slate1')
