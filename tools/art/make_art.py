"""
Вся графика BANK OR BALI? для Unity: python tools/art/make_art.py
Пишет PNG в Game/Assets/Art/Gen/. Фон стойки и иллюстрации рисуются в половинном разрешении (320×240 / 320×180)
и показываются ×2; документы, кнопки и рамки — 1:1. Суффикс _bN в имени — поля 9-slice (docs/unity.md).
Палитра — 32 цвета из pix.PAL (= docs/art/palette.hex). Рисунок детерминирован (фиксированные зёрна).
"""
import json
import multiprocessing
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pix import Img, PAL, rgb, load_png, shrink  # noqa: E402
from faces import face, look_random, NAMED, look_from_words  # noqa: E402
from portraits import portrait  # noqa: E402
import chars  # noqa: E402
import lang  # noqa: E402
import traits  # noqa: E402
import scenes  # noqa: E402
import intro  # noqa: E402
import lunch  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'Game', 'Assets', 'Art', 'Gen')


def save(img, name, sub=''):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    if not lang.EN:
        img.save(os.path.join(d, name + '.png'))
        return
    ru, en = os.path.join(d, name + '.png'), os.path.join(d, name + '-en.png')
    if os.path.exists(ru) and load_png(ru).px != [rgb(p) if p is not None else None for p in img.px]:
        img.save(en)
    else:
        for q in (en, en + '.meta'):
            if os.path.exists(q):
                os.remove(q)


# ================= Фон стойки (320×180, показывается ×2 → 640×360) =================
# Раскладка экрана (полные пиксели 640×360) — docs/art.md «Раскладка стойки».
def counter_bg():
    im = Img(320, 180, 'slate2')
    # Стена слева: панели
    for x in range(0, 198, 14):
        im.vline(x, 0, 97, 'slate1'); im.vline(x + 1, 0, 97, 'slate3')
    # Пробковая доска во всю левую колонку — под памятку дня (листок кладёт игра, его высота — по тексту)
    im.rect(1, 1, 60, 95, 'woodd'); im.rect(2, 2, 58, 93, 'woodl')
    im.hline(2, 59, 2, 'brass'); im.vline(2, 2, 94, 'brass')
    rng = random.Random(7)
    for _ in range(700):
        im.set(3 + rng.randrange(56), 3 + rng.randrange(91), rng.choice(['brass', 'wood', 'wood']))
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
    # Арочные окна зала: стекло прозрачное — под ним слой погоды (sky-N 120×60 за всем залом)
    for ax in (212, 252, 292):
        im.rect(ax, 18, 22, 40, 'slate3'); im.ellipse(ax + 11, 18, 11, 8, 'slate3')
        im.rect(ax + 2, 18, 18, 38, None); im.ellipse(ax + 11, 18, 9, 6, None)
        im.vline(ax + 11, 12, 56, 'slate3'); im.hline(ax + 2, ax + 19, 36, 'slate3')
        im.hline(ax, ax + 21, 57, 'slate4'); im.hline(ax - 1, ax + 22, 58, 'fog')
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
    im.rect(58, 146, 40, 32, 'ink'); im.rect(59, 147, 38, 30, 'slate4'); im.rect(61, 149, 34, 26, 'slate2')
    im.hline(59, 96, 147, 'fog'); im.hline(61, 94, 174, 'slate1')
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
    return im


# ================= Погода (стекло окна 54×32, полуразрешение) =================
def sky(state):
    tops = [('cyan', 'fog'), ('slate4', 'mist'), ('slate3', 'slate4'), ('slate2', 'slate3'), ('slate1', 'slate2')]
    a, b = tops[state]
    W_, H_ = 120, 60
    im = Img(W_, H_, a)
    for y in range(30, H_):
        for x in range(W_):
            if (x + y) % 2 == 0 or y > 24:
                im.set(x, y, b)
    rng = random.Random(11)
    if state == 0:
        im.ellipse(103, 22, 5, 5, 'yellow'); im.ellipse(103, 22, 3, 3, 'lamp')
    elif state == 1:
        for cx in (20, 60, 100):
            im.ellipse(cx, 20, 7, 2, 'fog'); im.ellipse(cx + 4, 18, 4, 2, 'white')
    elif state == 2:
        im.rect(0, 16, W_, 8, 'mist')
    elif state >= 3:
        im.rect(0, 0, W_, 24, 'slate2' if state == 3 else 'slate1')
    x = 0
    while x < W_:
        w, h = rng.randrange(6, 14), rng.randrange(14, 30)
        im.rect(x, H_ - h, w, h, 'slate2' if state < 3 else 'slate1')
        x += w + rng.randrange(0, 3)
    x = 0
    while x < W_:
        w, h = rng.randrange(5, 11), rng.randrange(8, 20)
        im.rect(x, H_ - h, w, h, 'night')
        for wy in range(H_ - h + 2, H_ - 1, 3):
            for wx in range(x + 1, x + w - 1, 2):
                if rng.random() < .35:
                    im.set(wx, wy, 'gold')
        x += w + rng.randrange(0, 2)
    if state == 4:
        im.line(64, 10, 61, 18, 'white'); im.line(61, 18, 65, 19, 'white'); im.line(65, 19, 62, 28, 'white')
    return im


