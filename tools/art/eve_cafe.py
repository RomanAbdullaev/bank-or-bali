"""Вечерние кат-сцены: кафе «Голубая устрица» (docs/evening-scenes.md). Свет — лампа над столиком и голубой неон.

В аквариуме живёт устрица: распахивается от радости, захлопывается от неловкости.
"""
import math

from eve_cinema import clock, drop, shade, wave
from eve_home import DARK_HAIR, city, coin, glow, jar, lampshade
from lunch_kit import *  # noqa: F401,F403
from lunch_wc import heart

RIM = 'cyan'


# ---------- обстановка ----------
def wall(im, line=96):
    """Тёплая стена с деревянной панелью внизу."""
    im.rect(0, 0, W, line, 'woodd')
    for x in range(0, W, 20):
        im.rect(x, 0, 9, line, 'wood')
    im.rect(0, line - 26, W, H, 'ink'); im.rect(0, line - 24, W, H, 'woodd'); im.rect(0, line - 24, W, 2, 'woodl')


def counter(im, line=96):
    im.rect(0, line, W, H, 'ink'); im.rect(0, line + 2, W, H, 'woodl'); im.rect(0, line + 2, W, 3, 'brass')
    for x in range(14, W, 44):
        im.vline(x, line + 12, H - 1, 'wood')


def oyster(im, x, y, k=1.0, o=.4, pearl=False):
    """Голубая устрица: x — середина, y — низ, o — насколько открыта (0…1)."""
    r = 17 * k
    up = y - 7 * k - o * 13 * k
    if o > .05:
        im.ellipse(x, y - 7 * k - o * 5 * k, r * .92, 6 * k + o * 7 * k, 'ink'); im.ellipse(x, y - 6 * k - o * 3 * k, r * .78, 4 * k + o * 5 * k, 'redl')
    for cy, h, c, l in ((up, 9 * k, 'blue', 'cyan'), (y - 5 * k, 6 * k, 'uv', 'blue')):
        im.ellipse(x, cy, r + 1, h + 1, 'ink'); im.ellipse(x, cy, r, h, c)
        for i in (-2, -1, 0, 1, 2):
            im.line(int(x + i * r * .13), int(cy + h * .6), int(x + i * r * .34), int(cy - h * .6), l)
    for s in (-1, 1):  # глаза между створками
        if o > .2:
            ey = up + 9 * k + 1
            im.ellipse(x + s * 6 * k, ey, 3 * k, 3 * k, 'white'); im.ellipse(x + s * 6 * k, ey, 1.4 * k, 1.6 * k, 'ink')
    if pearl:
        im.ellipse(x, y - 9 * k, 4 * k + 1, 4 * k + 1, 'ink'); im.ellipse(x, y - 9 * k, 4 * k, 4 * k, 'fog'); im.ellipse(x - k, y - 10 * k, 2.4 * k, 2.4 * k, 'white')


