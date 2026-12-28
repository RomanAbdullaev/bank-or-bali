"""Титул и вступление (320×180, показываются ×2): дождливый Серогорск со щитом SUNNY BALI, пять слайдов после «Новая игра».
Движение (дождь, камера, машины, прохожие, толпа, кружка) — отдельные спрайты, их водит View/GameRoot.Title.cs."""
import math
import os
import random
import lang
from pix import Img, load_png, rgb

W, H = 320, 180

GL = {
    'Ч': ['1001', '1001', '0111', '0001', '0001'], 'Е': ['1111', '1000', '1110', '1000', '1111'], 'С': ['0111', '1000', '1000', '1000', '0111'],
    'Т': ['11111', '00100', '00100', '00100', '00100'], 'Н': ['1001', '1001', '1111', '1001', '1001'], 'О': ['0110', '1001', '1001', '1001', '0110'],
    'Б': ['1111', '1000', '1110', '1001', '1110'], 'А': ['0110', '1001', '1111', '1001', '1001'], 'К': ['1001', '1010', '1100', '1010', '1001'],
    'B': ['1110', '1001', '1110', '1001', '1110'], 'I': ['111', '010', '010', '010', '111'], 'G': ['0111', '1000', '1011', '1001', '0111'],
    'O': ['0110', '1001', '1001', '1001', '0110'], 'S': ['0111', '1000', '0110', '0001', '1110'], '3': ['1110', '0001', '0110', '0001', '1110'], ' ': ['00'] * 5,
    'U': ['1001', '1001', '1001', '1001', '0110'], 'N': ['1001', '1101', '1011', '1001', '1001'], 'Y': ['101', '101', '010', '010', '010'],
    'A': ['0110', '1001', '1111', '1001', '1001'], 'L': ['1000', '1000', '1000', '1000', '1111'],
}

GL.update(lang.ROWS)


def width(text, s=1):
    return sum((len(GL[c][0]) + 1) * s for c in lang.tr(text)) - s


def word(im, text, x, y, c, s=1):
    for ch in lang.tr(text):
        for gy, row in enumerate(GL[ch]):
            for gx, v in enumerate(row):
                if v == '1':
                    im.rect(x + gx * s, y + gy * s, s, s, c)
        x += (len(GL[ch][0]) + 1) * s


def tower(im, x, w, top, ground, body, edge, lit, rng, step=(6, 7), win=(3, 4), dark='night'):
    im.rect(x, top, w, ground - top, body); im.vline(x, top, ground - 1, edge); im.hline(x, x + w - 1, top, edge)
    for wy in range(top + 5, ground - 6, step[1]):
        for wx in range(x + 4, x + w - win[0] - 1, step[0]):
            r = rng.random()
            im.rect(wx, wy, win[0], win[1], 'gold' if r < lit * .7 else 'brass' if r < lit else dark)