def rain(frame, heavy):
    im = Img(120, 60)
    rng = random.Random(5)
    n = 150 if heavy else 70
    for i in range(n):
        x, y = rng.randrange(120), rng.randrange(60)
        y = (y + frame * 14) % 60
        x = (x + frame * 2) % 120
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
    # Монитор терминала (титул): корпус как у стойки, тёмный экран
    d = Img(24, 24, 'papers'); d.frame(0, 0, 24, 24, 'ink'); d.hline(1, 22, 1, 'paper'); d.vline(1, 1, 22, 'paper'); d.hline(2, 22, 22, 'brass'); d.vline(22, 2, 22, 'brass')
    d.rect(8, 8, 8, 8, 'night'); d.frame(7, 7, 10, 10, 'ink'); save(d, 'crt_b8')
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


# Флаги 24×16 — как в прототипе (index.html, drawFlag): настоящие страны и вымышленные из стоп-листа.
# Цвета прототипа приведены к палитре игры.
FLAGS = {
    'fr': ('v', 'blue', 'white', 'red'), 'de': ('h', 'ink', 'red', 'yellow'), 'it': ('v', 'green', 'white', 'red'),
    'es': ('h3', 'red', 'yellow', 'red'), 'pt': ('v2', 'greend', 'red'), 'lv': ('h3', 'redd', 'white', 'redd'),
    'eg': ('h', 'red', 'white', 'ink'), 'tj': ('h3', 'red', 'white', 'green'), 'in': ('h', 'gold', 'white', 'green', 'dot'),
    'mx': ('v', 'green', 'white', 'red'), 'ar': ('h', 'cyan', 'white', 'cyan'), 'jp': ('disc', 'white', 'red'),
    'cn': ('star', 'red', 'yellow'), 'tr': ('moon', 'red', 'white'), 'kg': ('sun', 'red', 'yellow'), 'kz': ('sun', 'cyan', 'yellow'),
    'ge': ('cross', 'white', 'red'), 'gb': ('uk', 'blue', 'white', 'red'), 'au': ('au', 'blue', 'white', 'red'),
    'us': ('us', 'red', 'white', 'blue'), 'ca': ('ca', 'red', 'white'), 'br': ('br', 'green', 'yellow', 'blue'),
    'ae': ('ae', 'green', 'white', 'ink', 'red'), 'kr': ('kr', 'white', 'red', 'blue'), 'cz': ('cz', 'white', 'red', 'blue'),
    # Вымышленные
    'star': ('star', 'ink', 'yellow'), 'kaifman': ('h3', 'cyan', 'yellow', 'cyan'), 'burl': ('v', 'woodl', 'yellow', 'woodl'),
    'offsh': ('disc', 'green', 'yellow'), 'nalog': ('cross', 'yellow', 'greend'), 'kaifland': ('sun', 'redl', 'white'),
}