def tank(im, x, y, w, h, f, o=.4, pearl=False, sign=True, k=None):
    """Аквариум: x, y — левый верх."""
    im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, 'uv'); im.rect(x, y + 5, w, h - 5, 'blue'); im.rect(x, y + 5, w, 2, 'cyan')
    im.rect(x, y + h - 7, w, 7, 'brass'); im.rect(x, y + h - 7, w, 2, 'gold')
    for i in range(3):
        px = x + 5 + i * 5; pts = [(px + (1 if (j + f + i) % 4 < 2 else -1), y + h - 6 - j * h * .11) for j in range(4 + i % 2)]
        thick(im, pts, 'green', 2)
    oyster(im, x + w * .56, y + h - 6, k or w / 74, o, pearl)
    for i in range(3):
        by = (i * 13 + 40 - f * 7) % max(1, h - 22); im.ellipse(x + w * .82 + i % 2 * 4, y + 9 + by, 2, 2, 'white')
    im.vline(x + 3, y + 9, y + h - 12, 'cyan')
    if sign:
        im.rect(x + w // 2 - 16, y - 13, 33, 11, 'ink'); im.rect(x + w // 2 - 15, y - 12, 31, 9, 'white'); text_mid(im, 'НЕ ЕДА', x + w // 2 + 1, y - 10, 'red')


def cup(im, x, y, w, h, liquid='woodd', tilt=0):
    """Белая чашка с голубым ободком: x — середина, y — верх."""
    r = w / 2
    im.ellipse(x + r + 2, y + h * .45, w * .2, h * .28, 'ink'); im.ellipse(x + r + 2, y + h * .45, w * .2 - 2, h * .28 - 2, 'fog'); im.ellipse(x + r + 1, y + h * .45, w * .1, h * .15, 'ink')
    im.poly([(x - r - 1, y), (x + r + 1, y), (x + r * .66, y + h + 1), (x - r * .66, y + h + 1)], 'ink'); im.poly([(x - r, y), (x + r, y), (x + r * .64, y + h), (x - r * .64, y + h)], 'white')
    im.poly([(x + r * .4, y), (x + r, y), (x + r * .64, y + h), (x + r * .3, y + h)], 'fog')
    e = w * .13
    im.ellipse(x, y, r + 1, e + 1, 'ink'); im.ellipse(x, y, r, e, RIM); im.ellipse(x, y + 1, r * .88, e * .72, liquid)


def saucer(im, x, y, r):
    im.ellipse(x, y + 2, r + 1, r * .26 + 1, 'ink'); im.ellipse(x, y, r, r * .26, 'white'); im.ellipse(x, y, r * .94, r * .22, RIM); im.ellipse(x, y, r * .86, r * .19, 'white')


def tabletop(im, line=96):
    im.rect(0, line, W, H, 'ink'); im.rect(0, line + 2, W, H, 'wood'); im.rect(0, line + 2, W, 2, 'brass')
    for y in range(line + 14, H, 12):
        im.hline(0, W - 1, y, 'woodd')


def neon(im, x, y, w, h, f, rain=True):
    """Окно с неоновой устрицей: вывеска видна изнутри."""
    im.rect(x - 4, y - 4, w + 8, h + 8, 'ink'); im.rect(x - 2, y - 2, w + 4, h + 4, 'woodl'); im.rect(x, y, w, h, 'night'); city(im, x, y, w, h, f, rain)
    c = 'cyan' if f != 2 else 'blue'
    cx, cy, r = x + w * .5, y + h * .45, min(w, h) * .3
    for a in range(0, 360, 5):
        im.rect(int(cx + r * 1.25 * math.cos(math.radians(a))), int(cy + r * .8 * math.sin(math.radians(a))), 2, 2, c)
    for i in (-2, -1, 0, 1, 2):
        im.line(int(cx + i * r * .16), int(cy + r * .7), int(cx + i * r * .5), int(cy - r * .55), c)


def tree(im, x, y, h, f=0):
    """Пальма: x, y — низ ствола."""
    tx = x + h * .12; ty = y - h
    thick(im, [(x, y), (x + h * .03, y - h * .5), (tx, ty)], 'ink', max(3, h * .1) + 2); thick(im, [(x, y), (x + h * .03, y - h * .5), (tx, ty)], 'woodl', max(3, h * .1))
    s = (0, 1, 2, 1)[f] * h * .015
    for dx, dy in ((-.48, .2), (.48, .2), (-.36, -.12), (.38, -.12), (-.08, -.28)):
        a = [(tx, ty), (tx + dx * h * .55, ty + dy * h - h * .08), (tx + dx * h + s, ty + dy * h + h * .1)]
        thick(im, a, 'greend', max(3, h * .1)); thick(im, [(p[0], p[1] - 1) for p in a], 'green', max(2, h * .05))
    im.ellipse(tx - 2, ty + 2, h * .05 + 1, h * .05 + 1, 'woodd'); im.ellipse(tx + h * .07, ty + 3, h * .05 + 1, h * .05 + 1, 'woodd')


def beach(im, x, y, w, h, f=0, sun=True):
    im.rect(x, y, w, h * .55, 'redl'); im.rect(x, y, w, h * .22, 'violet'); im.dither_rect(x, int(y + h * .2), w, int(h * .12), 'violet', 2)
    if sun:
        im.ellipse(x + w * .3, y + h * .5, h * .16, h * .16, 'yellow')
    im.rect(x, y + h * .52, w, h * .26, 'cyan'); im.rect(x, y + h * .76, w, h * .24, 'lamp')
    for i in range(4):
        im.hline(int(x + (i * 37 + f * 4) % max(1, w - 14)), int(x + (i * 37 + f * 4) % max(1, w - 14) + 10), int(y + h * (.58 + i * .045)), 'white')


def drone(im, x, y, f, k=1.0, bag=True):
    """Игрушечный дрон: x, y — середина корпуса."""
    for s in (-1, 1):
        thick(im, [(x, y), (x + s * 24 * k, y - 6 * k)], 'ink', 4 * k); im.rect(x + s * 24 * k - 1, y - 11 * k, 3, 6 * k, 'ink')
        w = (18, 6, 14, 8)[f] * k
        im.rect(x + s * 24 * k - w, y - 12 * k, w * 2, 2, 'white')
    im.ellipse(x, y, 13 * k, 8 * k, 'ink'); im.ellipse(x, y, 12 * k, 7 * k, 'slate4'); im.ellipse(x - 3 * k, y - 3 * k, 6 * k, 2 * k, 'fog'); im.ellipse(x, y + 2 * k, 3 * k, 3 * k, 'red' if f % 2 else 'redl')
    if bag:
        im.line(int(x), int(y + 8 * k), int(x), int(y + 14 * k), 'fog'); im.poly([(x - 9 * k, y + 14 * k), (x + 9 * k, y + 14 * k), (x + 11 * k, y + 34 * k), (x - 11 * k, y + 34 * k)], 'ink'); im.poly([(x - 8 * k, y + 15 * k), (x + 8 * k, y + 15 * k), (x + 10 * k, y + 33 * k), (x - 10 * k, y + 33 * k)], 'gold'); im.ellipse(x, y + 24 * k, 5 * k, 4 * k, 'red')


def mic(im, x, y, k=1.0, stand=None):
    """Микрофон: x, y — середина сетки; stand — низ стойки."""
    if stand:
        im.rect(x - 2, y, 5, stand - y, 'ink'); im.rect(x - 1, y, 3, stand - y, 'mist'); im.ellipse(x, stand, 16, 4, 'ink')
    thick(im, [(x, y + 6 * k), (x, y + 32 * k)], 'ink', 12 * k); thick(im, [(x, y + 6 * k), (x, y + 32 * k)], 'slate3', 9 * k)
    im.ellipse(x, y, 11 * k + 1, 12 * k + 1, 'ink'); im.ellipse(x, y, 11 * k, 12 * k, 'mist'); im.ellipse(x - 3 * k, y - 4 * k, 5 * k, 4 * k, 'white')
    for i in range(int(-9 * k), int(10 * k), 4):
        w = math.sqrt(max(0, 1 - (i / (12 * k)) ** 2)) * 10 * k
        im.hline(int(x - w), int(x + w), int(y + i), 'slate4')
    im.rect(x - 10 * k, y + 9 * k, 20 * k, 4 * k, 'ink'); im.rect(x - 9 * k, y + 10 * k, 18 * k, 2 * k, 'gold')


def beam(im, x, y0, y1, w0, w1, c='lamp', k=3):
    for y in range(int(y0), int(y1)):
        w = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
        for xx in range(int(x - w), int(x + w)):
            if (xx + y * 2) % k == 0:
                im.set(xx, y, c)


def eyes(im, x, y, sk, hair, k=1.0, f=0, look=0, bald=False):
    """Верх лица из-за края: x — середина, y — линия глаз."""
    im.ellipse(x, y, 30 * k, 30 * k, 'ink'); im.ellipse(x, y, 29 * k, 29 * k, sk[1])
    if bald:
        im.ellipse(x - 8 * k, y - 20 * k, 8 * k, 4 * k, sk[0])
    else:
        blob(im, x, y - 20 * k, 29 * k, 14 * k, hair)
    for s in (-1, 1):
        ex = x + s * 11 * k
        im.ellipse(ex, y, 8 * k, 7 * k, 'white'); im.ellipse(ex + look * 3, y + 1, 3.4 * k, 4 * k, 'ink'); im.set(int(ex + look * 3 - 1), int(y - 1), 'white')
        if f == 3:
            im.ellipse(ex, y, 8 * k, 7 * k, sk[2]); im.hline(int(ex - 6 * k), int(ex + 6 * k), int(y + 1), 'ink')
        thick(im, [(ex - 7 * k, y - 10 * k), (ex + 7 * k, y - 10 * k - s)], hair[2], 3)


# ================= Лишняя сдача =================
def change_1(f, skin='1'):
    im = Img(W, H)
    wall(im); neon(im, 126, 6, 58, 42, f)
    im.rect(120, 54, 82, 42, 'ink'); im.rect(122, 56, 78, 40, 'fog'); im.rect(122, 56, 78, 6, 'white'); im.rect(122, 84, 78, 12, 'mist')  # кофемашина
    for x in (136, 158):
        im.rect(x, 70, 14, 5, 'ink'); im.rect(x + 5, 75, 4, 3, 'ink'); cup(im, x + 7, 83, 14, 11)
    for i, c in enumerate(('red', 'phos', 'gold')):
        im.ellipse(184, 68 + i * 8, 3, 3, 'ink'); im.ellipse(184, 68 + i * 8, 2, 2, c)
    steam(im, 143, 66, f, 40); steam(im, 166, 66, (f + 2) % 4, 46); steam(im, 154, 58, (f + 1) % 4, 34)
    tank(im, 222, 34, 82, 62, f, .35)
    counter(im)
    back(im, 58, 26, 92, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2])
    return im


