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


# ================= Фон стойки (320×180, показывается ×2 → 640×360) =================
# Раскладка экрана (полные пиксели 640×360) — docs/art.md «Раскладка стойки».
def counter_bg():
    im = Img(320, 180, 'slate2')
    # Стена слева: панели
    for x in range(0, 198, 14):
        im.vline(x, 0, 97, 'slate1'); im.vline(x + 1, 0, 97, 'slate3')
    # Окно (стекло прозрачное — под ним слой погоды 54×32)
    im.rect(1, 1, 60, 39, 'woodd'); im.rect(2, 2, 58, 37, 'wood')
    im.rect(4, 4, 54, 32, None)
    im.rect(30, 4, 2, 32, 'wood'); im.hline(4, 57, 19, 'wood')
    im.hline(4, 57, 4, 'woodl')
    im.rect(0, 39, 63, 3, 'woodl'); im.hline(0, 62, 39, 'gold'); im.hline(0, 62, 41, 'woodd')
    # Пробковая доска под памятку
    im.rect(3, 45, 57, 51, 'woodd'); im.rect(4, 46, 55, 49, 'woodl')
    rng = random.Random(7)
    for _ in range(300):
        im.set(4 + rng.randrange(55), 46 + rng.randrange(49), rng.choice(['brass', 'wood']))
    # ЭЛТ-монитор терминала
    im.rect(62, 1, 136, 96, 'ink')
    im.rect(63, 2, 134, 94, 'papers')
    im.hline(63, 196, 2, 'paper'); im.vline(63, 2, 95, 'paper')
    im.hline(64, 196, 95, 'brass'); im.vline(196, 3, 95, 'brass')
    im.rect(67, 6, 126, 82, 'slate1')
    im.rect(69, 8, 122, 77, 'night')
    for (x, y) in ((69, 8), (190, 8), (69, 84), (190, 84)):
        im.set(x, y, 'slate1')
    for k in range(6):
        im.set(72 + k, 10, 'slate2')
    im.set(72, 11, 'slate2'); im.set(72, 12, 'slate2')
    im.rect(116, 89, 28, 5, 'brass'); im.hline(116, 143, 89, 'gold')
    im.rect(186, 90, 3, 2, 'phos')
    for x in range(160, 182, 3):
        im.vline(x, 89, 93, 'brass')
    # Окошко кассы: зал за стеклом
    im.rect(197, 0, 123, 98, 'woodd')
    im.rect(200, 0, 120, 82, 'slate1')
    for ax in (212, 252, 292):
        im.rect(ax, 18, 22, 40, 'slate3'); im.ellipse(ax + 11, 18, 11, 8, 'slate3')
        im.rect(ax + 2, 18, 18, 38, 'slate4'); im.ellipse(ax + 11, 18, 9, 6, 'slate4')
        im.vline(ax + 11, 12, 56, 'slate3'); im.hline(ax + 2, ax + 19, 36, 'slate3')
        im.dither_rect(ax + 3, 19, 7, 15, 'mist', 4)
    im.rect(200, 60, 120, 22, 'slate2')
    for x in range(200, 320, 10):
        im.vline(x, 60, 81, 'slate1')
    im.rect(197, 0, 3, 98, 'woodd')
    # Под стойкой
    im.rect(197, 92, 123, 6, 'wood'); im.hline(197, 319, 97, 'woodd')
    # Стол
    im.rect(0, 98, 320, 82, 'wood')
    for y in range(101, 180, 5):
        rng2 = random.Random(y)
        x = rng2.randrange(20)
        while x < 320:
            l = rng2.randrange(10, 40)
            im.hline(x, min(319, x + l), y + rng2.randrange(2), 'woodd' if rng2.random() < .6 else 'woodl')
            x += l + rng2.randrange(6, 30)
    im.rect(0, 97, 320, 2, 'woodl'); im.hline(0, 319, 99, 'woodd')
    # Лампа: основание и штанга (абажур — отдельный спрайт)
    im.rect(4, 172, 20, 6, 'brass'); im.hline(4, 23, 172, 'gold'); im.hline(4, 23, 177, 'woodd')
    im.line(13, 172, 6, 140, 'brass'); im.line(14, 172, 7, 140, 'gold')
    im.line(6, 140, 14, 112, 'brass'); im.line(7, 140, 15, 112, 'gold')
    # Лоток для купюр (сюда клиент кладёт деньги)
    im.rect(258, 146, 40, 32, 'ink'); im.rect(259, 147, 38, 30, 'slate4'); im.rect(261, 149, 34, 26, 'slate2')
    im.hline(259, 296, 147, 'fog'); im.hline(261, 294, 174, 'slate1')
    return im