def flag(spec):
    im = Img(24, 16)
    W_, H_ = 24, 16
    t, a = spec[0], spec[1]
    b = spec[2] if len(spec) > 2 else None
    c = spec[3] if len(spec) > 3 else None
    d = spec[4] if len(spec) > 4 else None

    def P(col, x, y, w=1, h=1):
        im.rect(int(x), int(y), int(w), int(h), col)
    if t == 'v':
        P(a, 0, 0, 8, H_); P(b, 8, 0, 8, H_); P(c, 16, 0, 8, H_)
    elif t == 'v2':
        P(a, 0, 0, 10, H_); P(b, 10, 0, 14, H_); P('yellow', 8, 6, 4, 4)
    elif t == 'h':
        P(a, 0, 0, W_, 6); P(b, 0, 5, W_, 6); P(c, 0, 11, W_, 5)
        if d == 'dot':
            P('blue', 11, 7, 2, 2)
    elif t == 'h3':
        P(a, 0, 0, W_, 4); P(b, 0, 4, W_, 8); P(c, 0, 12, W_, 4)
    elif t == 'disc':
        P(a, 0, 0, W_, H_); P(b, 9, 5, 6, 6); P(b, 10, 4, 4, 8); P(b, 8, 6, 8, 4)
    elif t == 'star':
        P(a, 0, 0, W_, H_); P(b, 3, 3, 3, 3); P(b, 4, 2, 1, 5); P(b, 2, 4, 5, 1); P(b, 8, 2); P(b, 9, 4); P(b, 9, 7); P(b, 8, 9)
    elif t == 'moon':
        P(a, 0, 0, W_, H_)

        def disc(cx, cy, r, col):
            for y in range(-r, r + 1):
                hw = round((r * r - y * y) ** 0.5)
                P(col, cx - hw, cy + y, hw * 2, 1)
        disc(9, 8, 5, b); disc(11, 8, 4, a); P(b, 15, 7, 3, 2); P(b, 16, 6, 1, 4)
    elif t == 'sun':
        P(a, 0, 0, W_, H_); P(b, 9, 5, 6, 6); P(b, 11, 3, 2, 10); P(b, 7, 7, 10, 2)
        if a == 'cyan':
            P(b, 1, 1, 1, 14)
    elif t == 'cross':
        P(a, 0, 0, W_, H_); P(b, 10, 0, 4, H_); P(b, 0, 6, W_, 4)
        for (x, y) in ((4, 3), (18, 3), (4, 12), (18, 12)):
            P(b, x - 1, y, 3, 1); P(b, x, y - 1, 1, 3)
    elif t in ('uk', 'au'):
        cw, ch = (12, 8) if t == 'au' else (W_, H_)
        P(a, 0, 0, W_, H_)
        for i in range(cw):
            y = round(i * ch / cw)
            P(b, i, y, 1, 2); P(b, i, ch - 1 - y, 1, 2); P(c, i, y, 1, 1); P(c, i, ch - 1 - y, 1, 1)
        P(b, cw // 2 - 2, 0, 4, ch); P(b, 0, ch // 2 - 2, cw, 4); P(c, cw // 2 - 1, 0, 2, ch); P(c, 0, ch // 2 - 1, cw, 2)
        if t == 'au':
            P(b, 5, 11, 2, 2); P(b, 18, 3); P(b, 20, 7); P(b, 17, 10); P(b, 19, 13)
    elif t == 'us':
        for i in range(8):
            P(b if i % 2 else a, 0, i * 2, W_, 2)
        P(c, 0, 0, 10, 8)
        for y in range(1, 8, 2):
            for x in range(1, 10, 2):
                P(b, x, y)
    elif t == 'ca':
        P(a, 0, 0, 6, H_); P(b, 6, 0, 12, H_); P(a, 18, 0, 6, H_); P(a, 10, 4, 4, 7); P(a, 8, 6, 8, 3); P(a, 11, 11, 2, 2)
    elif t == 'br':
        P(a, 0, 0, W_, H_)
        for y in range(1, 15):
            hw = round(10 - abs(y - 7.5) * 1.35)
            P(b, 12 - hw, y, hw * 2, 1)
        P(c, 9, 5, 6, 6); P(c, 8, 6, 8, 4); P('white', 8, 8, 8, 1)
    elif t == 'ae':
        P(a, 6, 0, 18, 5); P(b, 6, 5, 18, 6); P(c, 6, 11, 18, 5); P(d, 0, 0, 6, H_)
    elif t == 'kr':
        P(a, 0, 0, W_, H_); P(b, 9, 4, 6, 4); P(c, 9, 8, 6, 4)
        for (x, y) in ((2, 2), (19, 2), (2, 13), (19, 13)):
            P('ink', x, y, 3, 1)
    elif t == 'cz':
        P(a, 0, 0, W_, 8); P(b, 0, 8, W_, 8)
        for x in range(12):
            m = round(x * 8 / 12)
            P(c, x, m, 1, H_ - 2 * m)
    im.frame(0, 0, 24, 16, 'ink')
    return im


def flags():
    for fid, spec in FLAGS.items():
        save(flag(spec), 'flag-' + fid)


# Мелкие буквы 4×5 для надписей на предметах («НА БАЛИ» на банке)
TINY = {'К': ('101', '110', '100', '110', '101'), 
    'Н': ['1001', '1001', '1111', '1001', '1001'], 'А': ['0110', '1001', '1111', '1001', '1001'], 'Б': ['1111', '1000', '1110', '1001', '1110'],
    'Л': ['0111', '0101', '0101', '0101', '1101'], 'И': ['1001', '1011', '1101', '1001', '1001'], ' ': ['00', '00', '00', '00', '00'],
}

TINY.update(lang.ROWS)


def tiny_text(im, text, x, y, c):
    for ch in lang.tr(text):
        g = TINY[ch]
        for gy, row in enumerate(g):
            for gx, v in enumerate(row):
                if v == '1':
                    im.set(x + gx, y + gy, c)
        x += len(g[0]) + 1


def cursors():
    """Курсоры 1:1 (рисуются игрой поверх всего): стрелка, рука над кликабельным, кулак при перетаскивании."""
    a = Img(12, 16)
    pts = [(0, 0), (0, 12), (3, 9), (5, 14), (7, 13), (5, 8), (9, 8)]
    a.poly(pts, 'white'); a.set(1, 2, 'fog'); a.set(1, 3, 'fog')
    a.outline('ink')
    save(a, 'cursor')
    h = Img(16, 16)
    h.rect(5, 1, 3, 8, 'white')                      # указательный палец
    h.rect(8, 5, 2, 5, 'white'); h.rect(10, 6, 2, 5, 'white'); h.rect(12, 7, 2, 5, 'white')
    h.rect(3, 9, 11, 5, 'white'); h.rect(2, 8, 3, 3, 'white'); h.rect(4, 13, 9, 2, 'white')
    h.vline(8, 6, 9, 'fog'); h.vline(10, 7, 10, 'fog'); h.vline(12, 8, 11, 'fog')
    h.outline('ink')
    save(h, 'cursor-hand')
    g = Img(16, 16)
    g.rect(3, 4, 11, 4, 'white'); g.rect(2, 7, 13, 6, 'white'); g.rect(4, 13, 9, 2, 'white')
    for x in (5, 8, 11):
        g.vline(x, 4, 6, 'fog')
    g.outline('ink')
    save(g, 'cursor-grab')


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
    # Банка «НА БАЛИ» на столе (1:1): 0 — пусто, 1 — любые деньги, 6 — хватает на путёвку; бумажная наклейка с надписью
    for lvl in range(7):
        im = Img(32, 46)
        im.rect(3, 7, 26, 38, 'fog'); im.rect(5, 9, 22, 34, 'slate4'); im.rect(6, 10, 20, 32, 'slate3')
        im.rect(1, 1, 30, 7, 'woodl'); im.hline(1, 30, 1, 'gold'); im.hline(1, 30, 7, 'wood')
        for k in range(lvl * 5):
            x, y = 6 + (k % 3) * 7, 38 - (k // 3) * 3
            im.rect(x, y, 6, 3, 'phos' if k % 2 else 'gold'); im.hline(x, x + 5, y, 'lamp' if k % 2 == 0 else 'white')
        im.rect(5, 13, 22, 15, 'paper'); im.hline(5, 26, 27, 'papers')
        tiny_text(im, 'НА', 11, 15, 'red'); tiny_text(im, 'БАЛИ', 7, 21, 'red')
        im.vline(4, 9, 40, 'white'); im.vline(5, 30, 38, 'white')
        im.outline('ink')
        save(im, 'jar-%d' % lvl)
    # Кошелёк (учебная неделя, полуразрешение → ×2)
    w = Img(18, 14)
    w.rect(1, 3, 16, 10, 'wood'); w.rect(1, 3, 16, 3, 'woodl'); w.rect(12, 6, 5, 4, 'woodd'); w.set(14, 8, 'gold')
    w.rect(3, 1, 10, 3, 'phos'); w.outline('ink')
    save(w, 'wallet')
    w0 = Img(18, 14)  # пустой: купюра не торчит
    w0.rect(1, 3, 16, 10, 'wood'); w0.rect(1, 3, 16, 3, 'woodl'); w0.rect(12, 6, 5, 4, 'woodd'); w0.set(14, 8, 'gold')
    w0.outline('ink')
    save(w0, 'wallet-0')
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
    desk_items()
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


def dawn():
    """Переход на новый день: Серогорск, луна заходит, солнце встаёт. Небо — 6 состояний, город — ночь и утро (320×180, ×2)."""
    skies = [('ink', 'night', 'slate1'), ('night', 'slate1', 'slate2'), ('slate1', 'slate2', 'violet'),
             ('slate2', 'slate4', 'redl'), ('slate3', 'mist', 'gold'), ('slate4', 'fog', 'lamp')]
    for i, cols in enumerate(skies):
        im = Img(320, 180, cols[0])
        for k in (1, 2):
            y = k * 50
            im.rect(0, y, 320, 180 - y, cols[k]); im.dither_rect(0, y - 12, 320, 12, cols[k], 2); im.dither_rect(0, y - 24, 320, 12, cols[k], 4)
        if i < 3:
            rng = random.Random(5)
            for _ in range((60, 40, 14)[i]):
                im.set(rng.randrange(320), rng.randrange(90), 'fog' if rng.random() < .3 else 'slate4')
        save(im, 'dawn-sky-%d' % i, 'Scenes')
    for day in (0, 1):
        im = Img(320, 180)
        rng = random.Random(11)
        far, near, lit = ('slate1', 'ink', .35) if not day else ('slate3', 'slate1', .06)
        x = 0
        while x < 320:
            w, h = rng.randrange(14, 30), rng.randrange(20, 52)
            im.rect(x, 140 - h, w, h + 40, far); x += w
        # Трубы завода
        for cx in (36, 52):
            im.rect(cx, 66, 7, 80, far); im.rect(cx, 70, 7, 3, 'redd')
        x = 0
        while x < 320:
            w, h = rng.randrange(20, 38), rng.randrange(22, 58)
            if 128 < x + w and x < 196:
                x += w; continue
            im.rect(x, 162 - h, w, h + 20, near); im.hline(x, x + w - 1, 162 - h, 'slate2')
            for wy in range(162 - h + 5, 158, 7):
                for wx in range(x + 4, x + w - 5, 6):
                    on = rng.random() < lit
                    im.rect(wx, wy, 3, 4, 'gold' if on else ('night' if not day else 'slate2'))
            x += w
        # ЧЕСТНОБАНК посередине
        im.rect(126, 96, 72, 84, 'slate2' if day else 'night'); im.rect(122, 92, 80, 5, 'slate4' if day else 'slate2')
        im.rect(132, 101, 60, 11, 'ink'); tiny_text(im, 'БАНК', 154, 104, 'phos')
        for cx in range(132, 192, 14):
            im.rect(cx, 118, 5, 50, 'slate4' if day else 'slate1')
        im.rect(0, 168, 320, 12, 'ink'); im.hline(0, 319, 168, 'slate2')
        for lx in range(10, 320, 60):
            im.vline(lx, 150, 168, 'slate3'); im.rect(lx - 1, 148, 4, 3, 'slate4' if day else 'lamp')
        save(im, 'dawn-city-%d' % day, 'Scenes')
    m = Img(30, 30); m.ellipse(15, 15, 12, 12, 'paper'); m.ellipse(11, 12, 3, 2, 'papers'); m.ellipse(18, 18, 2, 2, 'papers'); m.ellipse(17, 9, 1, 1, 'papers')
    save(m, 'dawn-moon', 'Scenes')
    s = Img(48, 48); s.ellipse(24, 24, 21, 21, 'gold'); s.ellipse(24, 24, 17, 17, 'lamp')
    save(s, 'dawn-sun', 'Scenes')


def small_of(big):
    """Копия 40×48 портрета 128×128 — для фото в паспорте, окна диалога и выбора лица героя."""
    top = min(y for y in range(big.h) for x in range(big.w) if big.get(x, y) is not None)
    return shrink(big, (14, max(0, min(top - 2, big.h - 120)), 100, 120), 40, 48)


def face3(lk, name):
    """Портрет 128×128 в манере дизайнера (big_<лицо>) с кадрами _t — говорит, _b — моргает, _s — силуэт;
    и копии 40×48 под прежним именем. Порядок: рисунок дизайнера (tools/art/hand/faces,
    его делает hand_art()) → tools/art/chars/<лицо>.py → прежний portrait()."""
    if os.path.exists(os.path.join(HAND, 'faces', name + '.png')):
        return
    for suf, extra in (('', {}), ('_t', {'talk': True}), ('_b', {'blink': True})):
        big = chars.draw(name, **extra) if chars.has(name) else portrait(dict(lk, **extra))
        save(big, 'big_' + name + suf, 'Faces')
        small = small_of(big)
        if chars.has(name) and suf != '_b':
            top = min(y for y in range(big.h) for x in range(big.w) if big.get(x, y) is not None)
            chars.small_eyes(name, small, max(0, min(top - 2, big.h - 120)))
        save(small, name + suf, 'Faces')
        if not suf:
            sil = Img(big.w, big.h)
            sil.px = [rgb('night') if p is not None else None for p in big.px]
            save(sil, 'big_' + name + '_s', 'Faces')


def desk_items():
    """Подарки с обеда на столе (полуразрешение → ×2): кактус и кубик Рубика от Маши, кошка Зинаиды."""
    for name, needles in (('cactus', True), ('cactus-bare', False)):
        c = Img(16, 22)
        c.rect(6, 3, 5, 13, 'green'); c.rect(6, 4, 1, 12, 'phos'); c.rect(2, 7, 3, 5, 'green'); c.rect(4, 10, 3, 2, 'green'); c.rect(12, 5, 3, 5, 'green'); c.rect(10, 8, 3, 2, 'green')
        if needles:
            for x, y in ((8, 5), (10, 7), (8, 10), (9, 13), (3, 8), (13, 6)):
                c.set(x, y, 'white')
            c.rect(7, 1, 3, 2, 'redl')
        c.rect(4, 15, 9, 6, 'redd'); c.hline(3, 13, 15, 'red')
        c.outline('ink'); save(c, name)
    cols = ['red', 'blue', 'green', 'yellow', 'white', 'brass']
    for v in range(3):
        rng = random.Random(40 + v)
        k = Img(16, 16)
        k.poly([(1, 5), (5, 1), (14, 1), (10, 5)], 'ink'); k.poly([(10, 5), (14, 1), (14, 10), (10, 14)], 'ink'); k.rect(1, 5, 10, 10, 'ink')
        for a in range(3):
            for b in range(3):
                k.rect(2 + a * 3, 6 + b * 3, 2, 2, rng.choice(cols))
            k.rect(4 + a * 3, 2, 2, 2, rng.choice(cols)); k.vline(12, 4 + a * 3, 5 + a * 3, rng.choice(cols))
        save(k, 'rubik-%d' % v)
    for f in range(2):  # спит клубком, хвост шевелится
        t = Img(22, 14)
        t.ellipse(12, 8, 8, 4, 'brass'); t.ellipse(12, 7, 6, 3, 'gold'); t.ellipse(6, 8, 4, 3, 'gold')
        t.poly([(2, 6), (3, 2), (6, 5)], 'gold'); t.poly([(6, 5), (9, 2), (9, 6)], 'gold'); t.set(3, 4, 'redl'); t.set(8, 4, 'redl')
        t.hline(4, 5, 8, 'ink'); t.hline(7, 8, 8, 'ink'); t.set(6, 9, 'redd')
        for x in (12, 15, 18):
            t.vline(x, 4, 6, 'wood')
        t.hline(9, 17, 12 - f, 'brass'); t.hline(16, 20, 11 - f, 'brass'); t.rect(8, 10, 4, 2, 'white')
        t.outline('ink'); save(t, 'cat-%d' % f)


def posters():
    """Постеры на стене квартиры (вечер): появляются после покупки. Половинное разрешение, ×2."""
    b = Img(34, 44, 'paper')  # Бали: закат, море, пальма
    b.rect(2, 2, 30, 18, 'cyan'); b.rect(2, 14, 30, 6, 'lamp'); b.ellipse(23, 13, 4, 4, 'yellow'); b.rect(2, 19, 30, 8, 'blue'); b.hline(4, 14, 22, 'cyan'); b.hline(16, 28, 24, 'cyan')
    b.poly([(2, 34), (2, 28), (16, 25), (32, 30), (32, 34)], 'gold'); b.line(9, 29, 12, 12, 'wood'); b.line(10, 29, 13, 12, 'wood')
    for dx, dy in ((-7, 1), (-5, 5), (7, 0), (6, 5), (1, -5)):
        b.line(12, 11, 12 + dx, 11 + dy, 'green'); b.line(12, 10, 12 + dx, 10 + dy, 'green')
    tiny_text(b, 'БАЛИ', 9, 36, 'red')
    c = Img(34, 44, 'redd')  # киборг: полчерепа железные
    c.dither_rect(2, 2, 30, 20, 'ink', 2); c.ellipse(17, 17, 9, 11, 'mist'); c.rect(17, 7, 9, 22, 'slate4'); c.ellipse(13, 16, 2, 2, 'ink'); c.ellipse(21, 16, 3, 3, 'ink'); c.rect(20, 15, 3, 3, 'red')
    c.rect(12, 24, 11, 3, 'ink')
    for x in (13, 16, 19, 22):
        c.vline(x, 24, 26, 'fog')
    c.rect(2, 34, 30, 8, 'ink'); c.hline(7, 26, 38, 'redl'); c.hline(9, 24, 39, 'redl')
    e = Img(34, 44, 'green')  # слон
    e.rect(2, 2, 30, 40, 'greend'); e.ellipse(17, 18, 8, 9, 'mist'); e.ellipse(8, 17, 5, 7, 'slate4'); e.ellipse(26, 17, 5, 7, 'slate4'); e.rect(15, 24, 5, 12, 'mist'); e.rect(19, 33, 4, 3, 'mist')
    e.set(14, 16, 'ink'); e.set(20, 16, 'ink'); e.rect(12, 25, 2, 4, 'white'); e.rect(21, 25, 2, 4, 'white')
    for n, im in (('bali', b), ('cyborg', c), ('elephant', e)):
        im.outline('ink'); im.frame(0, 0, 34, 44, 'papers' if n == 'bali' else 'ink')
        im.rect(13, 0, 8, 2, 'fog')
        save(im, 'poster-' + n)


def hero_faces(lk, name):
    """Лицо героя в зеркале (обед «Репетиция лица»): улыбка и оскал."""
    if chars.has(name):
        for mood in ('smile', 'scowl'):
            save(chars.draw(name, mood=mood), mood + '_' + name, 'Faces')
        return
    save(portrait(dict(lk, mouth='grin')), 'smile_' + name, 'Faces')
    save(portrait(dict(lk, mouth='frown', brow='thick', eyeshape='narrow')), 'scowl_' + name, 'Faces')


def all_faces():
    rng = random.Random(42)
    for g in 'mf':
        for i, lk in enumerate(traits.crowd([look_random(rng, g) for _ in range(24)], g)):
            face3(lk, '%s%02d' % (g, i))
            hero_faces(lk, '%s%02d' % (g, i))
    for k, v in NAMED.items():
        face3(traits.single(v, k), k)
    chars = json.load(open(os.path.join(ROOT, 'data', 'characters.json'), encoding='utf-8'))['chars']
    for ch in chars:
        if ch.get('kind') in ('Обычный', 'Пасхалка'):
            name = ch.get('name', '')
            g = guess_gender(name)
            look = look_from_words(ch.get('look') or {}, g, random.Random(ch['id']))
            face3(traits.single(look, 'c_' + ch['id'], words=True), 'c_' + ch['id'])


def guess_gender(full):
    parts = full.split()
    for w in parts:
        w = w.lower()
        if w.endswith(('ова', 'ева', 'ина', 'ая', 'ская')):
            return 'f'
    male_a = {'никита', 'илья', 'кузьма', 'фома', 'лука', 'саша', 'шура', 'миша', 'гоша', 'лёша', 'толя', 'коля', 'петя', 'вася', 'дима', 'серёжа', 'палыч'}
    for w in parts:
        w = w.lower()
        if w.endswith(('а', 'я')) and w not in male_a:
            return 'f'
    return 'm'


# ================= Рисунки дизайнера (tools/art/hand/) =================
HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand')
# Сцена дизайнера → какие сцены игры она заменяет (кабинет Палыча — и брифинг, и разговоры у начальника)
HAND_SCENES = {'briefing': ('briefing', 'boss')}


def hand_art():
    """Портрет 128×128 → big_<лицо> для окошка (×1, как нарисован) и уменьшенная копия 40×48 под прежнее имя
    (фото в паспорте, портрет в окне диалога). Сцена 512×300 → <сцена>_0, кадров анимации у неё нет."""
    fd = os.path.join(HAND, 'faces')
    for fn in sorted(os.listdir(fd)) if os.path.isdir(fd) else []:
        name = fn[:-4]
        src = load_png(os.path.join(fd, fn))
        save(src, 'big_' + name, 'Faces')
        sil = Img(src.w, src.h)  # ровный силуэт для подхода к окошку (тонировка рисунка проявляет лицо)
        sil.px = [rgb('night') if p is not None else None for p in src.px]
        save(sil, 'big_' + name + '_s', 'Faces')
        small = small_of(src)
        for suf in ('', '_t', '_b'):
            save(small, name + suf, 'Faces')
    sd = os.path.join(HAND, 'scenes')
    for fn in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
        src = load_png(os.path.join(sd, fn))
        for target in HAND_SCENES.get(fn[:-4], (fn[:-4],)):
            save(src, target + '_0', 'Scenes')
            for f in (1, 2, 3):
                p = os.path.join(OUT, 'Scenes', '%s_%d.png' % (target, f))
                for q in (p, p + '.meta'):
                    if os.path.exists(q):
                        os.remove(q)


def lunch_shot(job):
    i, skins = job
    for name, f, img in lunch.all_lunch(shots=[lunch.SHOTS[i]], skins=skins):
        save(img, '%s_%d' % (name, f), 'Scenes')
    return sorted(lang.MISSED)


def lunch_art(only=''):
    with multiprocessing.Pool(min(8, os.cpu_count() or 1)) as pool:
        missed = pool.map(lunch_shot, [(i, k) for i, s in enumerate(lunch.SHOTS) if only in s[0] for k in (lunch.SKINS if s[2] else '1')], chunksize=1)  # каждый тон кожи — отдельно
    assert not any(missed), ('нет перевода надписей', sorted({s for m in missed for s in m}))
    # Тон кожи лица анкеты — в data/game.json: руки героя в кадрах должны совпадать с портретом
    rng = random.Random(42)
    skins = json.load(open(os.path.join(ROOT, 'data', 'game.json'), encoding='utf-8'))['hero']['skins']
    for g in 'mf':
        want = ''.join(str(lk['skin']) for lk in traits.crowd([look_random(rng, g) for _ in range(24)], g))
        assert skins[g] == want, ('hero.skins', g, want)


def words():
    """Английская версия: всё, кроме кат-сцен, где на картинке есть надпись."""
    save(counter_bg(), 'counter-bg'); props(); posters(); dawn()
    face3(traits.single(NAMED['npc_tolik'], 'npc_tolik'), 'npc_tolik')  # нашивка «ОХРАНА»
    drawn = {t for v in HAND_SCENES.values() for t in v} | {f[:-4] for f in os.listdir(os.path.join(HAND, 'scenes'))}
    for f in range(4):
        scenes.FRAME = f
        for name, img in scenes.all_scenes():
            if name not in drawn:
                save(img, '%s_%d' % (name, f), 'Scenes')
    intro.all_intro(save)
    assert not lang.MISSED, ('нет перевода надписей', sorted(lang.MISSED))


def check_palette():
    assert len(PAL) == 32 and len(set(PAL.values())) == 32, len(set(PAL.values()))
    with open(os.path.join(ROOT, 'docs', 'art', 'palette.hex'), 'w') as f:
        f.write('\n'.join(PAL.values()) + '\n')


if __name__ == '__main__':
    check_palette()
    assert lang.EN == (sys.argv[1:2] == ['en']), 'английские надписи: BOB_LANG=en python tools/art/make_art.py en [часть имени]'
    if lang.EN:  # все картинки, на которых есть слова
        if not sys.argv[2:]:
            words()
        lunch_art(*sys.argv[2:3])
        sys.exit()
    if sys.argv[1:2] == ['lunch']:  # только кадры кат-сцен; второе слово — часть имени: lunch eve-flood
        lunch_art(*sys.argv[2:3])
        sys.exit()
    if sys.argv[1:] == ['chars']:  # только лица из tools/art/chars
        for k in NAMED:
            if chars.has(k):
                face3(traits.single(NAMED[k], k), k)
        sys.exit()
    if sys.argv[1:] == ['events']:  # клиенты из слуха, грабитель, постеры
        for k in ('rumor_beard', 'rumor_yhat', 'rumor_bcap', 'robber'):
            face3(traits.single(NAMED[k], k), k)
        posters(); desk_items()
        sys.exit()
    if sys.argv[1:] == ['lunch-faces']:  # только лица обеда: отражения героя и новые персонажи
        rng = random.Random(42)
        for g in 'mf':
            for i, lk in enumerate(traits.crowd([look_random(rng, g) for _ in range(24)], g)):
                hero_faces(lk, '%s%02d' % (g, i))
        for k in ('npc_snezh', 'npc_diplo', 'npc_neigh', 'npc_neigh_m', 'npc_yar', 'npc_tv', 'npc_date_f', 'npc_date_m', 'npc_kassa', 'npc_scarf', 'npc_cyborg', 'npc_barista', 'npc_host', 'npc_guest', 'npc_fortune', 'npc_match_f', 'npc_match_m'):
            face3(traits.single(NAMED[k], k), k)
        sys.exit()
    save(counter_bg(), 'counter-bg')
    save(counter_front(), 'counter-front')
    dawn()
    for uv in (0, 1):
        save(lamp_head(uv), 'lamp-head-%d' % uv)
        save(lamp_pool(uv), 'lamp-pool-%d' % uv)
    for s in range(5):
        save(sky(s), 'sky-%d' % s)
    for f in range(3):
        save(rain(f, False), 'rain-%d' % f)
        save(rain(f, True), 'rainh-%d' % f)
    ui(); docs(); signatures(); cards(); flags(); bills(); memory(); items(); props(); cursors(); posters()
    all_faces()
    for f in range(4):
        scenes.FRAME = f
        for name, img in scenes.all_scenes():
            save(img, '%s_%d' % (name, f), 'Scenes')
    lunch_art()
    intro.all_intro(save)
    hand_art()  # после генерации: рисунки дизайнера заменяют свои
    print('OK:', OUT)