def title_bg():
    """Грустный дождливый Серогорск. Дождь, щит и отблески — отдельными спрайтами поверх."""
    ground = 140
    im = Img(W, H, 'slate2')
    im.rect(0, 0, W, 34, 'slate1'); im.dither_rect(0, 34, W, 10, 'slate1', 2); im.dither_rect(0, 44, W, 10, 'slate1', 4)
    im.rect(0, 84, W, 60, 'slate3'); im.dither_rect(0, 74, W, 10, 'slate3', 2); im.dither_rect(0, 64, W, 10, 'slate3', 4)
    rng = random.Random(21)
    for cy, c in ((8, 'slate2'), (26, 'slate1'), (52, 'slate2')):  # низкие тучи с плоским низом
        x = -20
        while x < W:
            w = rng.randrange(22, 46)
            for k in range(3):
                im.ellipse(x + k * w / 3, cy + rng.randrange(-3, 3), w / 3, rng.randrange(4, 9), c)
            x += w + rng.randrange(10, 40)
    # Дальний план: стеклянный Сити в дымке и опоры щита
    for x, w, h in ((150, 16, 74), (168, 12, 92), (182, 18, 66), (203, 13, 84), (290, 14, 62), (306, 20, 50), (4, 22, 40), (30, 18, 52), (96, 22, 46), (122, 18, 58)):
        im.rect(x, ground - h, w, h, 'slate4'); im.dither_rect(x, ground - h, w, h, 'slate3', 2)
        im.vline(x + w - 1, ground - h, ground, 'slate3')
    im.vline(174, 40, 48, 'slate4')
    board_legs(im)
    # Средний план: панельки
    x = -6
    while x < W:
        w, h = rng.randrange(26, 46), rng.randrange(28, 60)
        tower(im, x, w, ground - h, ground, 'slate2', 'slate3', .16, rng, dark='slate1')
        if rng.random() < .6:
            ax = x + rng.randrange(4, w - 6); im.vline(ax, ground - h - 8, ground - h, 'slate2'); im.hline(ax - 2, ax + 2, ground - h - 6, 'slate2')
        x += w + 1
    # Ближний ряд: ЧестноБанк с вывеской между хрущёвками
    for x, w, h in ((0, 52, 34), (54, 48, 28), (270, 50, 36)):
        tower(im, x, w, ground - h, ground, 'slate1', 'slate2', .22, rng)
        im.rect(x + w // 2 - 3, ground - 10, 7, 10, 'night'); im.rect(x + w // 2 - 5, ground - 12, 11, 2, 'slate3')
    im.rect(196, 98, 66, 42, 'slate1'); im.rect(192, 94, 74, 4, 'slate4'); im.hline(192, 265, 94, 'mist')
    im.rect(200, 100, 58, 9, 'ink'); word(im, 'ЧЕСТНОБАНК', 205, 102, 'phos')
    for cx in range(200, 258, 13):
        im.rect(cx, 112, 5, 28, 'slate3'); im.vline(cx, 112, 139, 'slate4')
        im.rect(cx + 6, 116, 6, 24, 'night')
    im.rect(224, 118, 10, 22, 'brass'); im.vline(229, 118, 139, 'woodd')
    # Мокрый тротуар и дорога: отражение домов по строкам, размытое
    im.rect(0, ground, W, 5, 'slate3'); im.hline(0, W - 1, ground, 'slate4'); im.hline(0, W - 1, ground + 4, 'slate1')
    src = im.copy()
    for y in range(ground + 5, H):
        d = y - ground - 5
        shift = (0, 1, 0, -1)[(y // 2) % 4]
        for x in range(W):
            p = src.get(min(W - 1, max(0, x + shift)), ground - 2 - d * 2)
            keep = p in (rgb('gold'), rgb('brass'), rgb('phos')) and (y % 3 != 0)
            im.set(x, y, p if keep else ('night' if (d < 4 or (x + y) % 2) else 'slate1'))
    for x in range(10, W, 40):
        im.rect(x, 166, 18, 2, 'slate3')
    # Фонари: круг света и длинный блик на асфальте
    for lx in (112, 184, 284):
        im.vline(lx, 104, ground + 1, 'ink'); im.vline(lx + 1, 104, ground + 1, 'slate4'); im.hline(lx - 6, lx, 104, 'ink'); im.rect(lx - 8, 104, 5, 2, 'lamp')
        for y in range(106, ground):
            r = (y - 106) // 3 + 2
            for x in range(lx - 6 - r, lx - 5 + r):
                if (x + y) % 4 == 0 and (x // 2 + y) % 2 == 0: im.set(x, y, 'lamp')
        for y in range(ground + 6, H, 2):
            w = 2 + (y * 7 + lx) % 4
            im.hline(lx - 6 - w, lx - 6 + w, y, 'gold' if y % 4 else 'lamp')
    # Лужи
    for cx, cy, rx in ((150, 171, 24), (240, 158, 20), (300, 172, 18), (40, 174, 26)):
        im.ellipse(cx, cy, rx, 3, 'slate3'); im.ellipse(cx + 2, cy, rx - 4, 2, 'slate4')
        im.hline(cx - 5, cx + 4, cy - 1, 'mist')
    # Одинокий прохожий с портфелем под зонтом
    px, py = 150, 116
    im.ellipse(px, py, 14, 8, 'redl'); im.rect(px - 15, py, 31, 9, None)
    for y in range(py, py + 9):
        for x in range(px - 15, px + 16):
            im.set(x, y, src.get(x, y))
    im.hline(px - 14, px + 13, py - 1, 'redd'); im.vline(px, py - 10, py + 14, 'ink')
    for k in (-14, -5, 4, 13):
        im.set(px + k, py, 'redd')
    im.ellipse(px - 3, py + 6, 3.5, 4, 'woodd'); im.poly([(px - 10, py + 28), (px - 8, py + 10), (px + 2, py + 10), (px + 4, py + 28)], 'ink')
    im.rect(px - 8, py + 28, 4, 6, 'ink'); im.rect(px - 1, py + 28, 4, 6, 'ink'); im.rect(px + 4, py + 20, 9, 7, 'wood'); im.hline(px + 6, px + 10, py + 19, 'woodd')
    for k in range(10):
        im.hline(px - 9 + k % 3, px + 3 - k % 2, py + 36 + k * 2, 'ink')
    return im


# ================= Щит SUNNY BALI =================
BX, BY, BW, BH = 196, 8, 118, 64


def board_legs(im):
    for x in (212, 252, 292):
        im.rect(x, BY + BH, 3, 60, 'ink'); im.vline(x + 1, BY + BH, 130, 'slate3')
    for x in (212, 252):
        im.line(x, BY + BH, x + 40, BY + BH + 24, 'ink'); im.line(x + 40, BY + BH, x, BY + BH + 24, 'ink')
    im.rect(BX + 6, BY + BH, BW - 12, 2, 'slate4')  # мостик
    for x in range(BX + 6, BX + BW - 6, 5): im.vline(x, BY + BH + 2, BY + BH + 4, 'ink')


def board(f):
    """Щит SUNNY BALI: нарочито яркий, единственное цветное пятно в сером городе."""
    im = Img(BW, BH, 'ink')
    im.rect(1, 1, BW - 2, BH - 2, 'redl')
    x0, y0, w, h = 5, 5, BW - 10, BH - 10
    p = Img(w, h, '35c3f0')
    p.rect(0, 0, w, 10, '1ea4e6'); p.dither_rect(0, 10, w, 4, '1ea4e6', 2)
    sx, sy = 95, 10
    for k in range(12):  # лучи крутятся
        a = (k + f / 4) * math.pi / 6
        for r in range(11, 19):
            p.rect(int(sx + math.cos(a) * r), int(sy + math.sin(a) * r), 2, 2, 'fff27a')
    p.ellipse(sx, sy, 9, 9, 'ffd21f'); p.ellipse(sx - 1, sy - 1, 7, 7, 'fff27a')
    p.set(sx - 4, sy - 2, 'ink'); p.set(sx + 2, sy - 2, 'ink'); p.hline(sx - 3, sx + 1, sy + 2, 'ink'); p.set(sx - 4, sy + 1, 'ink'); p.set(sx + 2, sy + 1, 'ink')
    # Океан и волны
    p.rect(0, 29, w, 12, '0e86d4'); p.rect(0, 34, w, 7, '19b5d8')
    for y in (31, 34, 37):
        for x in range(-12, w, 14):
            p.hline(x + (f * 3 + y * 5) % 14, x + (f * 3 + y * 5) % 14 + 5, y, 'ffffff' if y > 31 else '7fe3f5')
    # Песок с пеной
    for x in range(w):
        e = 41 + int(round(1.5 * math.sin((x + f * 2) / 9)))
        p.vline(x, e, h, 'ffdf7e'); p.set(x, e, 'ffffff'); p.set(x, e + 1, 'f4c04e')
    for k in range(26): p.set((k * 37) % w, 45 + (k * 5) % 9, 'e8a93a')
    # Парусник
    p.poly([(60, 31), (60, 25), (67, 31)], 'ffffff'); p.poly([(58, 31), (58, 26), (53, 31)], 'ff5a7a'); p.poly([(51, 32), (69, 32), (66, 35), (54, 35)], 'ff7a1a')
    # Пальма
    for y in range(20, 50): p.rect(9 + (50 - y) // 7, y, 3, 1, 'a8622a' if y % 3 else '7a431a')
    for dx, dy in ((-13, 4), (-10, -4), (0, -8), (10, -5), (14, 3), (8, 9), (-6, 9)):
        for t in range(12):
            u = t / 11; px, py = 14 + dx * u, 20 + dy * u + 5 * u * u
            p.rect(int(px), int(py), 2, 3 if t < 9 else 2, '18b04a' if (t + dx) % 3 else '7be04a')
    p.ellipse(13, 23, 2, 2, '7a431a'); p.ellipse(17, 24, 2, 2, '7a431a')
    # Пляжный зонт и шезлонг
    p.vline(84, 38, 49, 'ffffff')
    for y in range(8):
        hw = int((1 - ((7 - y) / 8) ** 2) ** .5 * 13)
        for x in range(-hw, hw + 1): p.set(84 + x, 33 + y, 'ff3b5c' if ((x + 13) // 5) % 2 else 'ffffff')
    p.poly([(90, 50), (92, 47), (104, 47), (107, 42), (108, 43), (105, 50)], 'ff7a1a')
    # Надпись
    s = 2; tx = 3 + (w - width('SUNNY BALI', s)) // 2; ty = 13
    for dx in (-1, 0, 1, 2):
        for dy in (-1, 0, 1, 2): word(p, 'SUNNY BALI', tx + dx, ty + dy, 'b3123f', s)
    word(p, 'SUNNY BALI', tx, ty, 'fff27a' if f % 4 < 2 else 'ffffff', s)
    im.blit(p, x0, y0)
    # Бегущие лампочки
    pts = [(x, 2) for x in range(3, BW - 3, 6)] + [(BW - 4, y) for y in range(8, BH - 3, 6)] + [(x, BH - 4) for x in range(BW - 9, 2, -6)] + [(2, y) for y in range(BH - 9, 6, -6)]
    for k, (x, y) in enumerate(pts): im.rect(x, y, 2, 2, 'fff27a' if (k - f) % 4 < 2 else 'gold' if (k - f) % 4 == 2 else 'redd')
    return im


def glow():
    """Ореол щита на тучах и на мокром асфальте."""
    im = Img(W, H)
    for y in range(0, 92):
        for x in range(168, W):
            dx = max(BX - x, x - BX - BW, 0); dy = max(BY - y, y - BY - BH, 0); d = (dx * dx + dy * dy) ** .5
            if 0 < d < 5 and (x + y) % 2 == 0 or 5 <= d < 11 and x % 2 == 0 and y % 2 == 0 or 11 <= d < 18 and x % 4 == 0 and y % 4 == 0: im.set(x, y, '6b4a3c' if d < 5 else '54424a')
    return im


def wet(f):
    im = Img(W, H); rng = random.Random(9)
    for y in range(147, H, 2):
        for k, c in enumerate(('2f7fa6', 'b08a3a', '8a3450', '2f7fa6', 'a8895a')):
            cx = 206 + k * 24 + rng.randrange(-4, 5) + (0, 1, 0, -1)[(f + y // 2) % 4]
            n = rng.randrange(1, 5)
            if rng.random() < .75: im.hline(cx - n, cx + n, y, c)
    return im


# ================= Дождь =================
def rain_tile(n, lo, hi, c, seed, th=1):
    """Бесшовная плитка: в игре едет непрерывно, без смены кадров."""
    im = Img(W, H); rng = random.Random(seed)
    for _ in range(n):
        x, y, L = rng.randrange(W), rng.randrange(H), rng.randrange(lo, hi)
        for k in range(L):
            for t in range(th):
                im.set((x - k // 4 + t) % W, (y + k) % H, c)
    return im


# ================= 1. Город сверху =================
CW = 640
ROADS_V, ROADS_H, RW = (58, 262, 470), (40, 104), 26


def tower_top(im, x, base, w, d, h, kind, rng):
    """Небоскрёб: фасад высотой h стоит на base, крыша w×d над ним."""
    y = base - h - d
    roof, wall, mul, lit, rim = {'glass': ('slate4', 'uv', 'blue', 'cyan', 'mist'), 'dark': ('slate3', 'night', 'slate1', 'gold', 'slate4'),
                                 'steel': ('mist', 'slate3', 'slate4', 'lamp', 'fog'), 'brick': ('wood', 'woodd', 'wood', 'gold', 'woodl')}[kind]
    im.rect(x + w, y + 6, 5, base - y - 6, 'night')
    im.rect(x, y, w, d, roof); im.frame(x, y, w, d, rim); im.frame(x + 2, y + 2, w - 4, d - 4, 'slate2' if kind != 'brick' else 'woodd')
    im.rect(x, y + d, w, h, wall); im.hline(x, x + w - 1, y + d, 'ink'); im.vline(x, y + d, base - 1, mul)
    for wx in range(x + 3, x + w - 2, 5):
        for wy in range(y + d + 3, base - 3, 4):
            r = rng.random()
            im.rect(wx, wy, 3, 2, lit if r < .3 else 'gold' if r < .4 else mul)
    if kind == 'glass':
        for k in range(h):  # косой блик стекла
            gx = x + 2 + (k * 2) // 3
            if gx < x + w - 5 and k % 4 == 0: im.rect(gx, y + d + 1 + k, 4, 1, 'fog')
    im.rect(x + 1, base - 4, w - 2, 4, 'gold' if kind != 'brick' else 'brass'); im.dither_rect(x + 1, base - 4, w - 2, 4, 'woodd', 3)
    if w >= 34 and d >= 20:
        cx, cy = x + w // 2, y + d // 2
        im.ellipse(cx, cy, 9, 7, 'slate2'); im.ellipse(cx, cy, 7, 5, 'slate3')
        im.vline(cx - 2, cy - 3, cy + 2, 'white'); im.vline(cx + 2, cy - 3, cy + 2, 'white'); im.hline(cx - 2, cx + 2, cy, 'white')
    else:
        im.rect(x + 5, y + 4, 6, 4, 'fog'); im.rect(x + 5, y + 7, 6, 1, 'slate2')
        if w > 22: im.rect(x + w - 11, y + d - 9, 5, 4, 'fog'); im.rect(x + w - 11, y + d - 6, 5, 1, 'slate2')
    return x + w - 4, y + 3


def city_top():
    """Плитка 640×180 без шва: камера едет вправо по кругу. Слои: земля, три ряда домов, эстакады, два набора красных огней на крышах."""
    rng = random.Random(12)
    g = Img(CW, H, 'slate2')
    for _ in range(1500): g.set(rng.randrange(CW), rng.randrange(H), 'slate3')
    for y in ROADS_H:
        g.rect(0, y - 3, CW, RW + 6, 'slate4'); g.rect(0, y, CW, RW, 'slate1')
        for x in range(0, CW, 16): g.rect(x, y + RW // 2 - 1, 8, 1, 'gold')
        for _ in range(60):
            x = rng.randrange(CW - 12); g.hline(x, x + rng.randrange(3, 10), y + rng.randrange(2, RW - 2), 'slate2')
        for x in range(8, CW, 40):  # фонари и свет на мокром асфальте
            g.set(x, y - 2, 'lamp')
            for k in range(26):
                a, b = rng.randrange(-6, 7), rng.randrange(0, 8)
                if abs(a) + b < 9: g.set(x + a, y + b, 'brass')
    beacons, rows = [], [Img(CW, H), Img(CW, H), Img(CW, H)]
    spans = [(92, 254), (296, 462), (504, 640 + 50)]  # между эстакадами; последний заходит за шов
    kinds = ['glass', 'dark', 'steel', 'glass', 'brick', 'dark', 'glass', 'steel']
    n = 0
    for r, (base, hs, ds) in enumerate(((36, (24, 40), (18, 26)), (100, (34, 60), (13, 20)), (196, (34, 50), (16, 24)))):
        for a, b in spans:
            x = a
            while x < b - 16:
                w = min(rng.randrange(24, 46), b - x)
                if b - x - w < 20: w = b - x
                if r == 1 and rng.random() < .16 and w < 40:  # сквер
                    im = rows[r]; im.rect(x, 72, w - 5, 26, 'greend')
                    for _ in range(7): im.ellipse(x + rng.randrange(5, w - 9), rng.randrange(76, 94), 5, 4, 'green')
                    x += w; continue
                tmp = Img(CW * 2, H)
                bx, by = tower_top(tmp, x, base, w - 6, rng.randrange(*ds), rng.randrange(*hs), kinds[n % 8], rng); n += 1
                for yy in range(H):
                    for xx in range(x, min(CW * 2, x + w + 2)):
                        p = tmp.px[yy * tmp.w + xx]
                        if p is not None: rows[r].set(xx % CW, yy, p)
                if by > 2: beacons.append((bx % CW, by))
                x += w
    over = Img(CW, H)
    for x in ROADS_V:
        over.rect(x + RW + 2, 0, 5, H, 'night'); over.rect(x - 2, 0, RW + 4, H, 'mist'); over.rect(x - 1, 0, RW + 2, H, 'slate4'); over.rect(x, 0, RW, H, 'slate1')
        for y in range(2, H, 15): over.rect(x + RW // 2 - 1, y, 1, 8, 'gold')
        for y in range(0, H, 24): over.hline(x, x + RW - 1, y, 'slate2')
    lights = [Img(CW, H), Img(CW, H)]
    for i, (x, y) in enumerate(beacons):
        im = lights[i % 2]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                im.set((x + dx) % CW, y + dy, 'skin1' if dx == dy == 0 else 'redl')
    return g, rows, over, lights


def car(c, light, horizontal=True, bus=False):
    n, w = (26, 9) if bus else (13, 7)
    im = Img(n + 5, w)
    im.rect(0, 0, n, w, c); im.frame(0, 0, n, w, 'ink')
    if bus:
        im.hline(2, n - 3, 1, light); im.rect(6, 3, 4, 3, 'fog'); im.rect(15, 3, 4, 3, 'fog'); im.vline(n - 2, 1, w - 2, 'cyan')
    else:
        im.rect(4, 1, 5, w - 2, light); im.vline(3, 1, w - 2, 'night'); im.vline(9, 1, w - 2, 'night')
    im.set(0, 1, 'redl'); im.set(0, w - 2, 'redl')
    for y in (1, w - 2):
        im.hline(n, n + 2, y, 'lamp'); im.set(n + 4, y, 'lamp')
    if horizontal:
        return im
    o = Img(im.h, im.w)
    for y in range(im.h):
        for x in range(im.w):
            o.px[x * o.w + y] = im.px[y * im.w + x]
    return o


def flipped(im, horizontal):
    o = Img(im.w, im.h)
    for y in range(im.h):
        for x in range(im.w):
            o.set(x if not horizontal else im.w - 1 - x, y if horizontal else im.h - 1 - y, im.get(x, y))
    return o


# ================= 2. ЧестноБанк и прохожие =================
def bank(dim=False, s=1.4):
    """Фасад в масштабе s, низ — над окном текста; dim — в неоне погасло «ЧЕСТНО»."""
    im = Img(W, H, 'slate1')
    im.dither_rect(0, 40, W, 40, 'slate2', 2); im.rect(0, 80, W, 100, 'slate2')
    X = lambda v: int(round(160 + (v - 160) * s))
    Y = lambda v: int(round(50 + (v - 82) * s))

    def r(x, y, w, h, c):
        im.rect(X(x), Y(y), max(1, X(x + w) - X(x)), max(1, Y(y + h) - Y(y)), c)
    rng = random.Random(14)
    for x, w, h in ((-10, 40, 62), (32, 30, 48), (64, 34, 70), (222, 34, 66), (258, 28, 44), (288, 42, 72)):
        r(x, 128 - h, w, h, 'slate3' if h > 60 else 'night')
        for wy in range(128 - h + 5, 122, 8):
            for wx in range(x + 4, x + w - 5, 7):
                r(wx, wy, 3, 4, 'gold' if rng.random() < .25 else 'slate1')
    r(-60, 128, 440, 90, 'slate1'); r(-60, 128, 440, 4, 'slate4')
    # Здание
    r(106, 66, 108, 62, 'slate4'); r(102, 62, 116, 5, 'fog'); r(102, 66, 116, 2, 'slate2')
    im.poly([(X(102), Y(62)), (X(160), Y(46)), (X(218), Y(62))], 'mist'); im.poly([(X(114), Y(60)), (X(160), Y(49)), (X(206), Y(60))], 'slate3')
    r(154, 53, 6, 4, 'gold'); r(160, 53, 6, 4, 'brass'); r(157, 52, 6, 4, 'lamp')
    for k in range(6):
        cx = 110 + k * 19
        r(cx, 86, 7, 38, 'fog'); r(cx, 86, 2, 38, 'white'); r(cx + 5, 86, 2, 38, 'mist'); r(cx - 1, 84, 9, 2, 'white'); r(cx - 1, 122, 9, 2, 'white')
        if k < 5:
            door = k == 2
            r(cx + 9, 90, 8, 34, 'gold' if door else 'uv'); r(cx + 9, 90, 8, 1, 'ink'); r(cx + 13, 90, 1, 34, 'woodd' if door else 'slate2')
            if not door:
                r(cx + 10, 92, 2, 8, 'cyan'); r(cx + 9, 106, 8, 1, 'slate2')
    r(102, 124, 116, 2, 'fog'); r(98, 126, 124, 2, 'mist')
    # Неоновая вывеска
    t = max(1, int(round(s * 1.35)))
    tw = width('ЧЕСТНОБАНК', t)
    cy = Y(76)
    x0, y0, pad = 160 - tw // 2, cy - 5 * t // 2, t + 2
    im.rect(x0 - pad, y0 - pad, tw + 2 * pad, 5 * t + 2 * pad, 'night'); im.frame(x0 - pad, y0 - pad, tw + 2 * pad, 5 * t + 2 * pad, 'ink')
    if not dim:
        g = Img(W, H)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            word(g, 'ЧЕСТНОБАНК', x0 + dx, y0 + dy, 'green', t)
        im.blit(g, 0, 0)
    word(im, 'ЧЕСТНОБАНК', x0, y0, 'greend' if dim else 'phos', t)
    if dim:  # неон барахлит: «ЧЕСТНО» гаснет, «БАНК» горит
        word(im, 'БАНК', x0 + width('ЧЕСТНО', t) + t, y0, 'phos', t)
    # Отблеск вывески на мокрой площади
    for y in range(Y(132), H, 2):
        w = tw // 2 - (y * 5) % 17
        for x in range(160 - w, 160 + w):
            if (x + y) % 3 == 0: im.set(x, y, 'greend' if dim else 'green')
    return im


def walker(coat, dark, um, umd, f, skirt=False, bag=None):
    """Прохожий под зонтом сбоку, идёт вправо, 4 фазы шага."""
    im = Img(30, 48); c = 15; up = 1 if f % 2 else 0
    step = (5, 2, -5, -2)[f]
    hip, foot = 32 - up, 45
    for s, col in ((-1, 'ink'), (1, 'woodd' if skirt else 'slate1')):
        dx = step * s
        kx = c + dx // 2 + (1 if dx > 0 else 0)
        lift = 2 if (f in (1, 3) and (s > 0) == (f == 1)) else 0
        for a, b in (((c, hip), (kx, 38)), ((kx, 38), (c + dx, foot - lift))):
            for t in range(3): im.line(a[0] + t - 1, a[1], b[0] + t - 1, b[1], col)
        im.rect(c + dx - 1, foot - lift, 5, 2, 'ink')
    im.poly([(c - 5, 18 - up), (c + 4, 18 - up), (c + (7 if skirt else 5), 36 - up), (c - (8 if skirt else 6), 36 - up)], coat)
    im.vline(c - 4, 20 - up, 35 - up, dark); im.hline(c - 6, c + 5, 35 - up, dark)
    im.rect(c - 1, 15 - up, 3, 4, 'skin2'); im.ellipse(c, 13 - up, 4, 4.5, 'skin1'); im.ellipse(c - 1.5, 10 - up, 4, 2.6, 'woodd'); im.rect(c - 5, 10 - up, 2, 6, 'woodd'); im.set(c + 2, 13 - up, 'ink')
    im.line(c + 1, 21 - up, c + 6, 25 - up, dark); im.line(c + 1, 22 - up, c + 6, 26 - up, dark)
    im.vline(c + 7, 3 - up, 26 - up, 'ink'); im.set(c + 7, 25 - up, 'skin1')
    if bag: im.rect(c - 9, 28 - up, 7, 6, bag); im.hline(c - 7, c - 5, 27 - up, 'ink')
    for y in range(0, 10):  # купол
        for x in range(30):
            if ((x + .5 - 18) / 12) ** 2 + ((y + .5 - 10) / 8.5) ** 2 <= 1: im.set(x, y + 1 - up, um if x < 21 else umd)
    for x in (9, 14, 19, 24): im.set(x, 10 - up, None)
    im.vline(18, 0, 2 - up, 'ink')
    im.outline('ink')
    return im


WALKERS = [('slate4', 'slate3', 'redl', 'red', False, 'wood'), ('redd', 'ink', 'gold', 'brass', True, None), ('brass', 'woodd', 'cyan', 'blue', False, None),
           ('green', 'greend', 'violet', 'uv', True, 'redl'), ('slate3', 'night', 'ink', 'night', False, 'woodd'), ('papers', 'wood', 'green', 'greend', True, None)]


# ================= 3. Толпа к окошку =================
def hall():
    im = Img(W, H, 'slate3')
    for x in range(0, W, 20):
        im.vline(x, 0, 104, 'slate2')
    im.rect(0, 0, W, 10, 'slate2')
    for x in (40, 130, 220):
        im.rect(x, 4, 50, 4, 'lamp'); im.dither_rect(x - 6, 10, 62, 8, 'slate4', 2)
    im.rect(0, 104, W, 76, 'slate2')
    for y in range(108, H, 9):
        im.hline(0, W - 1, y, 'slate1')
    im.rect(0, 70, W, 36, 'wood'); im.rect(0, 68, W, 4, 'woodl'); im.hline(0, W - 1, 68, 'gold')
    for x in range(0, W, 26):
        im.vline(x, 74, 105, 'woodd')
    for x, on in ((24, False), (122, True), (228, False)):
        w = 76 if on else 68
        im.rect(x - 4, 20, w + 8, 50, 'woodd'); im.rect(x, 24, w, 46, 'lamp' if on else 'night')
        if on:
            im.dither_rect(x, 24, w, 46, 'paper', 2)
            # Клерк за стеклом — герой: лица не видно, его выбирают в анкете
            im.ellipse(160, 46, 8, 9, 'slate1'); im.poly([(140, 70), (146, 57), (174, 57), (180, 70)], 'slate1')
        else:
            for y in range(28, 68, 4):
                im.hline(x, x + w - 1, y, 'slate2')
    im.rect(128, 11, 64, 10, 'night'); im.frame(128, 11, 64, 10, 'ink'); word(im, 'ОКНО 3', 160 - width('ОКНО 3') // 2, 13, 'phos')
    return im


def person_back(s, coat, dark, hair, hat=None):
    im = Img(int(34 * s), int(66 * s))
    c = 17 * s
    im.poly([(c - 15 * s, 66 * s), (c - 14 * s, 27 * s), (c - 9 * s, 21 * s), (c + 9 * s, 21 * s), (c + 14 * s, 27 * s), (c + 15 * s, 66 * s)], coat)
    im.rect(c - 1, 26 * s, max(1, s), 40 * s, dark); im.rect(c - 10 * s, 30 * s, max(1, s), 36 * s, dark); im.rect(c + 9 * s, 30 * s, max(1, s), 36 * s, dark)
    im.rect(c - 4 * s, 16 * s, 8 * s, 6 * s, 'skin2'); im.ellipse(c, 11 * s, 8 * s, 9 * s, hair)
    im.ellipse(c - 8 * s, 12 * s, 1.6 * s, 2.5 * s, 'skin2'); im.ellipse(c + 8 * s, 12 * s, 1.6 * s, 2.5 * s, 'skin2')
    if hat == 'cap':
        im.ellipse(c, 7 * s, 9 * s, 6 * s, dark); im.rect(c - 9 * s, 7 * s, 18 * s, 3 * s, dark)
    elif hat == 'scarf':
        im.ellipse(c, 11 * s, 9 * s, 10 * s, 'redl'); im.poly([(c - 6 * s, 18 * s), (c + 6 * s, 18 * s), (c, 27 * s)], 'redl')
        for dx, dy in ((-4, 6), (3, 9), (-2, 13), (5, 14)):
            im.rect(c + dx * s, dy * s, max(1, s), max(1, s), 'lamp')
    elif hat == 'long':
        im.rect(c - 8 * s, 11 * s, 16 * s, 16 * s, hair)
    im.rect(c - 14 * s, 21 * s, 28 * s, 2 * s, dark)
    for x in range(im.w):  # скруглить плечи после воротника
        for y in range(int(21 * s), int(27 * s)):
            if abs(x - c) > (9 + (y / s - 21) * 5 / 6) * s: im.set(x, y, None)
    im.outline('ink')
    return im


CROWD = [('slate4', 'slate2', 'woodd', None), ('wood', 'woodd', 'papers', 'scarf'), ('green', 'greend', 'woodd', 'cap'), ('redd', 'ink', 'gold', 'long'),
         ('uv', 'night', 'woodl', None), ('brass', 'woodl', 'ink', 'long'), ('slate2', 'night', 'fog', 'cap')]


# ================= 4. Палыч и кружка BIG BOSS (по рисунку дизайнера) =================
PX, PY = 192, 24  # угол кадра в рисунке кабинета


def inside(x, y, pts):
    ok = False
    for k in range(len(pts)):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % len(pts)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): ok = not ok
    return ok


def palych():
    """Кабинет крупно, без сигареты и кисти у подбородка, и рука с кружкой отдельным спрайтом."""
    src = load_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand', 'scenes', 'briefing.png'))
    im = Img(W, H)
    for y in range(H):
        for x in range(W):
            im.set(x, y, src.get(PX + x, PY + y))
    old = im.copy()
    for y in range(82, 108):  # дым — цветом того, что левее
        for x in range(150, 158):
            im.set(x, y, old.get(149, y))
    shirt = [(163, 98), (198, 100), (184, 141), (168, 156), (149, 152)]
    tie = [(171, 107), (179, 107), (176, 113), (170, 140), (150, 156), (152, 140), (172, 113)]
    for y in range(107, 147):
        for x in range(150, 197):
            if inside(x, y, [(150, 107), (166, 104), (183, 107), (197, 128), (188, 147), (174, 141), (152, 122)]):
                im.set(x, y, 'red' if inside(x, y, tie) else 'papers' if inside(x, y, shirt) else 'ink')
    # Рука: кисть дизайнера поверх кружки, манжета и рукав
    arm = Img(74, 100)
    arm.poly([(38, 34), (58, 32), (73, 99), (40, 99)], 'ink')
    arm.line(38, 36, 41, 99, 'woodd'); arm.line(58, 34, 73, 99, 'woodd'); arm.line(48, 44, 56, 99, 'woodd')
    arm.poly([(37, 32), (56, 26), (60, 34), (39, 41)], 'papers'); arm.line(38, 40, 59, 34, 'mist')
    arm.blit(mug(), 0, 0)
    for y in range(40):
        for x in range(36):
            c = old.get(155 + x, 104 + y)
            if c and c[0] > 200 and c[0] - c[2] > 40 and y > 3 and not (y < 14 and x > 22):
                arm.set(22 + x, 1 + y, c)
    mon = Img(W, H)  # монитор стоит перед рукавом
    for y in range(126, H):
        for x in range(182, 306):
            if inside(x, y, [(199, 131), (286, 127), (305, 147), (305, 181), (184, 181), (187, 164), (194, 139)]): mon.set(x, y, old.get(x, y))
    return im, arm, mon


def mug():
    im = Img(36, 30)
    im.ellipse(29, 14, 5, 7, 'papers'); im.ellipse(28, 14, 3, 4, None)
    im.rect(2, 4, 26, 24, 'white'); im.rect(2, 4, 3, 24, 'papers'); im.hline(3, 26, 28, 'papers')
    im.ellipse(15, 4, 13, 3, 'papers'); im.ellipse(15, 4, 11, 2, 'wood')
    word(im, 'BIG', 15 - width('BIG') // 2, 10, 'red'); word(im, 'BOSS', 15 - width('BOSS') // 2, 18, 'red')
    im.outline('ink')
    return im


def steam(f):
    im = Img(16, 18)
    for y in range(18):
        for k, x in enumerate((3, 10)):
            if (y + f * 3 + k * 4) % 9 < 6: im.rect(x + (0, 1, 1, 0, -1, -1)[(y // 2 + f * 2 + k) % 6], y, 2, 1, 'fog' if y > 8 else 'papers')
    return im


# ================= 5. Рабочее место =================
def desk(lamp_on, screen):
    """screen: 0 — выключен, 1–3 — загружается."""
    im = Img(W, H, 'slate2')
    for x in range(0, W, 16):
        im.vline(x, 0, 100, 'slate1')
    # Окно в дождь
    im.rect(20, 10, 74, 62, 'slate4'); im.rect(24, 14, 66, 54, 'slate1')
    rng = random.Random(3)
    x = 24
    while x < 88:
        w, h = rng.randrange(8, 16), rng.randrange(12, 36)
        im.rect(x, 68 - h, min(w, 90 - x), h, 'night')
        for wy in range(68 - h + 3, 66, 5):
            for wx in range(x + 2, min(x + w - 2, 88), 4):
                if rng.random() < .4: im.rect(wx, wy, 2, 2, 'gold')
        x += w + 1
    for _ in range(46):
        x, y = rng.randrange(25, 89), rng.randrange(14, 64); im.line(x, y, x - 1, y + 3, 'slate4')
    im.vline(57, 14, 67, 'slate4'); im.rect(16, 70, 82, 4, 'mist')
    # Доска почёта: рамка пока пустая
    im.rect(262, 16, 38, 46, 'brass'); im.rect(265, 19, 32, 40, 'slate3'); im.rect(278, 30, 6, 6, 'slate4'); im.rect(275, 38, 12, 10, 'slate4')
    if lamp_on:
        for y in range(44, 116):  # конус света
            half = 8 + (y - 44) * 0.75
            for x in range(int(76 - half), int(76 + half)):
                if (x + y) % 2 == 0: im.set(x, y, 'gold' if (x + y) % 4 else 'lamp')
    # Стол
    im.rect(0, 112, W, 68, 'wood'); im.rect(0, 112, W, 3, 'gold' if lamp_on else 'woodl'); im.rect(0, 115, W, 2, 'woodd')
    for y in range(121, H, 7):
        for _ in range(9):
            x = rng.randrange(W); im.hline(x, x + rng.randrange(8, 30), y + rng.randrange(3), 'woodd')
    if lamp_on:
        for y in range(118, 142):
            for x in range(20, 136):
                if ((x - 78) / 56) ** 2 + ((y - 126) / 13) ** 2 <= 1 and (x + y) % 2 == 0: im.set(x, y, 'brass')
    # Терминал SUMSANG
    im.rect(140, 30, 104, 82, 'ink'); im.rect(141, 31, 102, 80, 'papers'); im.hline(141, 242, 31, 'paper'); im.vline(141, 31, 110, 'paper')
    im.rect(148, 38, 88, 60, 'ink'); im.rect(149, 39, 86, 58, 'night'); im.rect(178, 101, 28, 7, 'brass'); im.rect(230, 103, 5, 3, 'phos' if screen else 'redd')
    im.rect(160, 112, 64, 6, 'ink'); im.rect(161, 112, 62, 5, 'papers')
    if screen:
        word(im, 'ЧЕСТНОБАНК', 192 - width('ЧЕСТНОБАНК') // 2, 45, 'phos'); im.hline(154, 229, 54, 'green')
    if screen >= 2:
        for k, w in enumerate((26, 18, 22)):
            im.rect(154, 60 + k * 9, w, 2, 'green'); im.frame(186, 58 + k * 9, 44, 7, 'greend')
    if screen >= 3:
        im.rect(154, 87, 34, 7, 'green'); im.rect(196, 87, 34, 7, 'red')
    im.rect(152, 120, 80, 12, 'papers'); im.frame(152, 120, 80, 12, 'ink')
    for y in range(122, 130, 3):
        for x in range(155, 229, 5):
            im.rect(x, y, 4, 2, 'mist')
    # Лампа
    im.rect(56, 114, 26, 4, 'brass'); im.hline(56, 81, 114, 'gold'); im.line(66, 114, 58, 74, 'gold'); im.line(67, 114, 59, 74, 'brass'); im.line(58, 74, 72, 38, 'gold'); im.line(59, 74, 73, 38, 'brass')
    im.poly([(60, 46), (92, 46), (84, 30), (68, 30)], 'gold'); im.hline(60, 91, 46, 'lamp' if lamp_on else 'brass'); im.hline(60, 91, 45, 'lamp' if lamp_on else 'brass'); im.hline(68, 83, 30, 'lamp')
    # Стопка дел и штамп
    for k in range(5):
        im.rect(262 + k % 2, 106 - k * 5, 42, 5, 'paper' if k % 2 else 'papers'); im.hline(262, 304, 110 - k * 5, 'slate3')
    im.rect(263, 80, 40, 5, 'redl'); im.hline(263, 302, 84, 'redd')
    im.rect(112, 114, 14, 5, 'ink'); im.rect(117, 105, 4, 9, 'woodd'); im.ellipse(119, 103, 5, 4, 'redl')
    return im


def all_intro(save, scenes='Scenes'):
    def put(im, name): save(im, name, scenes)
    put(title_bg(), 'title_0')
    put(glow(), 'title-glow')
    for f in range(4):
        put(wet(f), 'title-wet-%d' % f)
    for f in range(8):
        put(board(f), 'title-board-%d' % f)
    for i, a in enumerate(((150, 3, 5, 'slate4', 1), (110, 5, 8, 'slate4', 2), (55, 8, 12, 'mist', 3))):
        put(rain_tile(*a), 'intro-rain-%d' % i)
    for f in range(2):  # брызги на асфальте
        im = Img(5, 2); im.hline(1, 3, 1, 'slate4' if f else 'mist')
        for x in ((0, 4) if f else (2,)):
            im.set(x, 0, 'mist')
        put(im, 'intro-splash-%d' % f)
    ground, rows, over, lights = city_top()
    put(ground, 'intro-city'); put(over, 'intro-over')
    for i, r in enumerate(rows):
        put(r, 'intro-row-%d' % i)
    for i, r in enumerate(lights):
        put(r, 'intro-lights-%d' % i)
    for i, (c, l) in enumerate((('redl', 'cyan'), ('fog', 'slate3'), ('gold', 'night'), ('blue', 'cyan'))):
        a = car(c, l); put(a, 'intro-car-r%d' % i); put(flipped(a, True), 'intro-car-l%d' % i)
        b = car(c, l, False); put(b, 'intro-car-d%d' % i); put(flipped(b, False), 'intro-car-u%d' % i)
    a = car('yellow', 'red', True, True); put(a, 'intro-bus-r'); put(flipped(a, True), 'intro-bus-l')
    b = car('yellow', 'red', False, True); put(b, 'intro-bus-d'); put(flipped(b, False), 'intro-bus-u')
    put(bank(), 'intro-bank'); put(bank(True), 'intro-bank-dim')
    for i, (coat, dark, um, umd, skirt, bag) in enumerate(WALKERS):
        for f in range(4):
            a = walker(coat, dark, um, umd, f, skirt, bag)
            put(a, 'intro-walk%d-%d-r' % (i, f)); put(flipped(a, True), 'intro-walk%d-%d-l' % (i, f))
    put(hall(), 'intro-hall')
    for i, p in enumerate(CROWD):
        put(person_back(1, *p), 'intro-man-%d' % i); put(person_back(1.5, *p), 'intro-big-%d' % i)
    im, arm, mon = palych()
    put(im, 'intro-palych'); put(arm, 'intro-arm'); put(mon, 'intro-monitor')
    for f in range(3):
        put(steam(f), 'intro-steam-%d' % f)
    for i, (l, s) in enumerate(((0, 0), (1, 0), (1, 1), (1, 2), (1, 3))):
        put(desk(l, s), 'intro-desk-%d' % i)