def lamp_head(uv):
    im = Img(26, 16)
    im.poly([(2, 12), (24, 12), (18, 1), (8, 1)], 'brass')
    im.poly([(4, 11), (22, 11), (17, 3), (9, 3)], 'gold')
    im.rect(4, 11, 19, 2, 'violet' if uv else 'lamp')
    im.outline('ink')
    return im


def lamp_pool(uv):
    im = Img(56, 52)
    c = 'uv' if uv else 'lamp'
    for y in range(52):
        for x in range(56):
            if ((x - 28) / 27) ** 2 + ((y - 26) / 25) ** 2 <= 1 and (x + y) % 2 == 0:
                im.set(x, y, c)
    return im


def counter_front():
    """Стойка окошка поверх клиента: 123×12 полупикселей → 246×24 на экране, табличка с именем — текстом."""
    im = Img(123, 12, 'woodl')
    im.hline(0, 122, 0, 'gold'); im.hline(0, 122, 3, 'woodd'); im.rect(0, 4, 123, 8, 'wood')
    for x in range(0, 123, 20):
        im.vline(x, 4, 11, 'woodd')
    # Латунная табличка-шкала терпения (игра рисует по ней полосу)
    im.rect(44, 5, 61, 6, 'brass'); im.hline(44, 104, 5, 'gold'); im.hline(44, 104, 10, 'woodd')
    im.rect(46, 7, 57, 2, 'ink')
    return im


# ================= Погода (стекло окна 54×32, полуразрешение) =================
def sky(state):
    tops = [('cyan', 'fog'), ('slate4', 'mist'), ('slate3', 'slate4'), ('slate2', 'slate3'), ('slate1', 'slate2')]
    a, b = tops[state]
    W_, H_ = 54, 32
    im = Img(W_, H_, a)
    for y in range(16, H_):
        for x in range(W_):
            if (x + y) % 2 == 0 or y > 24:
                im.set(x, y, b)
    rng = random.Random(11)
    if state == 0:
        im.ellipse(44, 7, 4, 4, 'yellow'); im.ellipse(44, 7, 2, 2, 'lamp')
    elif state == 1:
        for cx in (12, 36):
            im.ellipse(cx, 7, 6, 2, 'fog'); im.ellipse(cx + 4, 5, 4, 2, 'white')
    elif state == 2:
        im.rect(0, 3, W_, 6, 'mist')
    elif state >= 3:
        im.rect(0, 0, W_, 8, 'slate2' if state == 3 else 'slate1')
    x = 0
    while x < W_:
        w, h = rng.randrange(5, 11), rng.randrange(8, 19)
        im.rect(x, H_ - h, w, h, 'slate2' if state < 3 else 'slate1')
        x += w + rng.randrange(0, 3)
    x = 0
    while x < W_:
        w, h = rng.randrange(4, 9), rng.randrange(4, 11)
        im.rect(x, H_ - h, w, h, 'night')
        for wy in range(H_ - h + 2, H_ - 1, 3):
            for wx in range(x + 1, x + w - 1, 2):
                if rng.random() < .35:
                    im.set(wx, wy, 'gold')
        x += w + rng.randrange(0, 2)
    if state == 4:
        im.line(22, 0, 19, 6, 'white'); im.line(19, 6, 23, 7, 'white'); im.line(23, 7, 20, 14, 'white')
    return im


