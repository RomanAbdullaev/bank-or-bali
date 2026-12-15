"""
Вся графика BANK OR BALI? для Unity: python tools/art/make_art.py
Пишет PNG в Game/Assets/Art/Gen/. Фон стойки и иллюстрации рисуются в половинном разрешении (320×240 / 320×180)
и показываются ×2; документы, кнопки и рамки — 1:1. Суффикс _bN в имени — поля 9-slice (docs/unity.md).
Палитра — 32 цвета из pix.PAL (= docs/art/palette.hex). Рисунок детерминирован (фиксированные зёрна).
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pix import Img, PAL, rgb  # noqa: E402
from faces import face, look_random, NAMED, look_from_words  # noqa: E402
import scenes  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'Game', 'Assets', 'Art', 'Gen')


def save(img, name, sub=''):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    img.save(os.path.join(d, name + '.png'))


# ================= Фон стойки (320×240, показывается ×2) =================
def counter_bg():
    im = Img(320, 240, 'slate2')
    # Стена: панели
    for x in range(0, 320, 16):
        im.vline(x, 10, 168, 'slate1')
        im.vline(x + 1, 10, 168, 'slate3')
    im.rect(0, 0, 320, 10, 'night')
    im.hline(0, 319, 10, 'slate1')
    # Окно (стекло прозрачное — под ним слой погоды)
    im.rect(1, 11, 79, 48, 'woodd')
    im.rect(3, 13, 75, 44, 'wood')
    im.rect(5, 15, 71, 40, None)
    im.rect(39, 15, 2, 40, 'wood')
    im.hline(5, 75, 34, 'wood')
    for y in (15, 17, 19):
        im.hline(5, 75, y, 'fog' if y == 15 else 'mist')
    im.rect(0, 58, 82, 4, 'woodl'); im.hline(0, 81, 58, 'brass'); im.hline(0, 81, 61, 'woodd')
    # Кактус на подоконнике
    im.rect(6, 52, 8, 6, 'redd'); im.hline(6, 13, 52, 'red')
    im.rect(8, 44, 4, 8, 'green'); im.rect(6, 46, 2, 3, 'green'); im.rect(12, 45, 2, 3, 'green')
    for p in ((9, 45), (10, 48), (8, 50), (11, 51)):
        im.set(p[0], p[1], 'phos')
    # Пробковая доска под памятку
    im.rect(81, 11, 94, 67, 'woodd')
    im.rect(83, 13, 90, 63, 'woodl')
    rng = random.Random(7)
    for _ in range(420):
        im.set(83 + rng.randrange(90), 13 + rng.randrange(63), rng.choice(['brass', 'wood']))
    # Зал за стеклом
    im.rect(195, 11, 125, 92, 'slate1')
    for ax in (205, 247, 289):
        im.rect(ax, 26, 24, 40, 'slate3')
        im.ellipse(ax + 12, 26, 12, 9, 'slate3')
        im.rect(ax + 2, 26, 20, 38, 'slate4')
        im.ellipse(ax + 12, 26, 10, 7, 'slate4')
        im.vline(ax + 12, 18, 63, 'slate3'); im.hline(ax + 2, ax + 21, 44, 'slate3')
        im.dither_rect(ax + 3, 27, 8, 16, 'mist', 4)
    im.rect(195, 70, 125, 22, 'slate2')
    for x in range(195, 320, 10):
        im.vline(x, 70, 91, 'slate1')
    im.rect(193, 11, 3, 92, 'woodd'); im.rect(318, 11, 2, 92, 'woodd'); im.rect(193, 11, 127, 3, 'woodd')
    # Табличка «ОКНО №3» — текстом в игре; подложка
    im.rect(240, 4, 40, 9, 'woodd'); im.rect(241, 5, 38, 7, 'brass')
    # Стойка и нижняя стена зала
    im.rect(193, 92, 127, 6, 'woodl'); im.hline(193, 319, 92, 'gold'); im.hline(193, 319, 97, 'woodd')
    im.rect(193, 98, 127, 70, 'wood')
    for y in range(102, 168, 9):
        im.hline(195, 318, y, 'woodd')
    for x in range(196, 320, 31):
        im.vline(x, 98, 167, 'woodd')
    # ЭЛТ-терминал
    im.rect(1, 76, 194, 93, 'ink')
    im.rect(2, 77, 192, 91, 'papers')
    im.rect(3, 78, 190, 2, 'paper'); im.rect(3, 78, 2, 88, 'paper')
    im.rect(4, 165, 188, 2, 'brass'); im.rect(191, 79, 2, 87, 'brass')
    im.rect(7, 81, 182, 82, 'ink')
    im.rect(8, 82, 180, 80, 'night')
    for (x, y) in ((8, 82), (187, 82), (8, 161), (187, 161)):
        im.set(x, y, 'ink')
    # Стол
    im.rect(0, 168, 320, 72, 'wood')
    for y in range(172, 240, 5):
        rng2 = random.Random(y)
        x = rng2.randrange(20)
        while x < 320:
            l = rng2.randrange(10, 40)
            im.hline(x, min(319, x + l), y + rng2.randrange(2), 'woodd' if rng2.random() < .6 else 'woodl')
            x += l + rng2.randrange(6, 30)
    im.rect(0, 168, 320, 2, 'woodl'); im.hline(0, 319, 170, 'woodd')
    # Пятно света лампы
    for y in range(178, 240):
        for x in range(0, 70):
            if ((x - 26) / 44) ** 2 + ((y - 205) / 30) ** 2 <= 1 and (x + y) % 2 == 0:
                if im.get(x, y) == rgb('wood'):
                    im.set(x, y, 'woodl')
    # Лампа
    im.rect(6, 230, 24, 6, 'brass'); im.hline(6, 29, 230, 'gold'); im.hline(6, 29, 235, 'woodd')
    im.line(17, 230, 10, 200, 'brass'); im.line(18, 230, 11, 200, 'gold')
    im.line(10, 200, 22, 180, 'brass'); im.line(11, 200, 23, 180, 'gold')
    # Штемпельная подушка и штамп
    im.rect(286, 222, 30, 12, 'ink'); im.rect(288, 224, 26, 8, 'redd')
    im.rect(296, 206, 10, 12, 'red'); im.rect(294, 216, 14, 5, 'woodd'); im.ellipse(301, 205, 4, 3, 'redl')
    return im


def lamp_head(uv):
    im = Img(40, 24)
    im.poly([(4, 18), (34, 18), (26, 2), (12, 2)], 'brass')
    im.poly([(6, 17), (32, 17), (25, 4), (13, 4)], 'gold')
    im.rect(6, 17, 27, 3, 'violet' if uv else 'lamp')
    im.outline('ink')
    return im


def lamp_pool(uv):
    im = Img(70, 64)
    c = 'uv' if uv else 'lamp'
    for y in range(64):
        for x in range(70):
            if ((x - 35) / 34) ** 2 + ((y - 32) / 31) ** 2 <= 1 and (x + y) % 2 == 0:
                im.set(x, y, c)
    return im


def counter_front():
    im = Img(127, 8, 'woodl')
    im.hline(0, 126, 0, 'gold'); im.hline(0, 126, 5, 'woodd'); im.rect(0, 6, 127, 2, 'wood')
    return im


# ================= Погода (стекло окна 71×40, полуразрешение) =================
def sky(state):
    tops = [('cyan', 'fog'), ('slate4', 'mist'), ('slate3', 'slate4'), ('slate2', 'slate3'), ('slate1', 'slate2')]
    a, b = tops[state]
    im = Img(71, 40, a)
    for y in range(20, 40):
        for x in range(71):
            if (x + y) % 2 == 0 or y > 30:
                im.set(x, y, b)
    rng = random.Random(11)
    if state == 0:
        im.ellipse(56, 9, 5, 5, 'yellow'); im.ellipse(56, 9, 3, 3, 'lamp')
        im.rect(12, 8, 9, 2, 'white'); im.rect(18, 6, 2, 6, 'white'); im.set(11, 8, 'white')
    elif state == 1:
        for cx in (14, 44):
            im.ellipse(cx, 9, 7, 3, 'fog'); im.ellipse(cx + 5, 7, 5, 3, 'white')
    elif state == 2:
        im.rect(0, 4, 71, 8, 'mist')
        for bx in (20, 26, 48):
            im.set(bx, 15, 'ink'); im.set(bx - 1, 14, 'ink'); im.set(bx + 1, 14, 'ink')
    elif state >= 3:
        im.rect(0, 0, 71, 10, 'slate2' if state == 3 else 'slate1')
    # Город: два слоя
    x = 0
    while x < 71:
        w, h = rng.randrange(6, 13), rng.randrange(10, 24)
        im.rect(x, 40 - h, w, h, 'slate2' if state < 3 else 'slate1')
        x += w + rng.randrange(0, 3)
    x = 0
    while x < 71:
        w, h = rng.randrange(5, 10), rng.randrange(5, 14)
        im.rect(x, 40 - h, w, h, 'night')
        for wy in range(40 - h + 2, 39, 3):
            for wx in range(x + 1, x + w - 1, 2):
                if rng.random() < .35:
                    im.set(wx, wy, 'gold')
        x += w + rng.randrange(0, 2)
    if state == 4:
        im.line(30, 0, 26, 8, 'white'); im.line(26, 8, 31, 9, 'white'); im.line(31, 9, 27, 18, 'white')
    if state == 1:
        im.rect(8, 34, 6, 3, 'red'); im.rect(40, 35, 6, 3, 'blue')
    return im


def rain(frame, heavy):
    im = Img(71, 40)
    rng = random.Random(5)
    n = 60 if heavy else 30
    for i in range(n):
        x, y = rng.randrange(71), rng.randrange(40)
        y = (y + frame * 5) % 40
        x = (x + frame * 2) % 71
        for k in range(4):
            im.set(x - k // 3, y + k, 'mist' if heavy else 'slate4')
    return im


# ================= 9-slice и интерфейс (1:1) =================
def panel(w, h, fill, border, light=None, shade=None, b=2, cut=1):
    im = Img(w, h, fill)
    im.frame(0, 0, w, h, border, b)
    if light:
        im.hline(b, w - b - 1, b, light); im.vline(b, b, h - b - 1, light)
    if shade:
        im.hline(b, w - b - 1, h - b - 1, shade); im.vline(w - b - 1, b, h - b - 1, shade)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        for k in range(cut):
            im.set(x + (k if x == 0 else -k), y, None); im.set(x, y + (k if y == 0 else -k), None)
    return im


def ui():
    save(Img(1, 1, 'white'), 'pixel')
    save(panel(12, 12, 'paper', 'ink', 'white', 'papers', 1), 'paper_b3')
    save(panel(12, 12, 'papers', 'ink', 'paper', 'brass', 1), 'paper2_b3')
    save(panel(12, 12, 'night', 'ink', 'slate2', 'ink', 1), 'dark_b3')
    save(panel(12, 12, 'slate1', 'slate4', 'slate3', 'ink', 1), 'panel_b3')
    for n, (f, l, s) in {'green': ('green', 'phos', 'greend'), 'red': ('red', 'redl', 'redd'), 'blue': ('slate3', 'slate4', 'slate1'),
                         'amber': ('gold', 'lamp', 'brass'), 'grey': ('slate2', 'slate3', 'slate1'), 'paper': ('paper', 'white', 'papers')}.items():
        save(panel(12, 12, f, 'ink', l, s, 1), 'btn-' + n + '_b3')
    save(panel(8, 8, 'gold', 'ink', 'lamp', 'brass', 1), 'tab-on_b2')
    save(panel(8, 8, 'night', 'green', None, None, 1, 0), 'tab-off_b2')
    save(panel(8, 8, 'ink', 'greend', None, None, 1, 0), 'field_b2')
    save(panel(8, 8, 'ink', 'redl', None, None, 1, 0), 'field-need_b2')
    save(panel(16, 16, 'paper', 'ink', 'white', 'papers', 2, 2), 'bubble_b4')
    t = Img(10, 7)
    t.poly([(1, 7), (9, 7), (2, 0)], 'paper'); t.line(2, 0, 1, 6, 'ink'); t.line(2, 0, 9, 6, 'ink')
    save(t, 'bubble-tail')
    save(panel(12, 12, 'night', 'gold', None, None, 1), 'toast_b3')
    save(panel(12, 12, 'night', 'redl', None, None, 1), 'toast-bad_b3')
    for n, c in (('hl', 'yellow'), ('ok', 'phos'), ('bad', 'redl'), ('pick', 'gold')):
        im = Img(6, 6)
        im.frame(0, 0, 6, 6, c, 2)
        save(im, 'mark-' + n + '_b2')
    for n, c in (('stamp-ok', 'green'), ('stamp-no', 'red'), ('stamp-vip', 'brass')):
        im = Img(12, 12)
        im.frame(0, 0, 12, 12, c, 2); im.frame(3, 3, 6, 6, c, 1)
        save(im, n + '_b4')
    # Лупа
    lp = Img(16, 16)
    lp.ellipse(6, 6, 5, 5, 'fog'); lp.ellipse(6, 6, 3.6, 3.6, None); lp.line(10, 10, 15, 15, 'brass'); lp.line(10, 11, 14, 15, 'woodd')
    lp.ellipse(6, 6, 3.6, 3.6, 'cyan'); lp.set(5, 4, 'white'); lp.set(4, 5, 'white')
    lp.outline('ink')
    save(lp, 'loupe')
    # Памятка: бумага с кнопками-гвоздиками в углах
    m = panel(20, 20, 'paper', 'ink', 'white', 'papers', 1)
    for (x, y) in ((4, 4), (15, 4)):
        m.rect(x - 1, y - 1, 3, 3, 'red'); m.set(x - 1, y - 1, 'redl')
    save(m, 'memo_b7')
    # Рамка «Лучший сотрудник»
    fr = Img(52, 68, 'woodd')
    fr.frame(0, 0, 52, 68, 'ink'); fr.frame(2, 2, 48, 64, 'brass'); fr.rect(4, 4, 44, 50, 'night')
    fr.rect(6, 56, 40, 9, 'papers'); fr.hline(6, 45, 56, 'paper')
    save(fr, 'frame-best')
    # Шкала терпения
    save(panel(6, 4, 'ink', 'ink', None, None, 1, 0), 'bar_b1')


def signatures():
    for i in range(32):
        rng = random.Random(1000 + i)
        im = Img(44, 12)
        x, y = 2, rng.randrange(3, 9)
        pts = [(x, y)]
        while x < 40:
            x += rng.randrange(2, 6)
            y = max(1, min(10, y + rng.randrange(-4, 5)))
            pts.append((x, y))
        for a, b in zip(pts, pts[1:]):
            im.line(a[0], a[1], b[0], b[1], 'blue')
        if rng.random() < .6:
            im.line(pts[0][0], 10, pts[-1][0], 9, 'blue')
        save(im, 'sig%02d' % i)


def cards():
    for i, (c, l, t) in enumerate((('yellow', 'lamp', 'woodd'), ('white', 'paper', 'mist'), ('night', 'slate2', 'gold'), ('blue', 'cyan', 'white'))):
        im = Img(36, 22, c)
        im.hline(0, 35, 0, l); im.vline(0, 0, 21, l)
        im.rect(4, 7, 7, 6, 'gold'); im.hline(4, 10, 9, 'brass'); im.vline(7, 7, 12, 'brass')
        im.rect(22, 13, 4, 3, t); im.rect(25, 12, 4, 3, t); im.set(24, 12, t)
        im.hline(4, 18, 17, t)
        im.outline('ink')
        big = Img(38, 24); big.blit(im, 1, 1)
        save(im, 'card-%d' % i)


FLAGS = {
    'star': ('uv', 'night', 'uv', 'star'), 'kaifman': ('cyan', 'yellow', 'cyan', 'palm'), 'burl': ('woodl', 'redd', 'woodl', 'sun'),
    'offsh': ('green', 'gold', 'green', 'coin'), 'nalog': ('white', 'blue', 'white', 'cross'), 'kaifland': ('redl', 'paper', 'redl', 'leaf'),
    'velm': ('redd', 'paper', 'redd', 'star'), 'nord': ('blue', 'white', 'slate1', 'nordic'), 'alt': ('yellow', 'green', 'yellow', 'sun'),
    'mir': ('violet', 'white', 'violet', 'coin'), 'lug': ('green', 'green', 'phos', 'leaf'), 'kedr': ('greend', 'white', 'greend', 'tree'),
}


def flags():
    for fid, (a, b, c, emb) in FLAGS.items():
        im = Img(24, 16)
        im.rect(0, 0, 24, 5, a); im.rect(0, 5, 24, 6, b); im.rect(0, 11, 24, 5, c)
        if emb == 'star':
            for (x, y) in ((12, 5), (11, 7), (12, 7), (13, 7), (10, 8), (14, 8), (12, 9), (11, 10), (13, 10)):
                im.set(x, y, 'yellow')
        elif emb == 'palm':
            im.vline(12, 6, 10, 'woodd'); im.hline(9, 15, 6, 'green'); im.set(9, 7, 'green'); im.set(15, 7, 'green')
        elif emb == 'coin':
            im.ellipse(12, 8, 3, 3, 'lamp'); im.set(12, 8, 'brass')
        elif emb == 'cross':
            # Вымышленный: белое поле, синий ромб с белой точкой
            im.rect(0, 0, 24, 16, 'white'); im.poly([(12, 2), (19, 8), (12, 14), (5, 8)], 'blue'); im.rect(11, 7, 2, 2, 'white')
        elif emb == 'nordic':
            # Вымышленный: две вертикальные половины и жёлтое кольцо
            im.rect(0, 0, 12, 16, a); im.rect(12, 0, 12, 16, c); im.ellipse(12, 8, 4, 4, 'yellow'); im.ellipse(12, 8, 2, 2, b)
        elif emb == 'sun':
            im.ellipse(12, 8, 3, 3, 'redl')
        elif emb == 'leaf':
            im.ellipse(12, 8, 4, 2, 'yellow')
        elif emb == 'tree':
            im.poly([(12, 5), (8, 11), (16, 11)], 'greend'); im.vline(12, 11, 12, 'woodd')
        im.frame(0, 0, 24, 16, 'ink')
        save(im, 'flag-' + fid)


def bills():
    cols = {'USD': ('green', 'phos', 'greend'), 'EUR': ('blue', 'cyan', 'slate1'), 'GBP': ('redd', 'redl', 'woodd')}
    for cur, (a, b, c) in cols.items():
        im = Img(28, 14, a)
        im.frame(1, 1, 26, 12, b)
        im.ellipse(8, 7, 3, 3, b); im.rect(15, 4, 9, 1, b); im.rect(15, 7, 7, 1, b); im.rect(15, 10, 8, 1, c)
        im.outline('ink')
        save(im, 'bill-' + cur)
    for n, c in (('uv-ok', 'phos'), ('uv-bad', 'redl')):
        im = Img(9, 9)
        im.ellipse(4.5, 4.5, 4.5, 4.5, c); im.ellipse(4.5, 4.5, 2.5, 2.5, 'white' if n == 'uv-ok' else 'yellow')
        save(im, n)
    # Местные купюры для кассы
    notes = {10000: 'redl', 5000: 'brass', 1000: 'cyan', 500: 'violet', 100: 'phos', 50: 'fog'}
    for d, c in notes.items():
        im = Img(32, 16, c)
        im.frame(1, 1, 30, 14, 'paper')
        im.ellipse(9, 8, 4, 4, 'paper'); im.rect(8, 7, 3, 2, c)
        im.outline('ink')
        save(im, 'note-%d' % d)
    # Пачка для счётной машинки
    st = Img(34, 20)
    for k in range(4):
        st.rect(1, 12 - k * 3, 32, 7, 'brass' if k % 2 else 'gold')
    st.rect(13, 1, 6, 18, 'white')
    st.outline('ink')
    save(st, 'stack')
    # Счётная машинка
    mc = Img(60, 40, 'slate3')
    mc.rect(4, 4, 52, 12, 'ink'); mc.rect(6, 6, 48, 8, 'greend')
    mc.rect(10, 22, 40, 6, 'ink'); mc.rect(2, 34, 56, 4, 'slate1')
    for x in (8, 16, 24):
        mc.rect(x, 30, 5, 3, 'redl' if x == 8 else 'fog')
    mc.outline('ink')
    save(mc, 'machine')


MEMCARDS = [('passport', 'redd'), ('card', 'blue'), ('coin', 'gold'), ('key', 'brass')]


def memory():
    back = Img(28, 34, 'slate3')
    back.frame(2, 2, 24, 30, 'slate4')
    back.rect(9, 12, 4, 3, 'gold'); back.rect(12, 14, 4, 3, 'gold'); back.rect(15, 16, 4, 3, 'gold')
    back.outline('ink')
    save(back, 'mem-back')
    for i, (kind, c) in enumerate(MEMCARDS):
        im = Img(28, 34, 'paper')
        im.frame(2, 2, 24, 30, 'papers')
        if kind == 'passport':
            im.rect(8, 8, 12, 17, c); im.rect(11, 12, 6, 6, 'gold')
        elif kind == 'card':
            im.rect(6, 11, 16, 11, c); im.rect(8, 14, 4, 3, 'gold')
        elif kind == 'coin':
            im.ellipse(14, 17, 7, 7, c); im.ellipse(14, 17, 4, 4, 'lamp')
        else:
            im.ellipse(10, 17, 4, 4, c); im.ellipse(10, 17, 1.5, 1.5, 'paper'); im.rect(13, 16, 9, 2, c); im.rect(19, 18, 2, 3, c)
        im.outline('ink')
        save(im, 'mem-%d' % i)


def items():
    """24 предмета ячейки (docs/stoika.md), 16×16."""
    draw = []

    def it(fn):
        draw.append(fn)
        return fn

    @it
    def watch(im): im.ellipse(8, 9, 6, 6, 'gold'); im.ellipse(8, 9, 4, 4, 'paper'); im.line(8, 9, 8, 6, 'ink'); im.line(8, 9, 10, 10, 'ink'); im.rect(7, 1, 3, 2, 'gold')
    @it
    def oldpass(im): im.rect(3, 2, 10, 13, 'greend'); im.rect(5, 5, 6, 4, 'gold'); im.hline(5, 10, 11, 'papers')
    @it
    def brooch(im): im.ellipse(8, 8, 6, 5, 'gold'); im.ellipse(8, 8, 3, 3, 'blue'); im.set(7, 7, 'cyan')
    @it
    def phone(im): im.rect(4, 1, 8, 14, 'ink'); im.rect(5, 2, 6, 10, 'slate3'); im.line(5, 3, 10, 10, 'fog'); im.line(6, 9, 9, 4, 'fog')
    @it
    def disk(im): im.rect(2, 4, 12, 9, 'slate4'); im.rect(3, 5, 10, 5, 'mist'); im.ellipse(8, 7, 2, 2, 'slate3'); im.set(12, 11, 'phos')
    @it
    def top(im): im.poly([(2, 7), (14, 7), (8, 14)], 'redl'); im.rect(4, 6, 8, 2, 'yellow'); im.vline(8, 2, 6, 'woodd')
    @it
    def coin(im): im.ellipse(8, 8, 6, 6, 'gold'); im.ellipse(8, 8, 4, 4, 'lamp'); im.vline(8, 5, 11, 'brass')
    @it
    def tooth(im): im.rect(3, 9, 10, 5, 'redd'); im.ellipse(8, 7, 3, 4, 'white'); im.set(6, 10, 'white'); im.set(10, 10, 'white')
    @it
    def key(im): im.ellipse(4, 8, 3, 3, 'brass'); im.ellipse(4, 8, 1, 1, None); im.rect(7, 7, 8, 2, 'brass'); im.rect(12, 9, 2, 3, 'brass')
    @it
    def deck(im): im.rect(3, 2, 10, 13, 'white'); im.rect(5, 4, 6, 9, 'red'); im.set(8, 8, 'white'); im.line(12, 2, 10, 6, 'ink')
    @it
    def rock(im): im.ellipse(8, 9, 6, 5, 'phos'); im.ellipse(7, 8, 3, 2, 'white'); im.set(1, 4, 'phos'); im.set(14, 3, 'phos')
    @it
    def apple(im): im.rect(6, 3, 4, 10, 'paper'); im.ellipse(8, 3, 4, 2, 'red'); im.ellipse(8, 13, 4, 2, 'red'); im.vline(8, 0, 2, 'woodd')
    @it
    def ring(im): im.ellipse(8, 9, 5, 5, 'gold'); im.ellipse(8, 9, 3, 3, None); im.set(5, 6, 'redl'); im.set(11, 12, 'redl')
    @it
    def nunchaku(im): im.rect(2, 2, 3, 7, 'woodl'); im.rect(11, 7, 3, 7, 'woodl'); im.line(4, 8, 11, 9, 'mist')
    @it
    def moon(im): im.ellipse(8, 8, 6, 6, 'lamp'); im.ellipse(10, 6, 5, 5, None); im.vline(8, 0, 2, 'gold')
    @it
    def hat(im): im.rect(1, 9, 14, 2, 'wood'); im.rect(4, 4, 8, 6, 'wood'); im.hline(4, 11, 8, 'redd'); im.line(13, 11, 15, 15, 'woodd')
    @it
    def pills(im): im.rect(1, 6, 7, 4, 'red'); im.rect(8, 6, 7, 4, 'blue'); im.hline(2, 6, 7, 'redl'); im.hline(9, 13, 7, 'cyan')
    @it
    def lighter(im): im.rect(5, 5, 6, 10, 'slate4'); im.rect(5, 3, 6, 2, 'fog'); im.ellipse(8, 1, 1.5, 2, 'yellow')
    @it
    def mushroom(im): im.ellipse(8, 7, 7, 5, 'green'); im.rect(5, 9, 6, 5, 'paper'); im.set(5, 5, 'white'); im.set(10, 4, 'white'); im.set(8, 7, 'white')
    @it
    def tie(im): im.poly([(6, 1), (10, 1), (12, 13), (8, 15), (4, 13)], 'violet'); im.set(7, 5, 'yellow'); im.set(9, 9, 'phos'); im.set(6, 11, 'redl')
    @it
    def arrow(im): im.line(2, 14, 13, 3, 'woodl'); im.poly([(14, 1), (11, 3), (13, 5)], 'fog'); im.line(2, 12, 4, 14, 'red')
    @it
    def caps(im):
        for (x, y) in ((4, 5), (11, 6), (7, 11)):
            im.ellipse(x, y, 3, 3, 'redl' if x == 4 else 'fog'); im.set(x, y, 'ink')
    @it
    def notebook(im): im.rect(3, 1, 10, 14, 'ink'); im.rect(4, 2, 8, 12, 'night'); im.hline(5, 10, 5, 'white'); im.hline(5, 10, 7, 'fog')
    @it
    def ticket(im): im.rect(1, 4, 14, 8, 'gold'); im.rect(3, 6, 10, 4, 'lamp'); im.hline(4, 11, 8, 'brass')

    for i, fn in enumerate(draw):
        im = Img(16, 16)
        fn(im)
        im.outline('ink')
        save(im, 'item%02d' % i)
    assert len(draw) == 24


def props():
    # Банка «НА БАЛИ» (полуразрешение → ×2): 4 уровня денег
    for lvl in range(4):
        im = Img(18, 24)
        im.rect(2, 4, 14, 19, 'fog'); im.rect(3, 5, 12, 17, 'slate4')
        im.rect(1, 1, 16, 4, 'woodl'); im.hline(1, 16, 1, 'gold')
        for k in range(lvl * 3):
            im.rect(4 + (k * 3) % 10, 19 - (k // 4) * 3, 4, 2, 'phos' if k % 2 else 'gold')
        im.rect(3, 9, 12, 6, 'paper')
        im.vline(3, 6, 20, 'white')
        im.outline('ink')
        save(im, 'jar-%d' % lvl)
    # Кофемашина
    cm = Img(16, 20, 'slate3')
    cm.rect(2, 2, 12, 5, 'ink'); cm.rect(3, 3, 3, 2, 'phos'); cm.rect(5, 9, 6, 2, 'ink'); cm.rect(5, 13, 6, 5, 'white'); cm.rect(6, 15, 4, 2, 'wood')
    cm.outline('ink'); save(cm, 'coffee')
    # Фикус
    fk = Img(16, 24)
    fk.rect(4, 17, 8, 7, 'redd'); fk.hline(4, 11, 17, 'red')
    for (x, y, r) in ((8, 6, 4), (4, 10, 3), (12, 10, 3), (6, 14, 3), (10, 14, 3)):
        fk.ellipse(x, y, r, r - 1, 'green'); fk.set(x - 1, y - 1, 'phos')
    fk.outline('ink'); save(fk, 'ficus')
    # Сканер документов
    sc = Img(34, 10, 'slate4')
    sc.rect(2, 2, 30, 3, 'night'); sc.hline(3, 30, 3, 'phos'); sc.rect(26, 6, 3, 2, 'redl')
    sc.outline('ink'); save(sc, 'scanner')
    # Силуэт ожидающего (для «очереди за дверью»)
    sil = Img(20, 26)
    sil.ellipse(10, 7, 5, 6, 'night'); sil.ellipse(10, 24, 9, 9, 'night')
    save(sil, 'silhouette')
    # Логотип-рукопожатие
    lg = Img(24, 14)
    lg.rect(1, 5, 9, 5, 'gold'); lg.rect(14, 5, 9, 5, 'brass'); lg.rect(8, 4, 8, 6, 'lamp'); lg.hline(9, 14, 7, 'brass')
    lg.outline('ink'); save(lg, 'logo')


def all_faces():
    rng = random.Random(42)
    for g in 'mf':
        for i in range(24):
            save(face(look_random(rng, g)), '%s%02d' % (g, i), 'Faces')
    for k, v in NAMED.items():
        save(face(v), k, 'Faces')
    chars = json.load(open(os.path.join(ROOT, 'data', 'characters.json'), encoding='utf-8'))['chars']
    for ch in chars:
        if ch.get('kind') in ('Обычный', 'Пасхалка'):
            name = ch.get('name', '')
            g = guess_gender(name)
            save(face(look_from_words(ch.get('look') or {}, g, random.Random(ch['id']))), 'c_' + ch['id'], 'Faces')


def guess_gender(full):
    parts = full.split()
    for w in parts:
        w = w.lower()
        if w.endswith(('ова', 'ева', 'ина', 'ая', 'ская')):
            return 'f'
    male_a = {'никита', 'илья', 'кузьма', 'фома', 'лука', 'саша', 'миша', 'гоша', 'лёша', 'толя', 'коля', 'петя', 'вася', 'дима', 'серёжа', 'палыч'}
    for w in parts:
        w = w.lower()
        if w.endswith(('а', 'я')) and w not in male_a:
            return 'f'
    return 'm'


def check_palette():
    assert len(PAL) == 32, len(PAL)
    with open(os.path.join(ROOT, 'docs', 'art', 'palette.hex'), 'w') as f:
        f.write('\n'.join(PAL.values()) + '\n')


if __name__ == '__main__':
    check_palette()
    save(counter_bg(), 'counter-bg')
    save(counter_front(), 'counter-front')
    for uv in (0, 1):
        save(lamp_head(uv), 'lamp-head-%d' % uv)
        save(lamp_pool(uv), 'lamp-pool-%d' % uv)
    for s in range(5):
        save(sky(s), 'sky-%d' % s)
    for f in range(3):
        save(rain(f, False), 'rain-%d' % f)
        save(rain(f, True), 'rainh-%d' % f)
    ui(); signatures(); cards(); flags(); bills(); memory(); items(); props()
    all_faces()
    for name, img in scenes.all_scenes():
        save(img, name, 'Scenes')
    print('OK:', OUT)
