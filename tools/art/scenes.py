"""Иллюстрации 320×180 (показываются ×2): места дня, катсцены и кадры концовок."""
import random
from pix import Img
from faces import face, NAMED

W, H = 320, 180
# Номер кадра анимации (0–3): make_art рисует каждую сцену 4 раза, игра крутит кадры 4 раза в секунду
FRAME = 0


def base(top, bottom, horizon=120):
    im = Img(W, H, top)
    im.rect(0, horizon, W, H - horizon, bottom)
    return im


def stripes(im, x0, x1, y0, y1, c, step=16):
    for x in range(x0, x1, step):
        im.vline(x, y0, y1, c)


def window(im, x, y, w, h, state=3, frame='woodd'):
    im.rect(x - 3, y - 3, w + 6, h + 6, frame)
    sky = ['cyan', 'slate4', 'slate3', 'slate2', 'slate1'][state]
    im.rect(x, y, w, h, sky)
    rng = random.Random(x * 7 + y)
    bx = x
    while bx < x + w:
        bw, bh = rng.randrange(6, 14), rng.randrange(h // 4, h // 2 + 4)
        im.rect(bx, y + h - bh, min(bw, x + w - bx), bh, 'night')
        for wy in range(y + h - bh + 2, y + h - 1, 3):
            for wx in range(bx + 1, min(bx + bw - 1, x + w - 1), 2):
                lit = rng.random() < .3
                if (wx * 7 + wy * 13) % 29 == FRAME * 7:
                    lit = not lit
                if lit:
                    im.set(wx, wy, 'gold')
        bx += bw + 1
    if state >= 3:
        for i in range(w * h // 40):
            rx, ry = x + rng.randrange(w), y + (rng.randrange(h) + FRAME * (h // 4)) % h
            im.set(rx, ry, 'mist')
            if ry + 1 < y + h: im.set(rx, ry + 1, 'mist')
    im.vline(x + w // 2, y, y + h - 1, frame)
    im.hline(x, x + w - 1, y + h // 2, frame)


def person(im, key, x, y, flip=False):
    lk = dict(NAMED[key]) if isinstance(key, str) else dict(key)
    # Моргают в разных кадрах, чтобы сцена не «мигала» целиком
    if FRAME == (x // 7) % 4 and (x + y) % 3 != 0:
        lk['blink'] = True
    f = face(lk)
    im.blit(f, x, y, flip)


def figure(im, x, y, body='slate3', hair='woodl', h=60):
    """Герой со спины / силуэт (лицо героя выбирается в игре — в иллюстрациях его не рисуем)."""
    y += 1 if FRAME in (1, 2) else 0  # дыхание
    im.ellipse(x, y + 10, 9, 10, hair)
    im.ellipse(x, y + 13, 7, 6, 'skin2')
    im.ellipse(x, y + 10, 9, 8, hair)
    im.poly([(x - 14, y + h), (x - 11, y + 22), (x + 11, y + 22), (x + 14, y + h)], body)
    im.rect(x - 11, y + 22, 22, 4, body)


def table(im, x, y, w, c='woodl', d='wood'):
    im.rect(x, y, w, 6, c); im.hline(x, x + w - 1, y, 'gold' if c == 'woodl' else 'fog'); im.rect(x, y + 6, w, 3, d)
    im.rect(x + 4, y + 9, 4, H - y - 9, d); im.rect(x + w - 8, y + 9, 4, H - y - 9, d)


def jar(im, x, y, coins=1):
    im.rect(x, y + 4, 22, 28, 'fog'); im.rect(x + 2, y + 6, 18, 24, 'slate4'); im.rect(x - 1, y, 24, 5, 'woodl'); im.hline(x - 1, x + 22, y, 'gold')
    im.rect(x + 3, y + 11, 16, 9, 'paper'); tiny3(im, 'БАЛИ', x + 4, y + 13, 'red')
    for k in range(coins):
        im.ellipse(x + 6 + (k * 5) % 12, y + 27 - (k // 3) * 3, 2.5, 1.5, 'gold')
    im.vline(x + 2, y + 6, y + 28, 'white')


TINY3 = {'Б': ['111', '100', '111', '101', '111'], 'А': ['010', '101', '111', '101', '101'], 'Л': ['011', '101', '101', '101', '101'],
         'И': ['101', '101', '111', '111', '101'], 'Н': ['101', '101', '111', '101', '101']}


TINY4 = {'Н': ['1001', '1001', '1111', '1001', '1001'], 'А': ['0110', '1001', '1111', '1001', '1001'], 'Б': ['1111', '1000', '1110', '1001', '1110'],
         'Л': ['0111', '0101', '0101', '0101', '1101'], 'И': ['1001', '1011', '1101', '1001', '1001']}


def tiny3(im, text, x, y, c):
    for ch in text:
        for gy, row in enumerate(TINY3[ch]):
            for gx, v in enumerate(row):
                if v == '1':
                    im.set(x + gx, y + gy, c)
        x += 4


def rainfall(im, n=260, c='mist', seed=3):
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.randrange(W), (rng.randrange(H) + FRAME * (H // 4)) % H
        im.line(x, y, x - 1, y + 4, c)


def logo(im, x, y, c1='gold', c2='brass'):
    im.rect(x, y + 3, 10, 5, c1); im.rect(x + 15, y + 3, 10, 5, c2); im.rect(x + 8, y + 2, 9, 6, 'lamp'); im.hline(x + 9, x + 15, y + 5, c2)


def sea(im, horizon=95, sand=135, sunset=False):
    for y in range(horizon):
        im.hline(0, W - 1, y, ('redl' if y > horizon - 25 else 'brass' if y > horizon - 50 else 'uv') if sunset else ('cyan' if y > 40 else 'blue' if y < 15 else 'cyan'))
    if not sunset:
        im.dither_rect(0, 15, W, 25, 'blue', 2)
    im.rect(0, horizon, W, sand - horizon, 'blue' if not sunset else 'uv')
    for y in range(horizon + 3, sand, 6):
        for x in range((y * 7 + FRAME * 3) % 13 - 13, W, 13):
            im.hline(x, x + 4, y, 'cyan' if not sunset else 'redl')
    im.rect(0, sand, W, H - sand, 'lamp')
    im.dither_rect(0, sand, W, H - sand, 'gold', 3)
    if sunset:
        im.ellipse(160, horizon - 2, 22, 18, 'yellow'); im.rect(130, horizon, 60, 20, 'uv')
        for y in range(horizon + 2, horizon + 20, 3):
            im.hline(150, 170, y, 'gold')


def palm(im, x, y):
    for k in range(60):
        im.rect(x + k // 6, y + k, 4, 1, 'woodl')
    sway = (0, 1, 2, 1)[FRAME]
    for dx, dy in ((-24, 6), (22, 4), (-16, -6), (18, -8), (0, -12)):
        dx += sway; dy += sway // 2
        im.line(x, y, x + dx, y + dy, 'green'); im.line(x, y + 1, x + dx, y + dy + 2, 'greend')
        im.ellipse(x + dx, y + dy + 2, 5, 2, 'green')
    im.ellipse(x + 2, y + 4, 3, 3, 'woodd'); im.ellipse(x - 3, y + 5, 3, 3, 'woodd')


GLYPHS = {
    'B': ['1110', '1001', '1110', '1001', '1110'], 'A': ['0110', '1001', '1111', '1001', '1001'],
    'L': ['1000', '1000', '1000', '1000', '1111'], 'I': ['111', '010', '010', '010', '111'],
    '3': ['1110', '0001', '0110', '0001', '1110'], '0': ['0110', '1001', '1001', '1001', '0110'],
}


def word(im, text, x, y, c, s=1):
    '''Крупные буквы 5 строк высотой, масштаб s.'''
    for ch in text:
        g = GLYPHS[ch]
        for gy, row in enumerate(g):
            for gx, v in enumerate(row):
                if v == '1':
                    im.rect(x + gx * s, y + gy * s, s, s, c)
        x += (len(g[0]) + 1) * s


def text_block(im, x, y, w, h, c='paper', lines=4, ink='slate3'):
    im.rect(x, y, w, h, c)
    im.frame(x, y, w, h, 'ink')
    for i in range(lines):
        im.hline(x + 4, x + w - 6 - (i * 7) % 15, y + 6 + i * 5, ink)


# ================= Места =================
def office(with_palych=True):
    im = base('slate3', 'woodd', 128)
    stripes(im, 0, W, 0, 127, 'slate2', 20)
    window(im, 20, 20, 70, 60, 3)
    # Плакат председателя
    im.rect(230, 18, 56, 70, 'paper'); im.frame(230, 18, 56, 70, 'ink')
    im.blit(face(NAMED['chair']), 238, 22)
    im.rect(234, 72, 48, 12, 'red'); im.hline(237, 278, 77, 'paper'); im.hline(240, 270, 80, 'paper')
    # Графики на стене
    im.rect(120, 26, 50, 36, 'white'); im.frame(120, 26, 50, 36, 'ink')
    im.line(124, 32, 140, 44, 'red'); im.line(140, 44, 152, 40, 'red'); im.line(152, 40, 166, 56, 'red')
    if with_palych:
        person(im, 'palych', 140, 74)
    table(im, 70, 118, 180)
    im.rect(90, 108, 24, 10, 'paper'); im.rect(206, 104, 12, 14, 'white'); im.ellipse(212, 104, 6, 2, 'woodd')
    logo(im, 150, 108)
    # Фикус в углу
    im.rect(290, 130, 16, 18, 'redd')
    for (x, y) in ((298, 116), (292, 122), (304, 122), (296, 108)):
        im.ellipse(x, y, 7, 5, 'green')
    return im


def corridor(door=False):
    im = base('slate2', 'slate1', 120)
    # Перспектива коридора
    im.poly([(0, 0), (110, 50), (110, 120), (0, 180)], 'slate3')
    im.poly([(320, 0), (210, 50), (210, 120), (320, 180)], 'slate3')
    im.rect(110, 50, 100, 70, 'slate1')
    for y in range(120, 180, 6):
        im.hline(0, 319, y, 'slate2')
    for x in range(-200, 520, 24):
        im.line(160, 120, x, 180, 'slate2')
    for (x0, y0, x1, y1) in ((20, 40, 40, 120), (60, 58, 74, 118), (280, 40, 300, 120), (246, 58, 260, 118)):
        im.rect(x0, y0, x1 - x0, y1 - y0, 'wood'); im.frame(x0, y0, x1 - x0, y1 - y0, 'woodd')
    for (x, y) in ((70, 10), (160, 30), (250, 10)):
        im.rect(x - 10, y, 20, 3, 'lamp')
    if door:
        im.rect(140, 70, 40, 50, 'woodl'); im.frame(140, 70, 40, 50, 'woodd')
        im.rect(146, 60, 28, 8, 'paper'); im.vline(152, 62, 66, 'slate3'); im.vline(156, 62, 66, 'slate3'); im.ellipse(166, 64, 3, 2, 'slate3')
        im.dither_rect(140, 120, 40, 20, 'lamp', 3)
    figure(im, 160, 110, 'slate4', 'wood', 50)
    return im


def walkhome(hero_x=130):
    im = base('night', 'slate1', 130)
    rng = random.Random(9)
    x = 0
    while x < W:
        w, h = rng.randrange(20, 40), rng.randrange(40, 100)
        im.rect(x, 130 - h, w, h, 'slate2')
        for wy in range(130 - h + 4, 128, 6):
            for wx in range(x + 3, x + w - 3, 5):
                if rng.random() < .3:
                    im.rect(wx, wy, 2, 3, 'gold')
        x += w + 2
    # Остановка
    im.rect(180, 70, 110, 6, 'slate4'); im.rect(184, 76, 3, 60, 'slate4'); im.rect(284, 76, 3, 60, 'slate4')
    im.rect(190, 80, 90, 40, 'slate3'); im.dither_rect(190, 80, 90, 40, 'slate4', 3)
    im.rect(200, 82, 30, 18, 'cyan'); im.rect(204, 86, 22, 2, 'white')
    im.rect(196, 120, 80, 4, 'wood')
    figure(im, hero_x, 92, 'slate3', 'woodd', 44)
    im.rect(hero_x - 8, 82, 16, 2, 'ink')
    for y in range(130, 180, 8):
        im.hline(0, 319, y, 'slate2')
    rainfall(im, 400)
    return im


def canteen(cook=True):
    im = base('slate4', 'slate2', 124)
    for y in range(124, 180, 8):
        for x in range((y // 8 % 2) * 8, W, 16):
            im.rect(x, y, 8, 8, 'slate3')
    im.rect(0, 0, W, 20, 'fog')
    for x in range(10, 320, 40):
        im.rect(x, 10, 24, 4, 'lamp')
    # Раздача
    im.rect(150, 60, 170, 64, 'fog'); im.rect(150, 60, 170, 6, 'white')
    for x in (170, 210, 250, 290):
        im.ellipse(x, 58, 14, 6, 'slate4'); im.ellipse(x, 56, 12, 4, 'mist')
        s = (FRAME + x // 40) % 4
        im.line(x - 4 + s % 2, 50 - s, x - 2 + (s + 1) % 2, 40 - s, 'white')
    if cook:
        person(im, 'valya', 200, 22)
    im.rect(150, 66, 170, 58, 'mist'); im.rect(150, 66, 170, 4, 'white')
    # Меню на стене
    text_block(im, 20, 30, 50, 60, 'paper', 8)
    # Столы
    table(im, 10, 130, 110)
    im.rect(30, 122, 30, 6, 'white'); im.ellipse(45, 122, 10, 3, 'slate4'); im.rect(80, 120, 6, 8, 'redl')
    return im


def smoke():
    im = base('slate2', 'slate1', 130)
    for y in range(0, 130, 8):
        for x in range((y // 8 % 2) * 12, W, 24):
            im.rect(x, y, 22, 6, 'redd')
    im.rect(40, 30, 160, 8, 'slate4'); im.rect(44, 38, 4, 92, 'slate4'); im.rect(192, 38, 4, 92, 'slate4')
    for (x, c) in ((230, 'green'), (270, 'blue')):
        im.rect(x, 90, 32, 40, c); im.rect(x - 2, 86, 36, 6, 'slate4')
    person(im, 'npc_tolik', 90, 76)
    im.rect(130, 100, 10, 2, 'white'); im.set(141, 100, 'redl')
    for k in range(6):
        wob = 1 if (k + FRAME) % 4 in (1, 2) else 0
        im.set(141 + k + wob, 96 - k * 3, 'fog'); im.set(142 + k + wob, 95 - k * 3, 'fog')
    rainfall(im, 200, 'slate4')
    return im


def street():
    im = base('slate3', 'slate1', 140)
    # Фасад банка
    im.rect(20, 10, 280, 130, 'slate2')
    for x in range(40, 300, 50):
        im.rect(x, 50, 30, 60, 'slate1'); im.rect(x + 2, 52, 26, 56, 'slate3')
    im.rect(100, 14, 120, 26, 'night'); logo(im, 112, 22, 'phos', 'cyan')
    for x in range(140, 214, 6):
        im.rect(x, 24, 4, 6, 'cyan')
    im.rect(140, 90, 40, 50, 'woodd')
    # Скамейка
    im.rect(220, 132, 70, 4, 'wood'); im.rect(222, 136, 3, 8, 'woodd'); im.rect(285, 136, 3, 8, 'woodd')
    for (x, y) in ((60, 160), (80, 164), (250, 168)):
        im.ellipse(x, y, 5, 3, 'mist'); im.set(x + 4, y - 2, 'slate4'); im.set(x + 5, y - 2, 'yellow')
    return im


def archive():
    im = base('slate1', 'woodd', 140)
    for sx in (10, 120, 230):
        im.rect(sx, 10, 80, 130, 'wood')
        for y in range(18, 135, 24):
            im.rect(sx + 2, y + 16, 76, 4, 'woodl')
            for bx in range(sx + 4, sx + 74, 14):
                im.rect(bx, y, 12, 16, random.Random(bx * y).choice(['papers', 'paper', 'brass', 'fog']))
    im.rect(150, 0, 2, 30, 'ink'); im.poly([(140, 30), (162, 30), (156, 22), (146, 22)], 'brass')
    im.dither_rect(110, 34, 80, 100, 'lamp', 4)
    person(im, 'npc_zina', 30, 120)
    return im


def home(state=1, jar_on=True):
    wall = ['slate1', 'slate3', 'woodl'][state]
    im = base(wall, 'woodd', 130)
    stripes(im, 0, W, 0, 129, 'slate2' if state < 2 else 'wood', 12)
    window(im, 30, 20, 80, 70, 3 if state < 2 else 2)
    # Стол с банкой (в учебную неделю банки ещё нет — она появляется в пятницу)
    table(im, 130, 110, 120)
    if jar_on:
        jar(im, 180, 78, 3)
    im.rect(140, 104, 20, 6, 'white')
    # Кровать
    im.rect(250, 120, 70, 30, 'slate3' if state == 0 else 'red'); im.rect(250, 116, 20, 10, 'white')
    # Телевизор
    im.rect(10, 108, 46, 36, 'ink'); im.rect(14, 112, 38, 26, 'cyan' if state else 'slate2')
    if state == 2:
        im.rect(270, 30, 30, 40, 'paper'); im.frame(270, 30, 30, 40, 'brass'); im.ellipse(285, 50, 10, 12, 'green')
        im.rect(120, 30, 8, 30, 'lamp')
    if state == 0:
        for (x, y) in ((60, 160), (200, 170), (300, 160)):
            im.rect(x, y, 10, 4, 'papers')
    return im


def cinema():
    im = Img(W, H, 'night')
    im.rect(40, 10, 240, 100, 'fog'); im.dither_rect(40, 10, 240, 100, 'white', 2)
    im.rect(40, 10, 240, 100, None)
    im.rect(40, 10, 240, 100, 'slate4')
    cx = 140 + FRAME * 14
    im.ellipse(cx, 60, 40, 30, ['redl', 'cyan', 'phos', 'violet'][FRAME]); im.ellipse(cx, 60, 24, 18, 'lamp')
    im.rect(30, 6, 14, 110, 'redd'); im.rect(276, 6, 14, 110, 'redd')
    for row, y in enumerate((130, 150, 170)):
        for x in range(10 - row * 6, W, 22):
            im.ellipse(x, y, 9, 9, 'ink'); im.ellipse(x, y - 8, 5, 6, 'ink')
    return im


def cafe():
    im = base('woodl', 'woodd', 126)
    stripes(im, 0, W, 0, 125, 'brass', 24)
    for x in (60, 160, 260):
        im.vline(x, 0, 20, 'ink'); im.ellipse(x, 24, 10, 5, 'gold'); im.dither_rect(x - 25, 30, 50, 90, 'lamp', 4)
    im.rect(120, 40, 80, 30, 'night'); im.ellipse(140, 55, 10, 7, 'cyan'); im.ellipse(140, 55, 6, 4, 'fog'); im.hline(155, 190, 52, 'cyan'); im.hline(155, 185, 58, 'cyan')
    for x in (40, 240):
        im.ellipse(x + 30, 130, 34, 6, 'paper'); im.rect(x + 28, 134, 4, 40, 'woodd')
        im.rect(x + 20, 118, 6, 10, 'white'); im.ellipse(x + 40, 124, 5, 3, 'woodd')
    person(im, 'npc_zaven', 140, 80)
    return im


def friends():
    im = base('greend', 'woodd', 128)
    stripes(im, 0, W, 0, 127, 'green', 10)
    window(im, 230, 20, 60, 50, 3)
    im.rect(20, 40, 80, 40, 'fog'); im.rect(24, 44, 30, 30, 'white'); im.rect(60, 44, 36, 14, 'slate4')
    table(im, 60, 120, 200, 'paper', 'papers')
    person(im, 'npc_friend', 90, 72); person(im, 'npc_friend2', 190, 72, True)
    im.ellipse(160, 118, 16, 4, 'slate1'); im.ellipse(160, 116, 13, 3, 'gold')
    return im


# ================= Катсцены и концовки =================
def ad():
    # Реклама в телефоне — картинка целиком над окном текста (низ кадра закрыт диалогом)
    im = Img(W, H, 'slate1')
    sub = Img(200, 128)
    sc = Img(W, H); sea(sc, 56, 96)
    for y in range(128):
        for x in range(200):
            sub.px[y * 200 + x] = sc.px[y * W + x + 60]
    im.blit(sub, 60, 6)
    palm(im, 100, 40)
    im.rect(138, 82, 112, 46, 'red'); im.frame(138, 82, 112, 46, 'yellow', 2)
    word(im, 'BALI', 148, 88, 'yellow', 4)
    word(im, '3000', 172, 114, 'white', 2)
    im.frame(60, 6, 200, 128, 'ink')
    return im


def jar_close():
    # Банка «НА БАЛИ» крупным планом в руках героя
    im = base('slate2', 'woodl', 112)
    window(im, 214, 10, 80, 70, 3)
    im.rect(0, 112, W, 4, 'gold')
    x, y = 122, 12
    im.rect(x - 2, y, 80, 12, 'woodl'); im.hline(x - 2, x + 77, y, 'gold'); im.hline(x - 2, x + 77, y + 11, 'wood')
    im.rect(x, y + 12, 76, 112, 'fog'); im.rect(x + 4, y + 16, 68, 104, 'slate4'); im.rect(x + 6, y + 18, 64, 100, 'slate3')
    for k in range(6):
        im.ellipse(x + 16 + (k * 13) % 44, y + 112 - (k // 3) * 6, 6, 3, 'gold'); im.ellipse(x + 16 + (k * 13) % 44, y + 111 - (k // 3) * 6, 4, 1.5, 'lamp')
    im.rect(x + 2, y + 112, 30, 6, 'phos')
    im.rect(x + 12, y + 34, 52, 34, 'paper'); im.hline(x + 12, x + 63, y + 67, 'papers')
    for (t, ty) in (('НА', y + 40), ('БАЛИ', y + 54)):
        tx = x + 38 - (len(t) * 10 - 2) // 2
        for ch in t:
            for gy, row in enumerate(TINY4[ch]):
                for gx, v in enumerate(row):
                    if v == '1':
                        im.rect(tx + gx * 2, ty + gy * 2, 2, 2, 'red')
            tx += 10
    im.vline(x + 3, y + 16, y + 118, 'white'); im.vline(x + 4, y + 20, y + 60, 'white')
    im.outline('ink')
    im.rect(x - 26, y + 70, 30, 40, 'skin2'); im.rect(x + 72, y + 70, 30, 40, 'skin2')
    im.rect(x - 40, y + 100, 20, 30, 'blue'); im.rect(x + 96, y + 100, 20, 30, 'blue')
    return im


def plane():
    im = Img(W, H, 'night')
    for k in range(60):
        r = random.Random(k)
        im.set(r.randrange(W), r.randrange(100), 'fog')
    im.rect(0, 130, W, 50, 'slate1')
    for x in range(0, W, 30):
        im.rect(x, 150, 16, 3, 'yellow')
    im.rect(60, 100, 200, 18, 'fog'); im.ellipse(60, 109, 12, 9, 'fog'); im.poly([(250, 100), (290, 70), (296, 100)], 'fog')
    im.poly([(140, 110), (200, 110), (160, 150)], 'mist')
    for x in range(80, 240, 12):
        im.rect(x, 104, 6, 4, 'cyan')
    im.ellipse(30, 30, 10, 10, 'paper')
    if FRAME % 2 == 0:
        im.rect(292, 72, 3, 3, 'redl'); im.rect(156, 148, 3, 3, 'phos')
    return im


def hotel():
    im = base('slate1', 'slate2', 140)
    im.rect(80, 30, 160, 110, 'redl'); im.dither_rect(80, 30, 160, 110, 'red', 3)
    im.rect(100, 10, 120, 24, 'night')
    for i, x in enumerate((116, 152, 188)):
        im.poly([(x, 14), (x + 4, 24), (x + 12, 24), (x + 6, 29), (x + 8, 36), (x, 31), (x - 8, 36), (x - 6, 29), (x - 12, 24), (x - 4, 24)][:10], 'yellow' if i == 0 else 'lamp')
    for y in (60, 95):
        for x in range(92, 236, 28):
            im.rect(x, y, 16, 20, 'night'); im.rect(x + 2, y + 2, 12, 6, 'gold' if (x + y) % 3 else 'night')
    palm(im, 40, 70); palm(im, 280, 70)
    im.rect(20, 150, 60, 20, 'yellow'); im.rect(24, 168, 6, 8, 'ink'); im.rect(70, 168, 6, 8, 'ink')
    return im


def show():
    im = Img(W, H, 'uv')
    im.rect(0, 120, W, 60, 'woodd')
    im.rect(0, 0, 40, 130, 'redd'); im.rect(280, 0, 40, 130, 'redd')
    for x in (100, 160, 220):
        sh = (FRAME * 6 + x) % 24 - 12
        im.poly([(x - 20, 0), (x + 20, 0), (x + 40 + sh, 120), (x - 40 + sh, 120)], 'violet')
        figure(im, x, 64, 'redl', 'gold', 56)
    for x in range(10, W, 20):
        im.ellipse(x, 170, 8, 8, 'ink')
    return im


def beach(lone=False, phone=False, sunset=False, hammock=True):
    im = Img(W, H)
    sea(im, 95, 135, sunset)
    palm(im, 40, 60); palm(im, 290, 66)
    if hammock and not lone:
        im.line(48, 110, 286, 116, 'woodl'); im.poly([(110, 112), (230, 114), (200, 128), (140, 127)], 'redl')
        figure(im, 170, 104, 'blue', 'woodl', 24)
        im.ellipse(250, 150, 8, 7, 'woodl'); im.rect(250, 140, 1, 10, 'yellow')
    if lone:
        figure(im, 160, 110, 'slate3', 'woodl', 40)
    if phone:
        im.rect(130, 120, 60, 56, 'ink'); im.rect(134, 124, 52, 44, 'slate4'); im.rect(138, 130, 44, 12, 'redl'); im.hline(140, 178, 150, 'white'); im.hline(140, 168, 156, 'white')
    return im


def call():
    im = beach(hammock=False)
    im.rect(100, 30, 120, 140, 'ink'); im.rect(104, 36, 112, 124, 'slate3')
    person(im, 'npc_friend', 108, 44); person(im, 'npc_friend2', 168, 44); person(im, 'npc_mom', 138, 100)
    return im


def door():
    im = base('slate3', 'slate1', 150)
    stripes(im, 0, W, 0, 149, 'slate2', 20)
    im.rect(110, 20, 100, 130, 'wood'); im.frame(110, 20, 100, 130, 'woodd', 3); im.ellipse(196, 90, 4, 4, 'gold')
    im.rect(130, 40, 60, 20, 'paper'); im.frame(130, 40, 60, 20, 'ink'); im.hline(136, 184, 48, 'ink'); im.hline(140, 176, 53, 'slate3')
    im.rect(126, 44, 8, 4, 'fog'); im.rect(186, 44, 8, 4, 'fog')
    return im


def chart(up=True):
    im = base('woodl', 'wood', 170)
    im.rect(70, 10, 180, 150, 'paper'); im.frame(70, 10, 180, 150, 'ink')
    for y in range(30, 150, 20):
        im.hline(80, 240, y, 'fog')
    pts = [(80, 140), (110, 120), (140, 126), (170, 90), (200, 70), (240, 24)] if up else [(80, 30), (110, 60), (140, 50), (170, 100), (200, 120), (240, 150)]
    for a, b in zip(pts, pts[1:]):
        im.line(a[0], a[1], b[0], b[1], 'green' if up else 'red'); im.line(a[0], a[1] + 1, b[0], b[1] + 1, 'green' if up else 'red')
    return im


def intern():
    im = office(False)
    im.rect(20, 20, 70, 60, 'slate4')
    person(im, look(g='m', skin='1', hair='brown', style='short', cloth='blue', collar='tie', mouth='smile', eyes='wide'), 36, 30)
    return im


def look(**kw):
    return kw


def party(boss=True):
    im = friends()
    im.rect(146, 96, 28, 24, 'white'); im.frame(146, 96, 28, 24, 'ink'); im.rect(174, 102, 6, 10, 'white'); im.hline(150, 170, 106, 'red' if boss else 'blue')
    for k in range(50):
        r = random.Random(k)
        im.rect(r.randrange(W), (r.randrange(100) + FRAME * 6) % 110, 2, 2, r.choice(['redl', 'yellow', 'cyan', 'phos', 'violet']))
    return im


def lamp_alone():
    im = Img(W, H, 'night')
    im.rect(0, 130, W, 50, 'ink')
    table(im, 80, 120, 160, 'wood', 'woodd')
    im.dither_rect(100, 60, 120, 60, 'lamp', 3)
    im.line(170, 120, 160, 80, 'brass'); im.poly([(150, 80), (176, 80), (170, 66), (156, 66)], 'gold')
    figure(im, 130, 74, 'slate2', 'woodd', 46)
    im.rect(200, 108, 30, 12, 'paper')
    return im


def board():
    im = base('slate3', 'slate1', 150)
    im.rect(60, 10, 200, 130, 'woodd'); im.rect(64, 14, 192, 122, 'redd')
    im.rect(120, 18, 80, 10, 'gold')
    for (x, y) in ((76, 40), (140, 40), (204, 40)):
        im.rect(x, y, 40, 52, 'paper'); im.rect(x + 4, y + 4, 32, 40, 'slate3')
        figure(im, x + 20, y + 8, 'slate1', 'woodd', 36)
    im.rect(266, 30, 40, 50, 'paper'); im.frame(266, 30, 40, 50, 'red'); im.hline(270, 300, 40, 'red'); im.hline(270, 296, 48, 'slate3')
    return im


def handshake():
    im = office(False)
    im.rect(80, 90, 70, 26, 'slate2'); im.rect(170, 90, 70, 26, 'night')
    im.ellipse(160, 103, 18, 12, 'skin1'); im.ellipse(150, 100, 10, 8, 'skin2')
    return im


def queue():
    im = base('slate2', 'slate1', 130)
    for i, k in enumerate(['granny', 'npc_fil', 'courier', 'm03', 'f05']):
        if k in NAMED:
            person(im, k, 20 + i * 58, 84)
        else:
            figure(im, 40 + i * 58, 80, 'slate4', 'woodl', 50)
    im.rect(0, 130, W, 6, 'woodl')
    return im


def mug_desk():
    im = base('slate3', 'wood', 110)
    im.rect(40, 20, 90, 60, 'paper'); im.frame(40, 20, 90, 60, 'gold', 2); im.hline(56, 114, 36, 'ink'); im.hline(60, 110, 48, 'slate3'); im.ellipse(85, 64, 8, 8, 'red')
    im.rect(190, 100, 40, 50, 'white'); im.frame(190, 100, 40, 50, 'ink'); im.rect(230, 112, 10, 20, 'white'); logo(im, 198, 116)
    return im


def box():
    im = base('slate3', 'wood', 120)
    im.poly([(90, 80), (230, 80), (240, 170), (80, 170)], 'brass'); im.poly([(90, 80), (230, 80), (220, 70), (100, 70)], 'gold')
    im.rect(110, 50, 24, 30, 'white'); jar(im, 150, 40, 1)
    im.rect(190, 60, 14, 22, 'redd'); im.rect(193, 44, 8, 16, 'green')
    return im


def guard():
    im = corridor()
    im.rect(130, 60, 60, 60, 'cyan'); im.dither_rect(130, 60, 60, 60, 'fog', 3)
    person(im, 'npc_tolik', 220, 72)
    return im


def porch(friends_=True):
    im = base('slate2', 'slate1', 140)
    im.rect(40, 20, 240, 120, 'slate3'); im.rect(130, 60, 60, 80, 'woodd')
    im.rect(40, 140, 240, 8, 'mist')
    if friends_:
        person(im, 'npc_friend', 40, 96); person(im, 'npc_friend2', 236, 96, True)
        im.rect(146, 120, 28, 20, 'brass')
    else:
        for (x, c) in ((210, 'green'), (250, 'blue')):
            im.rect(x, 100, 30, 40, c)
        figure(im, 140, 90, 'slate3', 'woodd', 50)
        im.rect(160, 128, 24, 18, 'brass')
        rainfall(im, 300)
    return im


def contract():
    im = base('slate3', 'wood', 100)
    im.rect(90, 40, 140, 130, 'paper'); im.frame(90, 40, 140, 130, 'ink')
    im.rect(100, 50, 120, 8, 'slate4')
    for y in range(66, 150, 7):
        im.hline(100, 210 - (y % 20), y, 'slate3')
    im.line(150, 155, 200, 152, 'blue')
    jar(im, 260, 100, 2)
    return im


def badge():
    im = base('slate3', 'wood', 100)
    im.rect(110, 70, 100, 64, 'white'); im.frame(110, 70, 100, 64, 'ink', 2); im.rect(118, 80, 30, 36, 'slate3'); figure(im, 133, 84, 'slate1', 'woodd', 28)
    im.hline(156, 200, 88, 'ink'); im.hline(156, 194, 96, 'slate3'); logo(im, 160, 110)
    im.rect(154, 40, 12, 30, 'red')
    return im


def rainstop():
    im = street()
    im.rect(0, 0, W, 10, 'cyan')
    for y in range(0, 50, 2):
        im.hline(0, 319, y, 'cyan' if y < 30 else 'fog')
    im.ellipse(280, 20, 12, 12, 'yellow')
    figure(im, 160, 100, 'slate3', 'woodd', 44)
    return im


def newclerk():
    im = base('slate2', 'wood', 120)
    window(im, 20, 10, 80, 60, 3)
    im.rect(140, 20, 120, 100, 'slate1')
    person(im, look(g='f', skin='2', hair='black', style='bob', cloth='slate3', collar='shirt', mouth='flat', eyes='tired'), 180, 60)
    im.rect(130, 110, 140, 8, 'woodl')
    jar(im, 230, 82, 0)
    return im


def pigeons():
    im = Img(W, H, 'slate3')
    window(im, 0, 0, W, H, 2, 'slate3')
    rng = random.Random(4)
    for _ in range(40):
        x, y = rng.randrange(W), rng.randrange(150)
        im.rect(x, y, 6, 3, 'phos'); im.set(x + 2, y + 1, 'green')
    for x in range(40, 300, 30):
        im.ellipse(x, 168, 6, 4, 'mist'); im.set(x + 5, 165, 'slate4')
    return im


def mom():
    im = home(2)
    im.rect(220, 20, 80, 100, 'ink'); im.rect(224, 24, 72, 92, 'slate3')
    person(im, 'npc_mom', 240, 50)
    return im


def bum():
    im = street()
    person(im, 'npc_bum', 230, 86)
    im.rect(200, 132, 40, 8, 'gold')
    return im


def title():
    # Герой ждёт под навесом остановки (виден над меню), табло — по высоте логотипа и подзаголовка
    im = walkhome(hero_x=236)
    im.rect(60, 20, 200, 48, 'night'); im.frame(60, 20, 200, 48, 'slate3', 2)
    logo(im, 147, 40, 'phos', 'cyan')
    return im


def all_scenes():
    out = [
        ('office', office()), ('briefing', office()), ('boss', office()), ('corridor', corridor()), ('walk', corridor(True)), ('walkhome', walkhome()),
        ('canteen', canteen()), ('canteen2', canteen(False)), ('smoke', smoke()), ('street', street()), ('archive', archive()),
        ('home', home(1)), ('homew1', home(1, jar_on=False)), ('home0', home(0)), ('home2', home(2)), ('cinema', cinema()), ('cafe', cafe()), ('friends', friends()),
        ('ad', ad()), ('jar', jar_close()), ('plane', plane()), ('hotel', hotel()), ('show', show()),
        ('beach', beach()), ('phone', beach(phone=True, hammock=False)), ('sunset', beach(sunset=True, hammock=False, lone=True)), ('call', call()), ('alone', beach(lone=True)),
        ('door', door()), ('chart', chart()), ('intern', intern()), ('party', party(True)), ('lamp', lamp_alone()),
        ('board', board()), ('handshake', handshake()), ('queue', queue()), ('confetti', party(False)), ('mug', mug_desk()),
        ('box', box()), ('guard', guard()), ('friendsporch', porch(True)), ('bins', porch(False)),
        ('contract', contract()), ('badge', badge()), ('rainstop', rainstop()), ('newclerk', newclerk()), ('pigeons', pigeons()), ('mom', mom()), ('bum', bum()),
        ('title', title()), ('ending', walkhome()),
    ]
    return out