def rain(frame, heavy):
    im = Img(54, 32)
    rng = random.Random(5)
    n = 46 if heavy else 22
    for i in range(n):
        x, y = rng.randrange(54), rng.randrange(32)
        y = (y + frame * 8) % 32
        x = (x + frame * 2) % 54
        for k in range(4):
            im.set(x - k // 3, y + k, 'mist' if heavy else 'slate4')
    return im


# ================= Интерфейс (1:1) =================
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


def button(face_c, light, shade, pressed=False):
    """Кнопка-клавиша: 12×14, снизу «губа» 2 px; нажатая — без губы, сдвинута вниз."""
    im = Img(12, 14)
    top = 2 if pressed else 0
    im.rect(1, top, 10, 12, face_c)
    im.frame(0, top, 12, 12, 'ink')
    if not pressed:
        im.hline(1, 10, 1, light); im.vline(1, 1, 10, light)
        im.hline(1, 10, 10, shade)
        im.rect(1, 12, 10, 2, 'ink'); im.hline(1, 10, 12, shade)
    else:
        im.hline(1, 10, 3, shade)
    for (x, y) in ((0, top), (11, top), (0, top + 11), (11, top + 11)):
        im.set(x, y, None)
    return im


GL5 = {
    'B': ['1110', '1001', '1110', '1001', '1110'], 'A': ['0110', '1001', '1111', '1001', '1001'],
    'N': ['1001', '1101', '1011', '1001', '1001'], 'K': ['1001', '1010', '1100', '1010', '1001'],
    'O': ['0110', '1001', '1001', '1001', '0110'], 'R': ['1110', '1001', '1110', '1010', '1001'],
    'L': ['1000', '1000', '1000', '1000', '1111'], 'I': ['111', '010', '010', '010', '111'],
    '?': ['1110', '0001', '0110', '0000', '0100'], ' ': ['00', '00', '00', '00', '00'],
}


def big_text(text, s, c, shadow='ink'):
    w = sum((len(GL5[ch][0]) + 1) * s for ch in text) + s
    im = Img(w, 5 * s + s)
    for dx, dy, col in ((s // 2 or 1, s // 2 or 1, shadow), (0, 0, c)):
        x = 0
        for ch in text:
            g = GL5[ch]
            for gy, row in enumerate(g):
                for gx, v in enumerate(row):
                    if v == '1':
                        im.rect(x + gx * s + dx, gy * s + dy, s, s, col)
            x += (len(g[0]) + 1) * s
    return im


def docs():
    """Документы на столе 128×156 (1:1). Текст и поля кладёт игра."""
    W_, H_ = 128, 156
    # Бланк ЧестноБанка
    im = Img(W_, H_, 'paper')
    im.frame(0, 0, W_, H_, 'ink'); im.frame(2, 2, W_ - 4, H_ - 4, 'papers')
    for y in range(26, 140, 2):
        for x in range(4, W_ - 4):
            if ((x - 64) / 34) ** 2 + ((y - 84) / 24) ** 2 <= 1 and (x + y) % 4 == 0:
                im.set(x, y, 'papers')
    im.rect(3, 3, W_ - 6, 17, 'greend'); im.hline(3, W_ - 4, 20, 'gold')
    for x in range(3, W_ - 3):
        im.set(x, 22 + (1 if (x // 3) % 2 else 0), 'green')
    im.rect(6, 7, 6, 4, 'gold'); im.rect(13, 7, 6, 4, 'brass'); im.rect(10, 6, 5, 5, 'lamp')
    im.hline(8, 70, H_ - 14, 'slate3')
    im.ellipse(W_ - 20, H_ - 18, 11, 11, 'papers'); im.ellipse(W_ - 20, H_ - 18, 9, 9, 'paper')
    for a in range(0, 360, 30):
        pass
    im.set(W_ - 1, 0, None); im.set(0, 0, None); im.set(0, H_ - 1, None); im.set(W_ - 1, H_ - 1, None)
    save(im, 'doc-blank')
    # Паспорт: разворот, шапка с гербом, рамка фото, машиночитаемая зона
    im = Img(W_, H_, 'paper')
    for y in range(4, H_ - 4, 3):
        for x in range(4, W_ - 4, 6):
            im.set(x + (y % 6) // 3 * 3, y, 'papers')
    im.frame(0, 0, W_, H_, 'ink'); im.frame(1, 1, W_ - 2, H_ - 2, 'redd')
    im.rect(2, 2, W_ - 4, 15, 'redd'); im.hline(2, W_ - 3, 17, 'gold')
    im.ellipse(10, 9, 4, 4, 'gold'); im.ellipse(10, 9, 2, 2, 'redd')
    im.rect(82, 20, 42, 52, 'mist'); im.frame(81, 19, 44, 54, 'brass')
    im.rect(3, H_ - 20, W_ - 6, 17, 'papers')
    for row in (H_ - 17, H_ - 10):
        for x in range(6, W_ - 6, 5):
            im.line(x + 2, row, x, row + 2, 'slate3'); im.line(x, row + 2, x + 2, row + 4, 'slate3')
    save(im, 'doc-passport')
    # Официальная бумага (доверенность, справка, договор)
    im = Img(W_, H_, 'white')
    im.frame(0, 0, W_, H_, 'ink'); im.frame(2, 2, W_ - 4, H_ - 4, 'fog')
    im.rect(3, 3, W_ - 6, 3, 'blue'); im.rect(3, 7, W_ - 6, 1, 'blue')
    im.ellipse(W_ - 20, H_ - 18, 11, 11, 'blue'); im.ellipse(W_ - 20, H_ - 18, 9, 9, 'white'); im.ellipse(W_ - 20, H_ - 18, 5, 5, 'fog')
    save(im, 'doc-paper')
    # Чек / бирка (кошелёк, ключ)
    im = Img(W_, H_, 'white')
    im.rect(0, 0, W_, H_ - 4, 'white'); im.vline(0, 0, H_ - 5, 'ink'); im.vline(W_ - 1, 0, H_ - 5, 'ink'); im.hline(0, W_ - 1, 0, 'ink')
    for x in range(0, W_, 6):
        im.line(x, H_ - 5, x + 3, H_ - 1, 'ink'); im.line(x + 3, H_ - 1, x + 6, H_ - 5, 'ink')
        for yy in range(H_ - 4, H_):
            for xx in range(x, x + 6):
                d = abs(xx - (x + 3))
                if yy - (H_ - 5) > 4 - d:
                    im.set(xx, yy, None)
    im.rect(2, 2, W_ - 4, 12, 'slate3')
    for y in range(20, H_ - 10, 4):
        im.set(4, y, 'fog')
    save(im, 'doc-receipt')
    # Поле бланка, отметки
    b = Img(6, 6, 'white'); b.frame(0, 0, 6, 6, 'brass'); save(b, 'box_b2')
    b = Img(6, 6, 'white'); b.frame(0, 0, 6, 6, 'redl'); save(b, 'box-need_b2')


def ui():
    save(Img(1, 1, 'white'), 'pixel')
    save(panel(12, 12, 'paper', 'ink', 'white', 'papers', 1), 'paper_b3')
    save(panel(12, 12, 'night', 'ink', 'slate2', 'ink', 1), 'dark_b3')
    save(panel(12, 12, 'slate1', 'slate4', 'slate3', 'ink', 1), 'panel_b3')
    # Плашка диалога: тёмная, двойная рамка, заклёпки
    d = Img(16, 16, 'night'); d.frame(0, 0, 16, 16, 'ink'); d.frame(1, 1, 14, 14, 'gold'); d.frame(2, 2, 12, 12, 'brass')
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)):
        d.set(x, y, 'lamp')
    save(d, 'dlg_b4')
    t = Img(10, 10, 'gold'); t.frame(0, 0, 10, 10, 'ink'); t.hline(1, 8, 1, 'lamp'); t.hline(1, 8, 8, 'brass'); save(t, 'tag_b3')
    for n, (f, l, s) in {'green': ('green', 'phos', 'greend'), 'red': ('red', 'redl', 'redd'), 'blue': ('slate3', 'slate4', 'slate1'),
                         'amber': ('gold', 'lamp', 'brass'), 'grey': ('slate2', 'slate3', 'slate1'), 'paper': ('paper', 'white', 'papers')}.items():
        save(button(f, l, s), 'btn-' + n + '_b4')
        save(button(f, l, s, True), 'btn-' + n + '-p_b4')
    # Вкладки терминала с иконками услуг
    save(panel(8, 8, 'phos', 'ink', None, None, 1, 0), 'tab-on_b2')
    save(panel(8, 8, 'night', 'greend', None, None, 1, 0), 'tab-off_b2')
    icons = {
        'card': lambda im: (im.rect(1, 2, 10, 7, 'c'), im.hline(1, 10, 4, 'b'), im.rect(2, 6, 3, 1, 'b')),
        'exchange': lambda im: (im.hline(1, 9, 3, 'c'), im.line(7, 1, 9, 3, 'c'), im.line(7, 5, 9, 3, 'c'), im.hline(2, 10, 7, 'c'), im.line(2, 7, 4, 5, 'c'), im.line(2, 7, 4, 9, 'c')),
        'transfer': lambda im: (im.line(1, 8, 10, 2, 'c'), im.line(10, 2, 7, 2, 'c'), im.line(10, 2, 10, 5, 'c'), im.line(3, 3, 6, 6, 'c')),
        'close': lambda im: (im.rect(2, 1, 8, 9, 'c'), im.rect(3, 2, 6, 7, 'b'), im.line(4, 3, 7, 7, 'c'), im.line(7, 3, 4, 7, 'c')),
        'deposit': lambda im: (im.ellipse(6, 5, 4, 4, 'c'), im.ellipse(6, 5, 2, 2, 'b'), im.vline(6, 3, 7, 'c')),
        'crypto': lambda im: (im.rect(2, 1, 8, 9, 'c'), im.rect(3, 2, 6, 7, 'b'), im.rect(4, 3, 4, 2, 'c'), im.rect(4, 6, 4, 2, 'c')),
        'safe': lambda im: (im.ellipse(3, 5, 2, 2, 'c'), im.hline(5, 10, 5, 'c'), im.vline(8, 5, 7, 'c'), im.vline(10, 5, 7, 'c')),
    }
    for name, fn in icons.items():
        for state, (c, b) in (('on', ('ink', 'phos')), ('off', ('phos', 'night'))):
            im = Img(12, 10)
            class P:  # подмена цветов-заглушек
                pass
            fn(_Swap(im, {'c': c, 'b': b}))
            save(im, 'ico-%s-%s' % (name, state))
    save(panel(8, 8, 'ink', 'greend', None, None, 1, 0), 'field_b2')
    save(panel(8, 8, 'ink', 'redl', None, None, 1, 0), 'field-need_b2')
    # Облачко реплики: хвост вниз
    save(panel(16, 16, 'paper', 'ink', 'white', 'papers', 2, 2), 'bubble_b4')
    tl = Img(12, 8)
    tl.poly([(1, 0), (10, 0), (3, 7)], 'paper'); tl.line(1, 0, 3, 7, 'ink'); tl.line(10, 0, 3, 7, 'ink'); tl.line(1, 0, 1, 1, 'ink')
    save(tl, 'bubble-tail')
    for n, c in (('hl', 'yellow'), ('ok', 'phos'), ('bad', 'redl'), ('pick', 'gold')):
        im = Img(6, 6)
        im.frame(0, 0, 6, 6, c, 2)
        save(im, 'mark-' + n + '_b2')
    # Оттиски штампа 56×22 (с «непропечаткой») и сам штамп
    for n, c in (('ok', 'green'), ('no', 'red'), ('vip', 'brass')):
        im = Img(68, 22)
        im.frame(0, 0, 68, 22, c, 2); im.frame(3, 3, 62, 16, c, 1)
        rng = random.Random(n)
        for _ in range(44):
            im.set(rng.randrange(68), rng.randrange(22), None)
        save(im, 'imprint-' + n)
    st = Img(24, 34)
    st.ellipse(12, 6, 6, 6, 'redl'); st.ellipse(12, 6, 4, 4, 'red'); st.rect(10, 10, 4, 12, 'woodd')
    st.rect(3, 22, 18, 6, 'woodl'); st.hline(3, 20, 22, 'gold'); st.rect(4, 28, 16, 5, 'ink')
    st.outline('ink')
    save(st, 'stamp')
    # Лупа
    lp = Img(16, 16)
    lp.ellipse(6, 6, 5, 5, 'fog'); lp.ellipse(6, 6, 3.6, 3.6, 'cyan'); lp.line(10, 10, 15, 15, 'brass'); lp.line(10, 11, 14, 15, 'woodd')
    lp.set(5, 4, 'white'); lp.set(4, 5, 'white')
    lp.outline('ink')
    save(lp, 'loupe')
    # Памятка: жёлтый листок с кнопкой
    m = panel(16, 16, 'lamp', 'ink', 'white', 'gold', 1)
    m.rect(7, 1, 3, 3, 'red'); m.set(7, 1, 'redl')
    save(m, 'note_b5')
    # Лист итогов: бумага с полями
    sh = panel(24, 24, 'paper', 'ink', 'white', 'papers', 1)
    sh.vline(6, 2, 21, 'redl')
    save(sh, 'sheet_b8')
    # Кнопка вызова клиента 120×24: металлическая плашка, красная кнопка, табло
    for state in ('up', 'p', 'off'):
        im = Img(120, 26)
        top = 2 if state == 'p' else 0
        im.rect(0, top, 120, 24, 'slate4'); im.frame(0, top, 120, 24, 'ink')
        im.hline(1, 118, top + 1, 'fog'); im.hline(1, 118, top + 22, 'slate2')
        btn = {'up': 'red', 'p': 'redd', 'off': 'slate3'}[state]
        im.ellipse(10, top + 12, 6, 6, 'ink'); im.ellipse(10, top + 12, 5, 5, btn)
        if state == 'up':
            im.ellipse(9, top + 10, 2, 1.5, 'redl')
            im.rect(0, 24, 120, 2, 'ink')
        im.rect(19, top + 3, 99, 18, 'night'); im.frame(19, top + 3, 99, 18, 'slate2')
        save(im, 'call-' + state)
    # Иконка меню
    for state in ('up', 'p'):
        im = button('slate3', 'slate4', 'slate1', state == 'p')
        big = Img(16, 18); big.blit(im.scale(1), 2, 2)
        y0 = 4 if state == 'p' else 2
        for k in range(3):
            big.hline(5, 10, y0 + 3 + k * 3, 'paper')
        save(big, 'menu-' + state)
    # Растворение для переходов (тайл 4×4)
    for lvl in (1, 2, 3):
        im = Img(4, 4)
        pat = {1: [(0, 0), (2, 2)], 2: [(0, 0), (2, 2), (2, 0), (0, 2)], 3: [(x, y) for x in range(4) for y in range(4) if (x + y) % 2 == 0 or (x, y) == (1, 3)]}[lvl]
        for (x, y) in pat:
            im.set(x, y, 'ink')
        save(im, 'dither-%d' % lvl)
    # Логотип для титула
    save(big_text('BANK OR BALI?', 4, 'gold'), 'logo-title')
    # Монетка для «+N»
    c = Img(8, 8); c.ellipse(4, 4, 3.5, 3.5, 'gold'); c.ellipse(4, 4, 2, 2, 'lamp'); c.outline('ink'); save(c, 'coin')
    save(panel(6, 4, 'ink', 'ink', None, None, 1, 0), 'bar_b1')


class _Swap:
    """Рисует на Img, подменяя имена-заглушки цветов ('c', 'b') настоящими."""
    def __init__(self, im, m):
        self.im, self.m = im, m

    def __getattr__(self, name):
        f = getattr(self.im, name)

        def call(*a, **k):
            a = [self.m.get(x, x) if isinstance(x, str) else x for x in a]
            return f(*a, **k)
        return call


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
    st = Img(30, 16)
    for k in range(3):
        st.rect(1, 9 - k * 3, 28, 6, 'brass' if k % 2 else 'gold')
    st.rect(12, 1, 6, 14, 'white')
    st.outline('ink')
    save(st, 'stack')
    # Счётная машинка
    mc = Img(48, 32, 'slate3')
    mc.rect(3, 3, 42, 10, 'ink'); mc.rect(4, 4, 40, 8, 'greend')
    mc.rect(8, 17, 32, 5, 'ink'); mc.rect(2, 27, 44, 3, 'slate1')
    for x in (6, 13, 20):
        mc.rect(x, 23, 5, 3, 'redl' if x == 6 else 'fog')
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
    # Кошелёк (учебная неделя, полуразрешение → ×2)
    w = Img(18, 14)
    w.rect(1, 3, 16, 10, 'wood'); w.rect(1, 3, 16, 3, 'woodl'); w.rect(12, 6, 5, 4, 'woodd'); w.set(14, 8, 'gold')
    w.rect(3, 1, 10, 3, 'phos'); w.outline('ink')
    save(w, 'wallet')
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


def face3(lk, name):
    """Лицо и два кадра анимации: _t — говорит (рот открыт), _b — моргает."""
    save(face(lk), name, 'Faces')
    save(face(dict(lk, talk=True)), name + '_t', 'Faces')
    save(face(dict(lk, blink=True)), name + '_b', 'Faces')


def all_faces():
    rng = random.Random(42)
    for g in 'mf':
        for i in range(24):
            face3(look_random(rng, g), '%s%02d' % (g, i))
    for k, v in NAMED.items():
        face3(v, k)
    chars = json.load(open(os.path.join(ROOT, 'data', 'characters.json'), encoding='utf-8'))['chars']
    for ch in chars:
        if ch.get('kind') in ('Обычный', 'Пасхалка'):
            name = ch.get('name', '')
            g = guess_gender(name)
            face3(look_from_words(ch.get('look') or {}, g, random.Random(ch['id'])), 'c_' + ch['id'])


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
    ui(); docs(); signatures(); cards(); flags(); bills(); memory(); items(); props()
    all_faces()
    for f in range(4):
        scenes.FRAME = f
        for name, img in scenes.all_scenes():
            save(img, '%s_%d' % (name, f), 'Scenes')
    print('OK:', OUT)