def change_2(f):
    im = Img(W, H)
    wall(im); tank(im, 8, 38, 70, 58, f, .3); neon(im, 246, 8, 64, 48, f)
    behind(im, bust('npc_barista', talk=f in (0, 2), blink=f == 3), 96, -16, 98); counter(im)
    saucer(im, 176, 98, 46)
    for i, (x, y) in enumerate(((150, 96), (166, 99), (184, 97), (200, 96), (158, 91), (174, 92), (192, 90), (166, 85), (182, 84), (174, 78))):
        coin(im, x, y, 8, 'gold' if i % 3 else 'fog')
    t = (0, 14, 28, 42)[f]
    coin(im, 232 + t, 104 + t // 7, 7)
    sk, sl = skin_ramp('npc_barista'), cloth_ramp('blue'); fist(im, 122, 92, sk, sl, (92, 124), cuff=None)
    cup(im, 276, 82, 34, 24); steam(im, 276, 76, f, 18)
    return im


def cream_heart(im, x, y, r):
    im.ellipse(x, y, r, r * .34, 'brass'); im.ellipse(x, y, r * .9, r * .29, 'gold')
    for s in (-1, 1):
        im.ellipse(x + s * r * .26 + 2, y - r * .07, r * .3, r * .12, 'white')
    im.poly([(x - r * .52 + 2, y - r * .02), (x + r * .56, y - r * .06), (x - r * .06, y + r * .25)], 'white')


def change_3a(f):
    im = Img(W, H)
    wall(im, 84); glow(im, 160, 40, 90, 'blue', 84); tank(im, 116, 16, 92, 68, f, 1, True); tabletop(im, 84)
    for x in (82, 226):
        saucer(im, x, 118, 52)
    cup(im, 82, 72, 78, 46); steam(im, 74, 60, f, 28); steam(im, 92, 60, (f + 2) % 4, 24)
    cup(im, 226, 72, 78, 46); cream_heart(im, 226, 73, 34)
    sk, sl = skin_ramp('npc_barista'), cloth_ramp('blue'); fist(im, 284, 106, sk, sl, (334, 66), flip=True, cuff=None)
    return im


def change_3b(f):
    im = Img(W, H)
    im.rect(0, 0, W, H, 'wood')
    for x in range(0, W, 32):
        im.vline(x, 0, H - 1, 'woodd')
    im.ellipse(140, 66, 104, 66, 'ink'); im.ellipse(140, 64, 102, 64, 'white'); im.ellipse(140, 64, 98, 61, RIM); im.ellipse(140, 64, 94, 58, 'white')
    im.ellipse(140, 62, 67, 51, 'ink'); im.ellipse(140, 62, 65, 49, 'white'); im.ellipse(140, 62, 62, 47, RIM); im.ellipse(140, 62, 58, 44, '2a191c')
    r = Img(120, 100); r.ellipse(60, 38, 19, 22, 'wood'); r.rect(52, 54, 16, 12, 'wood'); r.ellipse(60, 84, 38, 20, 'wood')
    for y in range(100):
        d = int(round(2 * math.sin(y * .28 + f * 1.57)))
        for x in range(120):
            if r.get(x, y) is not None and ((x - 60) / 56) ** 2 + ((y - 46) / 42) ** 2 < 1:
                im.set(80 + x + d, 16 + y, r.get(x, y))
    im.ellipse(116, 34, 12, 5, 'woodl')
    for i, (x, y) in enumerate(((60, 88), (72, 98), (54, 74), (66, 80), (84, 104), (76, 88))):
        coin(im, x, y, 9, 'gold' if i % 2 else 'fog')
    im.rect(258, 0, 70, 112, 'ink'); im.rect(262, 0, 60, 108, 'blue'); im.rect(262, 96, 60, 12, 'brass'); oyster(im, 296, 100, 1.5, 0)
    for i in range(3):
        im.ellipse(276 + i * 12, (70 + i * 22 - f * 9) % 60 + 6, 2, 2, 'white')
    return im


# ================= Открытый микрофон =================
def bricks(im, line=100):
    im.rect(0, 0, W, line, 'wood')
    for y in range(0, line, 9):
        im.hline(0, W - 1, y, 'woodd')
        for x in range((y // 9 % 2) * 11, W, 22):
            im.vline(x, y, min(line - 1, y + 8), 'woodd')


def mic_1(f):
    im = Img(W, H)
    bricks(im, 86); im.dither_rect(0, 0, W, 86, 'ink', 2)
    beam(im, 150, 0, 82, 12, 58, 'lamp', 3)
    im.rect(0, 86, W, H, 'night'); im.rect(82, 78, 136, 5, 'ink'); im.rect(84, 79, 132, 4, 'brass')
    for x in range(86, 214, 20):
        im.rect(x, 83, 12, 9, 'woodl')
    im.rect(82, 91, 136, 4, 'ink'); im.rect(84, 91, 132, 3, 'brass')
    stander(im, 160, 38, 26, CLOTH['green'], 'uv', 79); im.blit(mini(bust('npc_kirill', mouth='flat'), 34), 143, 8)
    j = f % 2
    limb(im, [(148, 46), (142, 52)], CLOTH['green'][1], 6); im.rect(130, 42 + j, 14, 18, 'ink'); im.rect(131, 43 + j, 12, 16, 'white')
    for y in (47, 50, 53):
        im.hline(133, 140, y + j, 'mist')
    mic(im, 174, 32, .42, 78)
    for x, y, r in ((30, 98, 12), (74, 104, 12), (222, 102, 12), (128, 108, 13), (180, 110, 13)):
        im.ellipse(x, y, r + 1, r * 1.1 + 1, 'slate3'); im.ellipse(x, y, r, r * 1.1, 'ink'); torso(im, x, y + r, r * 3.4, H, 'ink')
    s = silhouette(shrink(bust('valya', hat=None), (0, 0, 128, 128), 74, 74), 'slate3'); im.blit(s, 249, 46); im.blit(silhouette(s, 'ink'), 250, 47)
    im.rect(250, 118, 74, 70, 'ink')
    return im


def mic_2(f):
    im = Img(W, H, 'night')
    for i in range(16):
        a, b = math.radians(i * 22.5 + f * 3), math.radians(i * 22.5 + 9 + f * 3)
        im.poly([(214, 0), (214 + 360 * math.cos(a), 360 * math.sin(a)), (214 + 360 * math.cos(b), 360 * math.sin(b))], 'slate1')
    im.ellipse(292, 12, 30, 26, 'ink'); im.ellipse(292, 12, 26, 22, 'lamp'); im.ellipse(292, 12, 17, 14, 'white'); glow(im, 292, 12, 70, 'lamp')
    im.blit(bust('npc_host', talk=f in (0, 2), blink=f == 3), 128, -4); im.rect(128, 124, 128, 60, CLOTH['yellow'][1])
    for i, (x, y) in enumerate(((146, 106), (232, 104), (218, 114), (160, 112), (242, 112))):
        if (i + f) % 2:
            star(im, x, y, 3, 'white')
    sk, sl = skin_ramp('npc_host'), CLOTH['yellow']
    mic(im, 78, 48, 2.1); fist(im, 80, 104, sk, sl, (150, 150), flip=True)
    return im


def mic_3a(f):
    im = Img(W, H)
    wall(im, 100); neon(im, 20, 26, 62, 34, f)
    j = lambda i: (0, -3, 0, 2)[(f + i) % 4]
    for i, (k, x, w) in enumerate((('npc_masha', 88, 58), ('npc_lesha', 140, 58), ('npc_barista', 226, 58))):
        im.blit(mini(bust(k, mouth='grin'), w), x, 28 + j(i)); im.rect(x, 28 + w + j(i) - 1, w, 40, 'ink')
    im.rect(0, 84, W, H, 'ink'); im.rect(0, 86, W, H, 'woodd')
    for i, (k, x, w) in enumerate((('npc_guest', 24, 74), ('npc_kirill', 204, 74))):
        im.blit(mini(bust(k, mouth='grin'), w), x, 44 + j(i + 2)); im.rect(x, 43 + w + j(i + 2), w, 40, cloth_ramp(NAMED[k]['cloth'])[1])
    lampshade(im, 290, 6, 34); beam(im, 290, 22, 50, 16, 30, 'lamp', 3)
    im.blit(mini(bust('valya', hat=None, mouth='flat', eyes='wide'), 62), 259, 34); im.rect(259, 95, 62, 12, 'slate4')
    text(im, 'ХА', 98, 16 + j(1) // 2, 'lamp', 2); text(im, 'ХА ХА', 178, 20 + j(2) // 2, 'gold', 2)
    im.rect(0, 112, W, H, 'ink')
    shade(im, 152, 36, 78, 'ink'); im.line(137, 44, 134, 58, 'gold'); thick(im, [(114, 88), (124, 80), (136, 76)], 'gold', 1); mic(im, 186, 62, .7, 130)
    return im


def mic_3b(f, skin='1'):
    im = Img(W, H)
    bricks(im, 88); im.dither_rect(0, 0, W, 88, 'ink', 2); beam(im, 172, 0, 86, 22, 74, 'lamp', 3)
    im.rect(0, 86, W, H, 'night'); im.rect(80, 84, 184, 8, 'ink'); im.rect(82, 85, 180, 5, 'brass')
    im.rect(140, 74, 74, 10, 'ink'); im.rect(142, 75, 70, 9, 'woodl')
    o = (.25, .6, .9, .6)[f]
    tank(im, 134, 20, 86, 54, f, o)
    im.rect(238, 34, 4, 52, 'ink'); thick(im, [(240, 36), (214, 30)], 'ink', 4); im.ellipse(240, 86, 14, 3, 'ink'); im.ellipse(210, 29, 8, 8, 'ink'); im.ellipse(210, 29, 7, 7, 'mist'); im.ellipse(208, 27, 3, 2, 'white')
    im.ellipse(186, 12 - f * 3 + 6, 3 + f, 3 + f, 'cyan'); im.ellipse(185, 11 - f * 3 + 6, 1 + f // 2, 1 + f // 2, 'white')
    tabletop(im, 108); cup(im, 282, 90, 34, 24)
    d = (0, -6, 0, -3)[f]
    fist(im, 74, 98 + d, SKIN[skin], HERO_SLEEVE, (-4, 150))
    if d == 0:
        for a, b in (((98, 96), (108, 90)), ((100, 104), (112, 104)), ((50, 92), (42, 84))):
            thick(im, [a, b], 'lamp', 2)
    return im


# ================= Одноклассник Влад =================
def class_1(f):
    im = Img(W, H)
    im.rect(0, 0, W, H, 'woodd'); im.rect(14, 0, 292, 112, 'ink'); im.rect(18, 0, 284, 108, 'woodl'); im.rect(24, 0, 272, 102, 'uv'); city(im, 24, 0, 272, 102, f, True)
    d = (0, -5, 0, 5)[f]
    b = bust('npc_classmate', talk=f % 2 == 0); behind(im, b, 104, -4, 102)
    sk, sl = skin_ramp('npc_classmate'), CLOTH['slate4']
    for s in (-1, 1):
        x = 168 + s * (76 + d * s)
        limb(im, [(168 + s * 54, 96), (x, 62)], 'ink', 20); limb(im, [(168 + s * 54, 96), (x, 62)], 'white', 18); wave(im, x, 44, sk, f, s)
    im.rect(0, 102, W, 10, 'ink'); im.rect(0, 103, W, 8, 'woodl')
    s = Img(W, H); s.ellipse(56, 52, 19, 22, 'cyan'); s.rect(48, 70, 16, 12, 'cyan'); s.ellipse(56, 100, 42, 22, 'cyan')
    for y in range(20, 102):  # отражение героя в стекле
        for x in range(24, 110):
            if s.get(x, y) is not None and (x + y * 2) % 3 == 0:
                im.set(x, y, 'cyan')
    for i in range(12):
        x = 30 + i * 47 % 262; y = (i * 31 + f * 9) % 92
        im.rect(x, y, 2, 6, 'cyan'); im.rect(x, y + 5, 3, 3, 'white')
    im.rect(0, 112, W, H, 'wood'); cup(im, 66, 96, 34, 26); steam(im, 66, 90, f, 18)
    return im


def napkin(im, x, y, w, h, t=0):
    im.poly([(x - 1, y - 1 + t), (x + w + 1, y - 1), (x + w + 1, y + h + 1), (x - 1, y + h + 1 + t)], 'ink'); im.poly([(x, y + t), (x + w, y), (x + w, y + h), (x, y + h + t)], 'white')


def class_2(f):
    im = Img(W, H)
    wall(im, 92); tabletop(im, 92)
    im.blit(bust('npc_classmate', talk=f in (0, 2)), 190, -6); im.rect(190, 121, 128, 60, 'fog')
    napkin(im, 12, 42, 168, 72, 4)
    for s, x, y, c in (('ИИ', 36, 60, 'blue'), ('ШАУРМА', 106, 60, 'red'), ('ДРОН', 56, 88, 'blue')):
        text_mid(im, s, x, y, c, 2)
    im.rect(145, 77, 3, 28, 'greend'); text(im, 'S', 140, 81, 'greend', 4)
    for a, b in (((48, 65), (66, 65)), ((134, 74), (80, 84)), ((80, 94), (120, 94))):
        thick(im, [a, b], 'ink', 1); dx = 1 if b[0] > a[0] else -1
        thick(im, [(b[0] - dx * 5, b[1] - 4), b, (b[0] - dx * 5, b[1] + 3)], 'ink', 1)
    drone(im, 164, 26 + (0, 2, 4, 2)[f], f, .85)
    return im


def class_3a(f):
    im = Img(W, H)
    wall(im, 88); neon(im, 142, 8, 56, 40, f); clock(im, 230, 34, 20, 9 + f * .5, f * 15); tabletop(im, 88)
    for i, (x, y, w, t) in enumerate(((150, 94, 44, 4), (188, 104, 50, -3), (118, 108, 46, 3), (240, 98, 44, 5), (92, 96, 34, -2))):
        napkin(im, x, y, w, 20, t)
        for k in range(2):
            im.hline(x + 5, x + w - 8 - k * 9, y + 7 + k * 6 + t // 2, 'blue' if i % 2 else 'red')
    for i in range(6):
        cup(im, 274 + (0, 2, -1, 3, 0, 2)[i] + (f % 2 if i > 3 else 0), 88 - i * 14, 30, 17)
    im.poly([(150, 84), (212, 76), (218, 94), (154, 102)], 'ink'); im.poly([(152, 86), (210, 78), (215, 92), (156, 100)], 'gold'); im.poly([(152, 86), (166, 84), (170, 98), (156, 100)], 'fog')
    for x, y, c in ((206, 78, 'red'), (212, 82, 'green'), (208, 88, 'woodl'), (214, 90, 'red')):
        im.ellipse(x, y, 5, 4, c)
    drone(im, 190, 76, 3, .7, False)
    shade(im, 58, 26, 100, 'ink'); limb(im, [(92, 118), (106, 98), (78, 62)], 'slate3', 18); limb(im, [(92, 118), (106, 98), (78, 62)], 'ink', 16)
    im.line(40, 36, 37, 52, 'gold')
    return im


def class_3b(f):
    im = Img(W, H, SKIN['1'][1])
    im.rect(0, 0, W, 10, HAIR['brown'][1]); im.dither_rect(0, 88, W, 30, SKIN['1'][2], 3)
    for x0 in (8, 170):
        L = Img(142, 88)
        if x0 == 8:
            beach(L, 0, 0, 142, 88, f); tree(L, 92, 80, 58, f)
        else:
            L.rect(0, 0, 142, 88, 'slate1'); L.dither_rect(0, 0, 142, 88, 'slate2', 2); L.rect(0, 74, 142, 14, 'woodd'); jar(L, 44, 12, 56, 62, .1)
        gx = (20, 50, 80, 110)[f]
        L.poly([(gx, 0), (gx + 10, 0), (gx - 14, 88), (gx - 24, 88)], 'white')
        im.ellipse(x0 + 71, 58, 76, 48, 'ink')
        for y in range(88):
            for x in range(142):
                if ((x - 71) / 70) ** 2 + ((y - 44) / 43) ** 2 < 1:
                    im.set(x0 + x, 14 + y, L.get(x, y) or 'ink')
    thick(im, [(138, 46), (160, 38), (182, 46)], 'ink', 9); thick(im, [(0, 44), (10, 46)], 'ink', 9); thick(im, [(310, 46), (320, 44)], 'ink', 9)
    im.poly([(150, 66), (170, 66), (180, 112), (142, 112)], SKIN['1'][2]); im.ellipse(161, 110, 20, 10, SKIN['1'][2])
    return im


# ================= «Это же вы!» =================
def recog_1(f):
    im = Img(W, H)
    wall(im, 92); lampshade(im, 160, 22, 60); beam(im, 160, 48, 92, 30, 90, 'lamp', 3)
    y = (72, 62, 52, 52)[f]
    e = Img(W, 90); eyes(e, 160, y, SKIN['1'], HAIR['red'], 1.0, 0, 0, True)
    for s in (-1, 1):
        for a, b, w, h in ((-10, -8, 21, 2), (-10, 7, 21, 2), (-10, -8, 2, 16), (9, -8, 2, 16)):
            e.rect(160 + s * 12 + a, y + b, w, h, 'ink')
    im.blit(e, 0, 0)
    im.rect(98, 74, 124, 40, 'ink'); im.rect(100, 76, 120, 38, 'redd'); im.rect(100, 76, 120, 4, 'red')
    for x in range(112, 216, 16):
        im.ellipse(x, 88, 2, 2, 'gold')
    for s in (-1, 1):
        if f > 0:
            for k in range(3):
                limb(im, [(160 + s * 42 + k * 6, 72), (160 + s * 42 + k * 6, 79)], SKIN['1'][4], 7); limb(im, [(160 + s * 42 + k * 6, 72), (160 + s * 42 + k * 6, 79)], SKIN['1'][1], 5)
    tabletop(im, 98); plate(im, 128, 110, 46, 13); cutlet(im, 118, 106, 20, 8); im.ellipse(148, 107, 13, 5, 'lamp'); im.ellipse(148, 105, 9, 4, 'gold')
    fork(im, (62, 88), (56, 130)); cup(im, 226, 90, 40, 26); steam(im, 226, 84, f, 16)
    return im


def recog_2(f):
    im = Img(W, H)
    wall(im, 96); neon(im, 128, 20, 60, 34, f)
    for i, (k, x) in enumerate((('npc_masha', 4), ('npc_lesha', 58), ('npc_barista', 204), ('npc_host', 258))):
        im.blit(mini(bust(k, eyes='wide', mouth='o'), 58), x, 30); im.rect(x, 87, 58, 30, cloth_ramp(NAMED[k]['cloth'])[1])
    im.blit(bust('npc_guest', talk=f in (0, 2), eyes='wide'), 96, -8); im.rect(96, 119, 128, 60, CLOTH['redd'][1])
    im.rect(60, 114, 200, H, 'ink'); im.rect(62, 116, 196, H, 'red')
    sk = skin_ramp('npc_guest'); d = f % 2 * 2
    fist(im, 222, 88, sk, CLOTH['redd'], (262, 146), flip=True)
    for r, c in ((18 + d, sk[4]), (17 + d, sk[1])):
        im.ellipse(200, 82, r, r * .95, c)
    im.ellipse(198, 79, 12 + d, 11 + d, sk[0]); im.ellipse(198, 88, 7, 5, sk[2]); thick(im, [(188, 70), (200, 65), (211, 70)], 'white', 3)
    return im


def recog_3a(f):
    im = Img(W, H)
    wall(im, 96); tank(im, 252, 32, 62, 50, f, 1, True)
    up = (0, -2, -4, -2)[f]
    for k, x, y in (('npc_masha', 6, 34), ('npc_lesha', 188, 34)):
        im.blit(mini(bust(k, mouth='grin'), 60), x, y); im.rect(x, y + 59, 60, 30, cloth_ramp(NAMED[k]['cloth'])[1])
        cup(im, x + (64 if x < 100 else -4), 34 + up, 22, 15)
        cx = x + (62 if x < 100 else 0); limb(im, [(cx + (-8 if x < 100 else 10), 96), (cx + 2, 56 + up)], cloth_ramp(NAMED[k]['cloth'])[1], 9); im.ellipse(cx + 2, 51 + up, 6, 5, skin_ramp(k)[1])
    im.blit(bust('npc_guest', mouth='grin', blink=f == 3), 74, -6); im.rect(74, 121, 128, 60, CLOTH['redd'][1])
    tabletop(im, 104)
    sk = skin_ramp('npc_guest'); cup(im, 218, 48 + up, 40, 28); fist(im, 208, 76 + up, sk, CLOTH['redd'], (186, 134)); steam(im, 218, 42 + up, f, 14)
    napkin(im, 20, 82, 92, 34, 4); text(im, 'СЧЁТ', 28, 88, 'slate4', 1)
    im.poly([(38, 96), (106, 90), (107, 108), (39, 114)], 'red'); im.poly([(40, 98), (104, 92), (105, 106), (41, 112)], 'white'); text_mid(im, 'ОПЛАЧЕНО', 74, 100, 'red', 1)
    return im


def recog_3b(f, skin='1'):
    im = Img(W, H)
    wall(im, 90); tank(im, 252, 30, 62, 48, f, 0); lampshade(im, 60, 20, 40)
    im.rect(0, 90, W, H, 'woodd')
    d = (0, 10, 0, -10)[f]
    im.rect(120, 86, 50, 5, 'ink'); im.rect(124, 90, 4, 30, 'ink'); im.rect(162, 90, 4, 30, 'ink')
    sl = CLOTH['redd'][1]
    for s in (-1, 1):
        a, b, c = (145 + s * 16, 50), (145 + s * 36, 42 - s * d), (145 + s * 54, 22 - s * d)
        limb(im, [a, b, c], 'ink', 12); limb(im, [a, b, c], sl, 10); im.ellipse(c[0], c[1], 7, 7, 'ink'); im.ellipse(c[0], c[1], 6, 6, SKIN['1'][1])
    stander(im, 145, 44, 40, CLOTH['redd'], 'uv', 87); im.blit(mini(bust('npc_guest', mouth='o' if f % 2 else 'frown'), 52), 119, 0)
    for x, y in ((106, 96), (186, 98), (228, 96), (152, 108)):
        im.ellipse(x, y, 12, 13, 'slate3'); im.ellipse(x, y, 11, 12, 'ink'); torso(im, x, y + 11, 36, H, 'ink')
    eyes(im, 52, 72, SKIN[skin], DARK_HAIR, 1.05, f, 1)
    im.rect(4, 82, 96, H, 'ink'); im.rect(6, 84, 92, H, 'blue'); im.rect(10, 88, 84, H, 'paper'); text_mid(im, 'МЕНЮ', 53, 96, 'red', 3); im.hline(18, 86, 114, 'mist')
    for x in (10, 88):
        for k in range(3):
            limb(im, [(x + k * 1, 90 + k * 8), (x + 7, 90 + k * 8)], SKIN[skin][4], 8); limb(im, [(x + k * 1, 90 + k * 8), (x + 7, 90 + k * 8)], SKIN[skin][1], 6)
    return im


# ================= Мэтч =================
def swiper_1(f, key, skin='1'):
    im = Img(W, H)
    wall(im, 96); neon(im, 208, 10, 92, 62, f)
    s = silhouette(mini(bust(key), 84), 'night'); im.blit(s, 212, 26); im.rect(212, 109, 84, 20, 'night'); im.dither_rect(200, 8, 112, 104, 'woodd', 3)
    tabletop(im, 106)
    phone(im, 78, 16, 88, 124, 'cyan'); p = Img(86, 90); beach(p, 0, 0, 86, 90, f); tree(p, 66, 74, 50, f)
    p.blit(shrink(bust(key), (0, 0, 128, 128), 72, 72), 2, 20); im.blit(p, 79, 20)
    im.poly([(104, 104), (150, 70), (154, 75), (110, 110)], 'ink'); im.poly([(106, 104), (150, 72), (152, 75), (110, 108)], 'woodd')  # гитара
    im.ellipse(100, 106, 15, 11, 'ink'); im.ellipse(100, 106, 14, 10, 'brass'); im.ellipse(103, 104, 4, 3, 'ink')
    im.rect(79, 110, 86, 26, 'white'); heart(im, 145, 118 + f % 2, 7, 'redl')
    fist(im, 72, 104, SKIN[skin], HERO_SLEEVE, (0, 156))
    return im


def swiper_2(f, key):
    im = Img(W, H)
    wall(im, 100); glow(im, 62, 54, 90, 'blue', 100); neon(im, 24, 24, 78, 60, f)
    im.rect(258, 64, 56, H, 'ink'); im.rect(260, 66, 52, H, 'redd'); im.rect(260, 66, 52, 3, 'red')
    im.poly([(262, 20), (292, 12), (306, 100), (276, 108)], 'ink'); R = Img(30, 90); beach(R, 0, 0, 30, 90, 0, False)
    for y in range(86):  # рулон фотообоев
        for x in range(28):
            im.set(int(264 + x + y * .16), int(20 + y - x * .26), R.get(x, y))
    im.ellipse(278, 16, 15, 5, 'ink'); im.ellipse(278, 16, 13, 4, 'white'); im.ellipse(278, 16, 8, 2, 'ink'); im.ellipse(278, 16, 6, 1, 'fog'); thick(im, [(268, 60), (298, 54)], 'red', 3)
    im.blit(bust(key, talk=f in (0, 2), blink=f == 3), 104, -4); c = cloth_ramp(NAMED[key]['cloth']); im.rect(104, 123, 128, 60, c[1])
    limb(im, [(218, 128), (240, 72)], 'ink', 20); limb(im, [(218, 128), (240, 72)], c[1], 18); wave(im, 240, 50, skin_ramp(key), f, 1)
    tabletop(im, 112); cup(im, 72, 92, 36, 26); steam(im, 72, 86, f, 16)
    return im


def sitter(im, x, s, hair_long=False, c='ink'):
    """Силуэт в профиль: s=1 смотрит вправо."""
    im.ellipse(x, 52, 17, 20, c); im.poly([(x + s * 14, 46), (x + s * 23, 57), (x + s * 14, 60)], c); im.rect(x - 7, 66, 14, 14, c)
    if hair_long:
        im.ellipse(x - s * 9, 58, 14, 26, c)
    torso(im, x - s * 4, 74, 56, H, c); limb(im, [(x + s * 8, 92), (x + s * 32, 106)], c, 13)


def swiper_3(f):
    im = Img(W, H)
    wall(im, 104)
    im.rect(20, 0, 280, 104, 'ink'); im.rect(24, 0, 272, 100, 'uv'); city(im, 24, 0, 272, 100, f)
    im.rect(44, 14, 232, 86, 'ink'); beach(im, 46, 16, 228, 82, f); tree(im, 66, 86, 54, f); tree(im, 250, 88, 58, f)
    for x in (46, 270):
        im.rect(x, 12, 5, 7, 'white')
    im.poly([(262, 16), (276, 16), (276, 30)], 'white')
    sitter(im, 112, 1); sitter(im, 212, -1, True)
    tabletop(im, 106); cup(im, 160, 94, 36, 24)
    for s in (-1, 1):
        thick(im, [(160 + s * 6, 95), (160 + s * 17, 78)], 'ink', 4); thick(im, [(160 + s * 6, 95), (160 + s * 17, 78)], 'fog', 2)
    y = 70 - f * 3
    for a in range(0, 360, 9):
        t = math.radians(a); px, py = 16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        im.rect(int(160 + px * .75), int(y + py * .75), 2, 2, 'white')
    for x in (94, 204):
        im.rect(x, 109, 24, 6, 'ink'); im.rect(x + 1, 110, 22, 3, 'slate3')
    return im


# ================= Кофейная гуща =================
def candle(im, x, y, f, h=26, lit=True):
    im.ellipse(x, y + 1, 13, 4, 'ink'); im.ellipse(x, y, 12, 3, 'brass'); im.rect(x - 6, y - h, 12, h, 'ink'); im.rect(x - 5, y - h + 1, 10, h - 1, 'paper'); im.rect(x + 2, y - h + 1, 3, h - 1, 'papers'); im.rect(x - 5, y - h + 1, 3, 8 + f % 2, 'white')
    im.vline(x, y - h - 4, y - h, 'ink')
    if lit:
        d = (0, 1, 0, -1)[f]
        im.poly([(x - 5, y - h - 6), (x + d * 2, y - h - 20 - f % 2 * 2), (x + 5, y - h - 6)], 'gold'); im.ellipse(x, y - h - 6, 5, 4, 'gold'); im.poly([(x - 2, y - h - 5), (x + d, y - h - 13), (x + 2, y - h - 5)], 'white')


def den(im, f, light=True):
    im.rect(0, 0, W, H, 'night')
    for x in range(0, W, 26):
        im.rect(x, 0, 14, 110, 'slate1' if not light else 'redd'); im.rect(x + 11, 0, 3, 110, 'ink')
    if light:
        im.dither_rect(0, 0, W, 110, 'ink', 2)


def beads(im, xs, f, y1=H):
    for i, x in enumerate(xs):
        for k, y in enumerate(range(-2, y1, 9)):
            d = int(round(math.sin(f * 1.57 + i * .8) * y / 60))
            im.ellipse(x + d, y, 3, 4, 'ink'); im.ellipse(x + d, y, 2, 3, ('cyan', 'gold', 'redl')[(i + k) % 3]); im.set(x + d - 1, y - 1, 'white')


def fortune_1(f):
    im = Img(W, H)
    den(im, f); glow(im, 214, 50, 80 + f % 2 * 4, 'brass', 104)
    im.rect(0, 100, W, H, 'ink'); im.rect(0, 102, W, H, 'violet')
    for x in range(0, W, 24):
        im.poly([(x, 102), (x + 24, 102), (x + 12, 112)], 'gold')
    for r, n in enumerate((4, 3, 2, 1)):  # пирамида перевёрнутых чашек
        for i in range(n):
            x, y = 112 - (n - 1) * 15 + i * 30, 100 - r * 19
            im.poly([(x - 9, y - 18), (x + 9, y - 18), (x + 14, y), (x - 14, y)], 'ink'); im.poly([(x - 8, y - 17), (x + 8, y - 17), (x + 12, y - 1), (x - 12, y - 1)], 'white'); im.rect(x - 12, y - 4, 25, 3, RIM); im.rect(x + 4, y - 16, 4, 12, 'fog')
    candle(im, 208, 102, f, 36)
    im.rect(230, 74, 72, 26, 'ink'); im.rect(232, 76, 68, 22, 'gold'); im.rect(235, 79, 62, 16, 'night'); text_mid(im, 'ГАДАЮ', 267, 82, 'lamp', 2)
    beads(im, list(range(6, 58, 12)) + [308], f, 118)
    return im


def fortune_2(f):
    im = Img(W, H)
    den(im, f); beads(im, (6, 18, 30, 296, 308), f, 118); glow(im, 90, 60, 90, 'brass')
    b = bust('npc_fortune', talk=f in (0, 2), blink=f == 3)
    im.blit(b, 116, -6); im.rect(116, 121, 128, 60, CLOTH['redd'][1])
    d = (0, 2, 0, -2)[f]
    for s in (-1, 1):
        x = 180 + s * 35
        for r, c in ((7, 'ink'), (6, 'gold'), (3, 'ink')):
            im.ellipse(x + d, 74, r, r + 1, c)
        im.rect(x + d - 1, 80, 3, 6, 'gold'); im.ellipse(x + d * 2, 88, 2, 2, 'yellow')
    im.rect(0, 106, 112, H, 'ink'); im.rect(0, 108, 110, H, 'violet'); candle(im, 66, 112, f, 34)
    palm(im, 236, 98, skin_ramp('npc_fortune'), CLOTH['redd'], (330, 150))
    return im


GROUNDS = 'woodd'


def ground_door(im, c):
    im.rect(140, 32, 42, 64, c); im.rect(145, 37, 32, 59, 'white'); im.poly([(145, 37), (164, 44), (164, 102), (145, 96)], c); im.ellipse(159, 72, 2, 2, 'white')
    for i in range(4):
        thick(im, [(182 + i * 3, 50 + i * 12), (196 + i * 3, 46 + i * 15)], c, 2)
    im.poly([(166, 96), (177, 96), (190, 104), (170, 104)], c)


def ground_beach(im, c):
    thick(im, [(150, 100), (152, 76), (160, 50)], c, 7)
    for dx, dy in ((-30, 12), (30, 12), (-24, -8), (26, -8), (2, -16)):
        thick(im, [(160, 50), (160 + dx * .6, 46 + dy * .3), (160 + dx, 52 + dy)], c, 5)
    im.ellipse(156, 100, 34, 5, c); im.rect(180, 72, 16, 26, c); im.rect(182, 75, 12, 18, 'white')


def ground_office(im, c):
    im.rect(118, 74, 84, 8, c); im.rect(124, 82, 8, 22, c); im.rect(188, 82, 8, 22, c); im.rect(136, 54, 48, 18, c); im.rect(139, 57, 42, 12, 'white'); text_mid(im, 'ВЫ', 162, 58, c, 2); im.rect(146, 72, 28, 2, c)
    im.vline(160, 18, 30, c); im.poly([(155, 28), (166, 28), (176, 42), (145, 42)], c)


def ground_box(im, c):
    im.rect(128, 70, 64, 32, c); im.rect(132, 74, 56, 24, 'white'); im.rect(156, 74, 8, 24, c); thick(im, [(128, 70), (114, 62)], c, 3); thick(im, [(192, 70), (206, 62)], c, 3)
    thick(im, [(160, 70), (160, 38)], c, 4)
    for dx, y in ((-16, 56), (16, 52), (-13, 42), (13, 38), (0, 30)):
        thick(im, [(160, y + 8), (160 + dx * .7, y)], c, 3); im.ellipse(160 + dx, y, 8, 5, c)


def ground_mug(im, c):
    for x, y, w, h, i in ((156, 38, 66, 62, c), (156, 52, 40, 38, c), (156, 64, 18, 18, c)):
        im.ellipse(x + w / 2 + 3, y + h * .48, w * .19, h * .27, i); im.ellipse(x + w / 2 + 3, y + h * .48, w * .19 - 4, h * .27 - 4, 'white')
        im.rect(x - w / 2, y, w, h, i); im.rect(x - w / 2 + 4, y + 4, w - 8, h - 8, 'white')


def fortune_3a(f, draw):
    im = Img(W, H, 'redd')
    for x in range(-20, W, 40):
        for y in range(0, H, 40):
            im.poly([(x + 20, y), (x + 40, y + 20), (x + 20, y + 40), (x, y + 20)], 'red')
    glow(im, 160, 64, 158 + f % 2 * 6, 'brass')
    im.ellipse(262, 66, 28, 20, 'ink'); im.ellipse(262, 66, 26, 18, 'white'); im.ellipse(260, 66, 14, 9, 'red')
    im.ellipse(160, 68, 92, 66, 'ink'); im.ellipse(160, 66, 90, 64, 'white'); im.ellipse(160, 66, 86, 60, RIM); im.ellipse(160, 66, 81, 56, 'fog'); im.ellipse(162, 68, 76, 52, 'white')
    k = 7
    for _ in range(150):  # крупинки гущи по стенкам
        k = (k * 1103515245 + 12345) % 2147483648
        a = math.radians((k >> 8) % 360); r = 1 - ((k >> 18) % 100) / 620
        im.rect(int(161 + 74 * r * math.cos(a)), int(67 + 50 * r * math.sin(a)), 2 + k % 2, 2, 'woodd' if k % 3 else 'wood')
    draw(im, GROUNDS)
    for i in range(5):
        k = (k * 1103515245 + 12345 + f * 977) % 2147483648
        im.rect(120 + (k >> 9) % 84, 28 + (k >> 15) % 78, 2, 2, 'gold')
    return im


def fortune_3b(f):
    im = Img(W, H)
    den(im, f, False); beads(im, (6, 18, 296, 308), f, 118)
    b = bust('npc_fortune', eyeshape='narrow'); im.blit(b, 104, -2); im.rect(104, 125, 128, 60, CLOTH['redd'][1])
    sk = skin_ramp('npc_fortune')
    if f == 3:
        im.ellipse(184, 52, 8, 5, sk[2]); im.hline(178, 190, 53, 'ink')
    im.ellipse(154, 66, 33, 29, 'ink'); im.ellipse(154, 66, 31, 27, 'white'); im.ellipse(158, 70, 26, 22, 'fog'); im.ellipse(152, 64, 25, 21, 'white')  # чашка донышком к нам
    im.ellipse(152, 64, 15, 12, 'mist'); im.ellipse(152, 64, 13, 10, 'white'); thick(im, [(126, 76), (136, 88), (154, 94), (174, 90)], RIM, 3)
    fist(im, 122, 84, sk, CLOTH['redd'], (84, 146), cuff=None)
    im.rect(236, 106, 90, H, 'ink'); im.rect(238, 108, 90, H, 'violet'); candle(im, 262, 112, f, 34, False)
    for i in range(46):
        im.rect(int(262 + 5 * math.sin(i * .22 + f * 1.57) * (i / 40)), 72 - i, 3 if i < 24 else 2, 1, 'fog' if i < 24 else 'mist')
    return im


SHOTS = [
    ('eve-change-1', change_1, True), ('eve-change-2', change_2, False), ('eve-change-3a', change_3a, False), ('eve-change-3b', change_3b, False),
    ('eve-mic-1', mic_1, False), ('eve-mic-2', mic_2, False), ('eve-mic-3a', mic_3a, False), ('eve-mic-3b', mic_3b, True),
    ('eve-class-1', class_1, False), ('eve-class-2', class_2, False), ('eve-class-3a', class_3a, False), ('eve-class-3b', class_3b, False),
    ('eve-recog-1', recog_1, False), ('eve-recog-2', recog_2, False), ('eve-recog-3a', recog_3a, False), ('eve-recog-3b', recog_3b, True),
    ('eve-swiper-1-f', lambda f, skin='1': swiper_1(f, 'npc_match_f', skin), True), ('eve-swiper-1-m', lambda f, skin='1': swiper_1(f, 'npc_match_m', skin), True),
    ('eve-swiper-2-f', lambda f: swiper_2(f, 'npc_match_f'), False), ('eve-swiper-2-m', lambda f: swiper_2(f, 'npc_match_m'), False), ('eve-swiper-3', swiper_3, False),
    ('eve-fortune-1', fortune_1, False), ('eve-fortune-2', fortune_2, False), ('eve-fortune-3b', fortune_3b, False),
] + [('eve-fortune-3a-' + k, (lambda d: lambda f: fortune_3a(f, d))(d), False) for k, d in (('door', ground_door), ('beach', ground_beach), ('office', ground_office), ('box', ground_box), ('mug', ground_mug))]
