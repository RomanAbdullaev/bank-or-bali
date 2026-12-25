"""Обеденные кат-сцены: улица у банка (docs/lunch-scenes.md, сцены 20–25)."""
import math

from lunch_kit import *  # noqa: F401,F403
from lunch_smoke import dino, pigeon  # noqa: F401
from lunch_wc import badge, hall, heart  # noqa: F401


def hands_logo(im, x, y, k=1, apart=0):
    """Рукопожатие — знак банка."""
    im.rect(x - (13 + apart) * k, y, 11 * k, 5 * k, 'gold'); im.rect(x + (2 + apart) * k, y, 11 * k, 5 * k, 'brass')
    if not apart:
        im.rect(x - 5 * k, y - k, 10 * k, 7 * k, 'lamp'); im.rect(x - 4 * k, y + k, 8 * k, k, 'brass'); im.rect(x - 4 * k, y + 3 * k, 8 * k, k, 'brass')
    else:
        im.rect(x - (4 + apart) * k, y - k, 4 * k, 3 * k, 'lamp'); im.rect(x + apart * k, y - k, 4 * k, 3 * k, 'lamp')


def facade(im, y1=100, sign=True, lit=()):
    """Фасад ЧестноБанка."""
    im.rect(0, 0, W, y1, 'slate2')
    for y in range(0, y1, 14):
        im.hline(0, W - 1, y, 'slate1')
    for i, x in enumerate(range(12, W, 52)):
        im.rect(x, 30, 32, 44, 'ink'); im.rect(x + 2, 32, 28, 40, 'lamp' if i in lit else 'slate3'); im.vline(x + 16, 32, 71, 'ink'); im.rect(x - 2, 74, 36, 3, 'slate4')
    if sign:
        im.rect(84, 3, 152, 20, 'ink'); im.rect(86, 5, 148, 16, 'night'); text(im, 'ЧЕСТНОБАНК', 122, 8, 'phos', 2); hands_logo(im, 103, 10)


def ground(im, y=100, f=0):
    im.rect(0, y, W, H - y, 'slate3'); im.rect(0, y, W, 2, 'ink'); im.rect(0, y + 2, W, 4, 'slate4')
    for x, yy, r in ((60, y + 22, 30), (262, y + 14, 34)):
        im.ellipse(x, yy, r, 5, 'slate4'); im.ellipse(x - 3, yy - 1, r * .7, 3, 'mist'); im.ellipse(x + (f * 7) % 20 - 10, yy, 4 + f, 1 + f // 2, 'fog')


def bench(im, x, y, w=150):
    for k in (0, 9):
        im.rect(x, y - 30 + k, w, 7, 'ink'); im.rect(x + 1, y - 29 + k, w - 2, 5, 'woodl'); im.rect(x + 1, y - 29 + k, w - 2, 1, 'brass')
    for q in (x + 10, x + w - 16):
        im.rect(q, y - 32, 6, 58, 'ink'); im.rect(q + 1, y - 31, 4, 56, 'slate1')
    im.rect(x - 4, y, w + 8, 9, 'ink'); im.rect(x - 3, y + 1, w + 6, 7, 'woodl'); im.rect(x - 3, y + 1, w + 6, 2, 'brass')


# ================= Долг за шаурму =================
ZS, ZC = skin_ramp('npc_zaven'), CLOTH['white']


def spit(im, x, y, f):
    im.rect(x - 1, y - 6, 3, 74, 'fog')
    for k in range(6):
        r = 17 - k * 1.6 + (k + f) % 2 * 1.5
        blob(im, x, y + 4 + k * 9, r + 1, 7, ('2a191c',) * 4); blob(im, x, y + 4 + k * 9, r, 6, MEAT)
        im.hline(int(x - r * .5), int(x - r * .1), y + 2 + k * 9, 'gold')


def zaven_1(f):
    """Ларёк с тёплым окном, вертел, Завен приветливо машет ножом."""
    im = Img(W, H)
    facade(im, 100, False); ground(im, 100, f); drops(im, f, 'slate4', 90, 100)
    im.rect(44, 0, 236, 180, 'ink'); im.rect(47, 0, 230, 180, 'redd'); im.rect(60, 18, 204, 80, 'ink'); im.rect(63, 20, 198, 78, 'gold'); im.dither_rect(63, 20, 198, 78, 'lamp', 2)
    spit(im, 92, 30, f); steam(im, 86, 34, f, 20); steam(im, 100, 32, (f + 2) % 4, 20)
    behind(im, bust('npc_zaven', talk=f in (0, 2), mouth='smile'), 106, -8, 100)
    for i, x in enumerate(range(40, 284, 18)):
        im.poly([(x, 0), (x + 18, 0), (x + 18, 14), (x + 9, 19), (x, 14)], 'red' if i % 2 else 'white')
    im.rect(38, 98, 248, 10, 'ink'); im.rect(40, 99, 244, 7, 'woodl'); im.rect(40, 99, 244, 2, 'brass'); text_mid(im, 'ШАУРМА', 162, 116, 'lamp', 3)
    d = (0, 5, 0, -5)[f]
    sleeve_to(im, (220, 98), (250, 104), ZC); knife(im, (252 + d, 10), (246, 58)); fist(im, 246, 62, ZS, ZC, (254, 106), flip=True, cuff=None)
    return im


def zaven_2(f):
    """Тетрадь долгов, палец на строчке «банк, в пальто»."""
    im = Img(W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')
    im.poly([(44, 6), (252, 2), (260, 180), (40, 180)], 'ink'); im.poly([(46, 8), (250, 4), (257, 180), (43, 180)], 'paper'); im.line(82, 8, 80, 179, 'redl')
    for y in range(22, 180, 14):
        im.hline(46, 252, y, 'papers')
    text(im, 'ДОЛГИ', 128, 10, 'redd', 2)
    for i, (a, b) in enumerate((('ТОЛИК', '200'), ('ЛЕША', '80'), ('БАНК — ПАЛЬТО', '120'), ('ФИЛ', '1000'))):
        y = 30 + i * 21
        text(im, a, 90, y, 'red' if i == 2 else 'ink', 2); text(im, b, 218, y, 'red' if i == 2 else 'ink', 2)
        if i in (0, 1):
            im.rect(86, y + 5, 150, 2, 'uv')
    im.ellipse(64, 40, 13, 9, 'brass'); im.ellipse(64, 40, 10, 6, 'paper')
    d = (0, 1, 0, -1)[f]
    limb(im, [(330, 150), (276, 112)], 'ink', 38); limb(im, [(330, 150), (276, 112)], ZC[1], 36)
    blob(im, 256, 104 + d, 20, 15, (ZS[4],) * 4); blob(im, 256, 104 + d, 19, 14, ZS)
    finger(im, (190, 90 + d), (246, 98 + d), ZS, 12)
    for k in range(3):
        blob(im, 242 + k * 4, 104 + d + k * 6, 9, 5, (ZS[4],) * 4); blob(im, 242 + k * 4, 104 + d + k * 6, 8, 4, ZS)
    return im


def rays(im, cx, cy, f, c, n=16):
    for k in range(n):
        a = math.radians(k * 360 / n + f * 5)
        im.poly([(cx, cy), (cx + 280 * math.cos(a), cy + 280 * math.sin(a)), (cx + 280 * math.cos(a + math.pi / n), cy + 280 * math.sin(a + math.pi / n))], c)


def zaven_3a(f):
    """Строчка вычеркнута, Завен сияет."""
    im = Img(W, H, 'brass')
    rays(im, 160, 56, f, 'gold')
    spit(im, 48, 22, f)
    for i, (x, y) in enumerate(((22, 24), (76, 20), (20, 74), (80, 78))):
        star(im, x, y, 2 + (f + i) % 4, 'white')
    behind(im, bust('npc_zaven', mouth='grin', blink=f == 2), 96, -14, 100)
    im.rect(0, 98, W, 82, 'ink'); im.rect(0, 100, W, 80, 'woodl'); im.rect(0, 100, W, 2, 'brass')
    im.poly([(214, 50), (300, 42), (308, 104), (222, 112)], 'ink'); im.poly([(216, 52), (298, 44), (305, 102), (224, 110)], 'paper')
    text(im, 'ПАЛЬТО', 232, 66, 'red', 2); thick(im, [(228, 74), (228 + 18 * (f + 1), 74 - 2 * (f + 1))], 'uv', 3)
    text(im, 'ДОЛГ', 240, 88, 'slate4', 2)
    sleeve_to(im, (212, 98), (206, 116), ZC); fist(im, 228, 104, ZS, ZC, (196, 124), cuff=None)
    return im


def zaven_3b(f):
    """Мимо идёт усатый двойник в таком же пальто; Завен хлопает себя по лбу."""
    im = Img(W, H)
    facade(im, 100, False); ground(im, 100, f)
    im.rect(0, 0, 150, 180, 'ink'); im.rect(0, 0, 147, 180, 'redd'); im.rect(0, 14, 136, 84, 'ink'); im.rect(0, 16, 133, 82, 'gold'); im.dither_rect(0, 16, 133, 82, 'lamp', 2)
    behind(im, bust('npc_zaven', blink=True, talk=f in (0, 2)), 2, -8, 100)
    for i, x in enumerate(range(-8, 150, 18)):
        im.poly([(x, 0), (x + 18, 0), (x + 18, 12), (x + 9, 17), (x, 12)], 'red' if i % 2 else 'white')
    im.rect(0, 98, 152, 9, 'ink'); im.rect(0, 99, 150, 6, 'woodl')
    fist(im, 72, 24 + (0, 3, 0, 0)[f], ZS, ZC, (120, 92), flip=True, cuff=None)
    sleeve_to(im, (112, 94), (122, 90), ZC)
    # двойник в пальто
    x = 236 + f * 2; d = f % 2
    torso(im, x, 60 + d, 74, 150, 'ink'); torso(im, x, 61 + d, 72, 149, 'slate4'); im.vline(x, 74, 148, 'slate2'); im.rect(x - 34, 149, 26, 31, 'night'); im.rect(x + 6, 149, 26, 31, 'night')
    m = shrink(portrait(dict(traits.single(dict(NAMED['courier'], hat=None, skin='1', hair='dark', style='short', mustache=True, cloth='slate4', collar='shirt', mouth='flat'), 'npc_double'), facial='handlebar')), (20, 0, 88, 96), 60, 65)
    im.blit(m, x - 30, 3 + d)
    for s in (-1, 1):
        limb(im, [(x + s * 34, 78), (x + s * 40, 116)], 'ink', 18); limb(im, [(x + s * 34, 78), (x + s * 40, 116)], 'slate4', 16)
    for k in range(3):
        im.hline(x - 62 + k * 3, x - 48, 70 + k * 12, 'fog')
    return im


def zaven_3c(f):
    """В каждом окне по коллеге, внизу — маленький Завен с поднятыми руками."""
    im = Img(W, H, 'slate2')
    for y in range(0, 90, 14):
        im.hline(0, W - 1, y, 'slate1')
    ks = ('npc_lesha', 'npc_rimma', 'npc_kirill', 'npc_tolik', 'valya', 'npc_snezh')
    for i, k in enumerate(ks):
        x = 6 + i * 53
        im.rect(x, 14, 44, 50, 'ink'); im.rect(x + 2, 16, 40, 46, 'lamp')
        p = shrink(bust(k, blink=(f == i % 4), eyeshape='big'), (12, 0, 104, 110), 40, 42); im.blit(p, x + 2, 20); im.rect(x - 2, 62, 48, 5, 'slate4')
    ground(im, 90, f)
    j = (0, -2, 0, -2)[f]
    torso(im, 160, 88 + j, 34, 124, 'ink'); torso(im, 160, 89 + j, 32, 123, 'white')
    p = shrink(bust('npc_zaven', talk=True), (20, 0, 88, 96), 30, 32); im.blit(p, 145, 62 + j)
    for s in (-1, 1):
        limb(im, [(160 + s * 15, 98 + j), (160 + s * 28, 84 + j), (160 + s * 26, 70 + j)], 'ink', 9); limb(im, [(160 + s * 15, 98 + j), (160 + s * 28, 84 + j), (160 + s * 26, 70 + j)], 'white', 7); im.ellipse(160 + s * 26, 67 + j, 5, 5, ZS[1])
    for k in range(3):
        im.line(112 - k * 6, 74 + k * 6, 104 - k * 6, 70 + k * 6, 'redl'); im.line(208 + k * 6, 74 + k * 6, 216 + k * 6, 70 + k * 6, 'redl')
    text_mid(im, 'Э!', 226, 84, 'red', 3) if f % 2 else text_mid(im, 'Э!', 96, 84, 'red', 3)
    return im


# ================= Философ с лавочки =================
BS = skin_ramp('npc_bum')


def deer_hat(im, x, y, k=1.0):
    """Шапка с оленями на портрет: x — середина, y — низ отворота."""
    im.ellipse(x, y - 14 * k, 34 * k + 1, 24 * k + 1, 'ink'); im.ellipse(x, y - 14 * k, 34 * k, 24 * k, 'green'); im.rect(x - 38 * k - 1, y - 11 * k - 1, 76 * k + 2, 14 * k + 2, 'ink'); im.rect(x - 38 * k, y - 11 * k, 76 * k, 14 * k, 'greend')
    for i in range(-2, 3):
        a, b = x + i * 14 * k, y - 21 * k
        im.rect(a - 3 * k, b, 7 * k, max(1, 3 * k), 'white'); im.rect(a - 3 * k, b, max(1, k), 7 * k, 'white'); im.rect(a + 3 * k, b, max(1, k), 7 * k, 'white'); im.rect(a + 3 * k, b - 4 * k, max(1, 2 * k), 4 * k, 'white')
    im.ellipse(x, y - 38 * k, 7 * k + 1, 6 * k + 1, 'ink'); im.ellipse(x, y - 38 * k, 7 * k, 6 * k, 'white')


def bum_1(f):
    """Лавочка, философ, голуби вокруг, как ученики."""
    im = Img(W, H)
    facade(im, 92, True, (4,)); ground(im, 92, f); drops(im, f, 'slate4', 70, 92)
    bench(im, 86, 96, 148)
    b = Img(128, 128); b.blit(bust('npc_bum', blink=f == 3), 0, 0); deer_hat(b, 64, 34)
    im.blit(shrink(b, (0, 0, 128, 128), 82, 82), 100, 14)
    im.rect(82, 96, 156, 9, 'ink'); im.rect(83, 97, 154, 7, 'woodl'); im.rect(83, 97, 154, 2, 'brass')
    for i, (x, y) in enumerate(((36, 104), (74, 122), (128, 124), (188, 124), (246, 122), (286, 104))):
        pigeon(im, x, y - 6, f + i, x > 150)
    return im


def bum_2(f):
    """Крупно: в глазах вывеска банка; рука смахивает воду с места рядом."""
    im = Img(W, H)
    facade(im, 112, False); im.dither_rect(0, 0, W, 112, 'slate1', 2)
    im.blit(bust('npc_bum', talk=f in (0, 2), eyeshape='big'), 26, -4); deer_hat(im, 90, 30)
    for x in (77, 103):  # отражение вывески
        im.rect(x - 2, 45, 4, 2, 'phos')
    im.rect(0, 108, W, 72, 'ink'); im.rect(0, 110, W, 30, 'woodl'); im.rect(0, 110, W, 2, 'brass'); im.rect(0, 140, W, 4, 'ink'); im.rect(0, 144, W, 36, 'woodl')
    d = (0, 12, 22, 10)[f]
    for i in range(7):
        im.ellipse(190 + i * 18, 118 + i % 2 * 8, 6, 2, 'cyan')
    im.rect(186, 112, 40 + d, 18, 'brass')
    sleeve_to(im, (128, 104), (150, 116), CLOTH['woodl']); fist(im, 214 + d, 104, BS, CLOTH['woodl'], (146, 116), cuff='wood')
    for k in range(4):
        im.ellipse(240 + d + k * 7, 98 - k * 5 + (f * 3) % 7, 2, 2, 'cyan')
    return im


def bum_3a(f):
    """Монета на ладони; в луже человек, у которого лицо сползает, как маска."""
    im = Img(W, H, 'slate3')
    for y in range(0, H, 14):
        im.hline(0, W - 1, y, 'slate2')
    im.ellipse(220, 66, 96, 60, 'slate2'); im.ellipse(220, 66, 93, 57, 'cyan'); im.ellipse(220, 66, 84, 50, 'mist')
    sh = lambda y: (0, 1, 2, 1)[(y // 6 + f) % 4]
    p = Img(W, H)
    torso(p, 220, 90, 84, 112, 'slate2'); p.ellipse(220, 56, 22, 28, 'slate3')
    m = shrink(bust('npc_classmate', sunglasses=False, eyes='wide'), (28, 14, 72, 78), 46, 50)
    for y in range(180):
        for x in range(W):
            q = p.get(x, y)
            if q is not None and (x - 220) ** 2 / 84 ** 2 + (y - 66) ** 2 / 50 ** 2 < 1:
                im.set(x + sh(y), y, q)
    for y in range(m.h):
        for x in range(m.w):
            q = m.get(x, y)
            if q is not None and ((x - 23) / 20) ** 2 + ((y - 25) / 25) ** 2 < 1:
                im.set(212 + x + sh(y) + y // 7, 46 + y - x // 5, q)
    im.line(204, 40, 240, 44, 'ink')
    palm(im, 74, 96, BS, CLOTH['woodl'], (-10, 140), flip=True)
    blob(im, 72, 89, 12, 8, ('2a191c',) * 4); blob(im, 72, 88, 11, 7, HAIR['blond']); star(im, 80, 82, 2 + f % 3, 'white')
    return im


def bum_3b(f):
    """Небо над лавочкой разлиновано на банковские ячейки; одна светится."""
    im = Img(W, H, 'uv')
    for r in range(4):
        for c in range(9):
            x, y = c * 36 - 2, r * 24 - 2
            im.rect(x, y, 35, 23, 'night'); im.rect(x + 1, y + 1, 33, 21, ('uv', 'blue', 'uv', 'violet')[(r * 3 + c) % 4]); im.rect(x + 3, y + 3, 29, 1, 'cyan'); im.ellipse(x + 26, y + 12, 2, 2, 'gold'); im.rect(x + 8, y + 10, 9, 4, 'night')
    x, y = 5 * 36 - 2, 24 - 2
    for r, k in ((44, 5), (32, 3), (24, 2)):
        for yy in range(y + 11 - r, y + 11 + r):
            for xx in range(x + 17 - r, x + 17 + r):
                if (xx - x - 17) ** 2 + (yy - y - 11) ** 2 < r * r and (xx + yy * 2) % k == 0:
                    im.set(xx, yy, 'lamp')
    im.rect(x, y, 35, 23, 'white' if f == 2 else 'lamp'); im.poly([(x + 35, y), (x + 50, y - 5), (x + 50, y + 27), (x + 35, y + 23)], 'ink'); im.poly([(x + 36, y + 1), (x + 48, y - 3), (x + 48, y + 24), (x + 36, y + 21)], 'blue')
    star(im, x + 17, y + 11, 3 + f, 'gold')
    im.rect(0, 94, W, 86, 'night'); bench(im, 90, 112, 140)
    shade(im, 136, 62, 52, 'ink', 114); im.ellipse(136, 64, 13, 7, 'ink'); shade(im, 190, 66, 50, 'ink', 114)
    im.rect(86, 112, 148, 9, 'ink'); im.rect(87, 113, 146, 7, 'woodl')
    return im


def bum_3c(f):
    """Из-за спины философа: герой уходит к дверям банка; рядом пустое сухое место."""
    im = Img(W, H)
    facade(im, 86); ground(im, 86, f)
    im.rect(196, 28, 56, 60, 'ink'); im.rect(199, 31, 50, 57, 'lamp'); im.vline(224, 31, 87, 'ink')
    x = 224; s = f % 2
    im.ellipse(x, 48, 7, 8, 'ink'); torso(im, x, 55, 28, 82, 'ink'); im.rect(x - 9, 80, 7, 15 - s * 2, 'ink'); im.rect(x + 2, 80, 7, 13 + s * 2, 'ink')
    drops(im, f, 'mist', 120, 130)
    im.rect(0, 112, W, 68, 'ink')
    for k in range(4):
        im.rect(0, 114 + k * 17, W, 14, 'woodl'); im.rect(0, 114 + k * 17, W, 2, 'brass')
    back(im, 84, 26, 122, HAIR['grey'], CLOTH['woodl'], bottom=H); deer_hat(im, 84, 58, .84)
    im.rect(180, 110, 92, 20, 'brass'); im.rect(180, 110, 92, 3, 'gold')
    return im


# ================= Голодный банкомат =================
def atm(im, x, y, w=150, h=126, mood='open', f=0, screen='БАЛАНС'):
    """Банкомат-лицо: два огонька и щель."""
    im.rect(x - 3, y - 3, w + 6, h + 6, 'ink'); im.rect(x, y, w, h, 'slate4'); im.rect(x, y, w, 4, 'mist'); im.rect(x, y, 4, h, 'mist'); im.rect(x + w - 8, y + 4, 8, h - 4, 'slate3')
    im.rect(x + 14, y + 50 - 40, w - 28, 16, 'ink'); im.rect(x + 16, y + 12, w - 32, 12, 'night'); text_mid(im, screen, x + w // 2 + 1, y + 16, 'phos')
    for s in (-1, 1):
        ex = x + w // 2 + s * 32; ey = y + 46
        im.ellipse(ex, ey, 14, 12, 'ink')
        if mood == 'squint':
            im.ellipse(ex, ey, 12, 10, 'greend'); im.rect(ex - 13, ey - 11, 26, 11, 'slate4'); im.rect(ex - 12, ey, 24, 3, 'phos'); im.rect(ex - 13, ey - 1, 26, 2, 'ink')
        elif mood == 'sorry':
            im.ellipse(ex, ey, 12, 10, 'phos'); im.ellipse(ex, ey + 4, 5, 5, 'ink'); im.poly([(ex - 14, ey - 12), (ex + 14, ey - 12), (ex + (14 if s < 0 else -14), ey - 8), (ex + (-14 if s < 0 else 14), ey + 1)], 'slate4')
        else:
            on = not (mood == 'blink' and f == 2)
            im.ellipse(ex, ey, 12, 10, 'phos' if on else 'greend'); im.ellipse(ex - 3, ey - 3, 4, 3, 'white' if on else 'green')
    im.rect(x + 28, y + 72, w - 56, 15, 'ink'); im.rect(x + 31, y + 75, w - 62, 9, 'night')
    im.rect(x + w // 2 - 24, y + 98, 48, 22, 'ink')
    for k in range(6):
        im.rect(x + w // 2 - 21 + k % 3 * 15, y + 101 + k // 3 * 9, 12, 7, 'fog')


def card(im, x, y, w=60, h=30, tilt=0):
    im.poly([(x - 1, y - 1), (x + w + 1, y - 1 + tilt), (x + w + 1, y + h + 1 + tilt), (x - 1, y + h + 1)], 'ink'); im.poly([(x, y), (x + w, y + tilt), (x + w, y + h + tilt), (x, y + h)], 'redl')
    im.rect(x + 7, y + 8, 11, 8, 'gold'); im.rect(x + 7, y + h - 8, w - 22, 3, 'white')


def bankwall(im):
    im.rect(0, 0, W, H, 'slate2')
    for y in range(0, H, 18):
        im.hline(0, W - 1, y, 'slate1')
        for x in range((y // 18 % 2) * 24, W, 48):
            im.vline(x, y, y + 17, 'slate1')


def atm_1(f):
    """Банкомат похож на лицо; карта наполовину внутри."""
    im = Img(W, H)
    bankwall(im); atm(im, 85, 10, mood='blink', f=f)
    d = (0, -2, -4, -2)[f]
    im.rect(133, 90, 54, 30 + d, 'ink'); im.rect(135, 90, 50, 28 + d, 'redl'); im.rect(141, 104 + d, 11, 8, 'gold')
    drops(im, f, 'mist', 60, 130)
    return im


def atm_2(f):
    """«Спасибо, было вкусно»."""
    im = Img(W, H, 'slate4')
    im.rect(24, 4, 272, 66, 'ink'); im.rect(28, 8, 264, 58, 'night')
    for y in range(9, 66, 3):
        im.hline(28, 291, y, 'greend')
    text_mid(im, 'СПАСИБО', 162, 16, 'phos', 4); text_mid(im, 'БЫЛО ВКУСНО', 162, 46, 'phos', 3)
    for x in (54, 266):
        im.ellipse(x, 94, 17, 15, 'ink'); im.ellipse(x, 94, 15, 13, 'phos' if f != 2 else 'greend'); im.ellipse(x - 4, 90, 5, 4, 'white' if f != 2 else 'green')
    im.rect(84, 84, 152, 26, 'ink'); im.rect(88, 88, 144, 18, 'night')
    w = (0, 14, 26, 10)[f]
    im.ellipse(130 + w, 106, 19, 7, 'redd'); im.ellipse(130 + w, 104, 16, 5, 'redl')
    return im


def atm_3a(f):
    """Герой с трубкой оброс паутиной; за спиной день сменился вечером."""
    im = Img(W, H, 'cyan')
    im.rect(160, 0, 160, H, 'uv'); im.ellipse(62, 34, 17, 17, 'yellow'); im.ellipse(262, 32, 15, 15, 'paper'); im.ellipse(269, 28, 13, 13, 'uv')
    for x, y in ((196, 22), (222, 58), (296, 60), (300, 14), (184, 74)):
        star(im, x, y, 1 + (f + x) % 2, 'white')
    for i, x in enumerate(range(0, W, 40)):
        h = 26 + (i * 17) % 30
        im.rect(x, 116 - h, 38, h + 64, 'slate4' if x < 160 else 'night')
        for k in range(3):
            im.rect(x + 6 + k * 10, 122 - h, 5, 6, 'fog' if x < 160 else 'lamp')
    im.dither_rect(152, 0, 16, 116, 'violet', 2)
    shade(im, 160, 26, 118, 'ink'); limb(im, [(206, 110), (212, 84), (190, 60)], 'ink', 18); im.rect(180, 36, 12, 34, 'ink'); im.rect(182, 38, 8, 30, 'redl')
    c = 'fog'
    for a, b in (((134, 36), (84, 4)), ((132, 60), (70, 60)), ((110, 92), (56, 120)), ((186, 30), (232, 2)), ((214, 96), (266, 118))):
        im.line(a[0], a[1], b[0], b[1], c)
    for k in range(4):
        t = k / 4 + .2
        im.line(int(134 - 50 * t), int(36 - 32 * t), int(132 - 62 * t), 60, c); im.line(int(132 - 62 * t), 60, int(110 - 54 * t), int(92 + 28 * t), c)
    y = 60 + (0, 6, 10, 5)[f]
    im.vline(96, 30, y, c); im.ellipse(96, y + 3, 4, 4, 'ink'); im.line(90, y, 102, y + 6, 'ink'); im.line(90, y + 6, 102, y, 'ink')
    return im


def atm_3b(f):
    """Карта вылетает, из-за угла бежит Толик с фонариком."""
    im = Img(W, H)
    bankwall(im); atm(im, 6, 10, 126, 126, 'open')
    im.poly([(214, 84), (120, 20), (120, 124)], 'lamp') if f % 2 == 0 else None
    d = (0, 12, 24, 34)[f]
    card(im, 96 + d, 66 - d, 46, 24, -8)
    for k in range(3):
        im.line(80 + d // 2, 84 - k * 6 - d // 2, 90 + d, 82 - k * 6 - d, 'white')
    im.rect(296, 0, 24, H, 'ink'); im.rect(299, 0, 21, H, 'slate3')
    j = (0, -4, 0, -4)[f]
    im.blit(bust('npc_tolik', talk=True, eyeshape='big', brow='thick'), 190, -8 + j)
    im.rect(190, 118, 106, 62, 'night')
    fist(im, 226, 88 + j, skin_ramp('npc_tolik'), CLOTH['night'], (250, 126), flip=True, cuff=None); thick(im, [(208, 84 + j), (232, 90 + j)], 'ink', 14); thick(im, [(210, 85 + j), (230, 90 + j)], 'redl', 10); im.ellipse(207, 84 + j, 6, 9, 'white')
    return im


def atm_3c(f):
    """Фонтан купюр, глаза-огоньки виновато опущены."""
    im = Img(W, H)
    bankwall(im); atm(im, 85, 10, mood='sorry', screen='ПРОСТИ')
    for i in range(10):
        t = ((i * 3 + f * 2) % 8) / 8
        s = -1 if i % 2 else 1
        x = 160 + s * (56 * min(1, t * 6) + t * (52 + i * 6)); y = 84 - 70 * math.sin(math.pi * min(1, t * 1.05)) * (.5 + i % 3 * .25) + t * 30
        bill(im, int(x) - 17, int(y) - 8, 34, 17, (i % 3 - 1) * 4)
    card(im, 136, 96, 48, 22)
    return im


def atm_3d(f):
    """Банкомат в темноте, огоньки сыто прищурены."""
    im = Img(W, H)
    bankwall(im); atm(im, 85, 10, mood='squint', screen='ЗЗЗ')
    for y in range(H):
        for x in range(W):
            q = im.get(x, y)
            if q not in (rgb('phos'), rgb('greend')) and ((x + y) % 2 == 0 or not (80 < x < 240)):
                im.set(x, y, 'night')
    for k in range(3):
        a = (f + k) % 4
        text(im, 'УР', 246 + k * 14, 76 - k * 20 - a, 'phos' if a < 2 else 'greend', 1 + k % 2)
    return im


# ================= Т-Коин =================
FS, FC = skin_ramp('npc_fil'), CLOTH['yellow']


def chart(im, x, y, w, h, up=True, f=0):
    im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, 'white'); text(im, 'Т-КОИН', x + 5, y + 5, 'ink', 2)
    p = [(0, .92), (.2, .8), (.32, .86), (.5, .56), (.62, .64), (.86, .1), (1.0, -.25)]
    pts = [(x + a * w, y + (b if up else 1 - b * .75 - .1) * h) for a, b in p]
    thick(im, pts, 'green' if up else 'red', 4)
    if up:
        im.poly([(pts[-1][0] - 7, pts[-1][1] + 4), (pts[-1][0] + 6, pts[-1][1] - 9), (pts[-1][0] + 8, pts[-1][1] + 8)], 'green')


def tcoin(im, x, y, r, sq=1.0):
    im.ellipse(x, y, r * sq + 1, r + 1, 'ink'); im.ellipse(x, y, max(1, r * sq), r, 'gold')
    if sq > .5:
        im.ellipse(x, y, r * sq * .78, r * .78, 'yellow'); im.rect(x - r * .4 * sq, y - r * .45, r * .85 * sq, max(1, r * .2), 'woodd'); im.rect(x - max(1, r * .12), y - r * .45, max(2, r * .24), r * .95, 'woodd')


def fil_1(f):
    """Складной столик, график уходит за край листа."""
    im = Img(W, H)
    facade(im, 100, False); ground(im, 100, f); drops(im, f, 'slate4', 90, 100)
    chart(im, 200, 34, 92, 62, True)
    behind(im, bust('npc_fil', talk=f in (0, 2)), 56, -14, 104)
    sleeve_to(im, (68, 100), (44, 104), FC); fist(im, 36, 62 + (0, -4, 0, 4)[f], FS, FC, (42, 104), cuff=None)
    im.rect(24, 102, 200, 9, 'ink'); im.rect(26, 103, 196, 6, 'redl'); im.line(50, 111, 90, 179, 'ink'); im.line(90, 111, 50, 179, 'ink'); im.line(160, 111, 200, 179, 'ink'); im.line(200, 111, 160, 179, 'ink')
    for i, x in enumerate((150, 170, 190)):
        for k in range(i + 2):
            im.ellipse(x, 100 - k * 5, 9, 4, 'ink'); im.ellipse(x, 99 - k * 5, 8, 3, 'gold')
    return im


def fil_2(f):
    """В очках крутятся монеты, рука на плече героя."""
    im = Img(W, H)
    facade(im, H, False); im.dither_rect(0, 0, W, H, 'slate1', 2)
    im.blit(bust('npc_fil', sunglasses=False, mouth='grin', talk=f in (0, 2)), 40, -8); im.rect(40, 119, 130, 61, FC[1])
    sq = (1, .6, .15, .6)[f]
    for x in (90, 118):
        im.ellipse(x, 47, 14, 14, 'ink'); im.ellipse(x, 47, 12, 12, 'night'); tcoin(im, x, 47, 9, sq)
    im.rect(102, 45, 5, 3, 'ink')
    torso(im, 268, 72, 128, H, 'ink'); torso(im, 268, 74, 124, H, HERO_SLEEVE[1]); im.ellipse(268, 42, 26, 32, 'ink'); im.rect(256, 64, 24, 14, 'ink')
    sleeve_to(im, (146, 104), (168, 112), FC); fist(im, 222, 88, FS, FC, (164, 116), cuff=None)
    return im


def fil_3a(f, skin='1'):
    """Купюры уходят в поясную сумку, взамен — фантик с буквой «Т»."""
    im = Img(W, H, FC[1])
    for y in range(0, H, 22):
        im.hline(0, W - 1, y, FC[2]); im.hline(0, W - 1, y + 1, FC[0])
    im.rect(154, 0, 12, H, 'ink'); im.rect(156, 0, 8, H, 'fog')
    im.rect(0, 74, W, 14, 'ink'); im.rect(0, 76, W, 10, 'slate2')
    d = (0, 6, 12, 18)[f]
    bill(im, 118, 22 + d, 56, 28, -6); bill(im, 134, 32 + d, 56, 28, 5)
    im.rect(92, 62, 136, 62, 'ink'); im.rect(94, 64, 132, 58, 'redl'); im.rect(94, 64, 132, 5, 'red'); im.rect(100, 74, 120, 3, 'gold'); tcoin(im, 160, 98, 15)
    sk = SKIN[skin]
    palm(im, 276, 104, sk, HERO_SLEEVE, (350, 150)); d2 = f % 2
    im.poly([(238, 84 - d2), (252, 88 - d2), (252, 104 - d2), (238, 108 - d2)], 'ink'); im.poly([(300, 84 - d2), (286, 88 - d2), (286, 104 - d2), (300, 108 - d2)], 'ink'); im.poly([(240, 87 - d2), (252, 90 - d2), (252, 102 - d2), (240, 105 - d2)], 'violet'); im.poly([(298, 87 - d2), (286, 90 - d2), (286, 102 - d2), (298, 105 - d2)], 'violet')
    im.rect(250, 84 - d2, 38, 24, 'ink'); im.rect(252, 86 - d2, 34, 20, 'uv'); text_mid(im, 'Т', 270, 91 - d2, 'lamp', 2)
    return im


def fil_3b(f):
    """Толик уводит Фила; столик перевёрнут, график теперь идёт вниз."""
    im = Img(W, H)
    facade(im, 100, False); ground(im, 100, f)
    chart(im, 18, 26, 92, 66, False)
    im.poly([(20, 118), (112, 100), (116, 110), (24, 128)], 'ink'); im.poly([(22, 119), (111, 102), (114, 109), (25, 126)], 'redl'); im.line(40, 114, 30, 84, 'ink'); im.line(96, 103, 92, 78, 'ink')
    for i in range(5):
        im.ellipse(30 + i * 24, 130 + i % 2 * 5, 6, 3, 'ink'); im.ellipse(30 + i * 24, 129 + i % 2 * 5, 5, 2, 'gold')
    j = f % 2 * 2
    for k, x, c, w in (('npc_fil', 178, FC, 76), ('npc_tolik', 250, CLOTH['night'], 86)):
        torso(im, x, 70 + j, w, H, 'ink'); torso(im, x, 72 + j, w - 4, H, c[1])
        im.blit(shrink(bust(k, talk=(k == 'npc_fil'), mouth='flat'), (14, 0, 100, 96), 74, 71), x - 37, 4 + j)
    limb(im, [(286, 100 + j), (268, 122 + j), (216, 108 + j)], 'ink', 22); limb(im, [(286, 100 + j), (268, 122 + j), (216, 108 + j)], CLOTH['night'][1], 20); im.ellipse(212, 107 + j, 12, 10, 'ink'); im.ellipse(212, 107 + j, 11, 9, skin_ramp('npc_tolik')[1])
    limb(im, [(150, 92 + j), (130, 74 + j), (134, 50 + j)], 'ink', 18); limb(im, [(150, 92 + j), (130, 74 + j), (134, 50 + j)], FC[1], 16); im.ellipse(134, 44 + j, 10, 10, 'ink'); im.ellipse(134, 44 + j, 9, 9, FS[1])
    return im


def fil_3c(f, skin='1'):
    """Визитка с радужной голограммой между пальцами."""
    im = Img(W, H)
    facade(im, H, False); im.dither_rect(0, 0, W, H, 'slate1', 2)
    im.poly([(84, 16), (232, 8), (240, 88), (92, 98)], 'ink'); im.poly([(86, 18), (230, 10), (238, 86), (94, 95)], 'white')
    text(im, 'ФИЛ', 100, 28, 'ink', 4); text(im, 'ВИЗИОНЕР', 101, 58, 'slate4', 2); text(im, 'Т-КОИН', 104, 76, 'brass', 2)
    cs = ('redl', 'gold', 'yellow', 'phos', 'cyan', 'violet')
    for y in range(22, 62):
        for x in range(182, 224):
            if (x - 203) ** 2 + (y - 42) ** 2 < 19 ** 2:
                im.set(x, y, cs[((x + y) // 4 + f * 2) % 6])
    text_mid(im, 'Т', 204, 35, 'white', 3); star(im, 214, 30, 2 + f, 'white')
    sk = SKIN[skin]
    limb(im, [(330, 170), (262, 110)], 'ink', 36); limb(im, [(330, 170), (262, 110)], HERO_SLEEVE[1], 34); limb(im, [(262, 110), (256, 104)], 'white', 34)
    finger(im, (218, 92), (244, 100), sk, 12); blob(im, 244, 98, 20, 17, (sk[4],) * 4); blob(im, 244, 98, 19, 16, sk); finger(im, (216, 78), (244, 88), sk, 12)
    return im


# ================= Приложение упало =================
GS, GC = skin_ramp('granny'), CLOTH['redd']


def granny_1(f):
    """Бабушка держит телефон, как блюдце; за ней плакат банка."""
    im = Img(W, H)
    facade(im, 104, False); ground(im, 104, f)
    im.rect(196, 6, 108, 88, 'ink'); im.rect(198, 8, 104, 84, 'green'); text_mid(im, 'БАНК', 251, 16, 'white', 3); text_mid(im, 'В КАРМАНЕ!', 251, 38, 'lamp', 2); phone(im, 238, 54, 24, 34, 'phos'); hands_logo(im, 250, 66)
    behind(im, bust('granny', talk=f in (0, 2)), 50, -14, 180)
    im.rect(52, 112, 124, 68, GC[1])
    sleeve_to(im, (62, 102), (70, 124), GC); sleeve_to(im, (166, 102), (158, 124), GC)
    im.poly([(86, 92), (142, 92), (150, 110), (78, 110)], 'ink'); im.poly([(88, 93), (140, 93), (147, 108), (81, 108)], 'slate2'); im.poly([(92, 95), (136, 95), (141, 105), (87, 105)], 'cyan' if f != 3 else 'red')
    fist(im, 80, 108, GS, GC, (68, 130), cuff=None); fist(im, 148, 108, GS, GC, (160, 130), flip=True, cuff=None)
    return im


def granny_2(f):
    """Экран: руки расцепились, «Ошибка 8»."""
    im = Img(W, H, 'slate3')
    im.dither_rect(0, 0, W, H, 'slate2', 2)
    phone(im, 62, 4, 196, 210, 'white')
    a = (2, 3, 5, 3)[f]
    im.rect(64, 8, 192, 50, 'greend'); hands_logo(im, 160, 24, 4, a)
    for k in range(3):
        im.line(156 + k * 4, 14 + k % 2 * 4, 158 + k * 4, 20 + k % 2 * 4, 'lamp')
    text_mid(im, 'ОШИБКА', 163, 66, 'red', 5); text_mid(im, '8', 162, 96, 'red', 6)
    for s, x in ((1, 52), (-1, 268)):
        blob(im, x, 92, 15, 22, (GS[4],) * 4); blob(im, x, 92, 14, 21, GS)
    return im


def granny_3a(f):
    """Две головы над светящимся экраном; рукопожатие снова целое."""
    im = Img(W, H, 'slate2')
    for r, k in ((104, 5), (76, 3), (48, 2)):
        for y in range(max(0, 96 - r), H):
            for x in range(160 - r, 160 + r):
                if (x - 160) ** 2 + (y - 96) ** 2 < r * r and (x + y * 2) % k == 0:
                    im.set(x, y, 'phos')
    im.blit(bust('granny', blink=f == 2, mouth='smile'), 10, -10); im.rect(12, 117, 124, 63, GC[1])
    shade(im, 262, 12, 122, 'ink')
    phone(im, 128, 72, 62, 90, 'white'); im.rect(130, 76, 58, 24, 'greend'); hands_logo(im, 159, 85, 2); star(im, 178, 80, 1 + f, 'white')
    limb(im, [(232, 118), (200, 122)], 'ink', 20)
    d = (0, -2, 0, 2)[f]
    bill(im, 72, 60 + d, 54, 26, -5); fist(im, 88, 92 + d, GS, GC, (60, 134), cuff=None)
    return im


def granny_3b(f):
    """Очередь в зале; первой — бабушка, скрестила руки."""
    im = Img(W, H)
    hall(im, 104)
    for k, x in (('npc_fil', 258), ('courier', 206), ('npc_zina', 156)):
        im.blit(mini(bust(k, mouth='flat'), 74), x, 34)
    im.rect(150, 106, 170, 74, 'slate2')
    im.blit(bust('granny', mouth='frown', eyeshape='narrow', blink=f == 3), 34, -8); im.rect(36, 119, 124, 61, GC[1])
    limb(im, [(48, 104), (56, 122), (118, 112)], 'ink', 26); limb(im, [(48, 104), (56, 122), (118, 112)], GC[1], 24); limb(im, [(148, 104), (140, 124), (80, 114)], 'ink', 26); limb(im, [(148, 104), (140, 124), (80, 114)], GC[1], 24); thick(im, [(140, 114), (82, 105)], GC[0], 3)
    blob(im, 74, 113, 11, 9, (GS[4],) * 4); blob(im, 74, 113, 10, 8, GS)
    im.rect(0, 0, 26, H, 'ink'); im.rect(0, 0, 23, H, 'wood')
    im.rect(210, 12, 90, 20, 'ink'); im.rect(212, 14, 86, 16, 'night'); text_mid(im, 'ОКНО 1', 256, 17, 'phos', 2)
    return im


# ================= Голуби =================
def loaf(im, x, y):
    im.poly([(x - 26, y - 4), (x + 24, y - 8), (x + 28, y + 8), (x - 22, y + 12)], 'ink'); im.poly([(x - 24, y - 3), (x + 23, y - 6), (x + 26, y + 7), (x - 21, y + 10)], 'white')
    blob(im, x, y - 3, 20, 9, ('2a191c',) * 4); blob(im, x, y - 3, 19, 8, HAIR['blond'])
    for k in (-8, 0, 8):
        im.line(x + k, y - 9, x + k + 4, y - 3, 'woodl')


def pigeons_1(f, skin='1'):
    """Герой со спины на лавочке, булка, один голубь."""
    im = Img(W, H)
    facade(im, 92, True); ground(im, 92, f); drops(im, f, 'slate4', 60, 92)
    pigeon(im, 252, 108, f, True, 1.2)
    back(im, 150, 24, 92, ('2a191c',) * 4, HERO_SLEEVE, bottom=112, neck=SKIN[skin][2])
    bench(im, 70, 112, 160); loaf(im, 212, 108)
    return im


def pigeon_top(im, x, y, a, f, i):
    """Голубь сверху: тело, хвост, голова по направлению a."""
    ux, uy = math.cos(a), math.sin(a); n = 12 + (2 if (f + i) % 3 == 0 else 0)
    im.poly([(x - ux * 8 - uy * 5, y - uy * 8 + ux * 5), (x - ux * 22 - uy * 7, y - uy * 22 + ux * 7), (x - ux * 22 + uy * 7, y - uy * 22 - ux * 7), (x - ux * 8 + uy * 5, y - uy * 8 - ux * 5)], 'ink')
    im.ellipse(x, y, 12, 11, 'ink'); im.ellipse(x, y, 11, 10, ('mist', 'slate4', 'fog')[i % 3]); im.ellipse(x - ux * 3, y - uy * 3, 6, 6, 'slate4' if i % 3 != 1 else 'mist')
    im.ellipse(x + ux * n, y + uy * n, 7, 7, 'ink'); im.ellipse(x + ux * n, y + uy * n, 6, 6, 'uv'); im.ellipse(x + ux * (n + 6), y + uy * (n + 6), 2, 2, 'gold')


def pigeons_2(f):
    """Сверху: круг голубей смыкается вокруг булки."""
    im = Img(W, H, 'slate3')
    for y in range(0, H, 24):
        im.hline(0, W - 1, y, 'slate2')
        for x in range((y // 24 % 2) * 20, W, 40):
            im.vline(x, y, y + 23, 'slate2')
    for i in range(11):
        a = i * 2 * math.pi / 11 + .2; pigeon_top(im, 160 + 66 * math.cos(a), 62 + 42 * math.sin(a), a + math.pi, f, i)
    for i in range(16):
        a = i * 2 * math.pi / 16; pigeon_top(im, 160 + 122 * math.cos(a), 64 + 74 * math.sin(a), a + math.pi, f, i + 1)
    loaf(im, 160, 64)
    for i in range(6):
        im.rect(138 + i * 9, 78 + i % 3 * 3, 2, 2, 'gold')
    return im


def pigeons_3a(f):
    """Пустая бумага на лавочке, перо, часы на фасаде."""
    im = Img(W, H)
    facade(im, 92, False); ground(im, 92, f)
    im.ellipse(224, 42, 35, 35, 'ink'); im.ellipse(224, 42, 32, 32, 'gold'); im.ellipse(224, 42, 28, 28, 'white')
    for k in range(12):
        a = math.radians(k * 30); im.rect(int(224 + 24 * math.cos(a)) - 1, int(42 + 24 * math.sin(a)) - 1, 3, 3, 'ink')
    thick(im, [(224, 42), (224, 22)], 'ink', 3); thick(im, [(224, 42), (231, 28)], 'ink', 4); a = math.radians(f * 6 - 96); im.line(224, 42, int(224 + 23 * math.cos(a)), int(42 + 23 * math.sin(a)), 'red')
    bench(im, 40, 104, 180)
    im.poly([(92, 98), (140, 92), (150, 104), (98, 112)], 'ink'); im.poly([(94, 99), (139, 94), (147, 103), (99, 110)], 'white'); im.line(116, 97, 122, 107, 'fog')
    for x, y in ((104, 103), (128, 100), (134, 104)):
        im.rect(x, y, 2, 2, 'gold')
    x, y = 180 + (0, 5, 8, 4)[f], 66 + f * 7
    im.poly([(x - 14, y + 7), (x - 2, y - 5), (x + 13, y - 8), (x + 5, y + 3)], 'ink'); im.poly([(x - 11, y + 5), (x - 1, y - 3), (x + 11, y - 6), (x + 4, y + 2)], 'fog'); im.line(x - 16, y + 9, x + 11, y - 6, 'slate4')
    return im


def pigeons_3b(f):
    """Голубь во весь экран, анфас. Фон темнеет."""
    im = Img(W, H, 'night')
    rays(im, 160, 60, f, 'slate1', 12)
    im.ellipse(160, 168, 112, 76, 'ink'); im.ellipse(160, 168, 109, 73, 'slate4')
    for r in range(5):
        for c in range(9):
            x, y = 80 + c * 20 + r % 2 * 10, 112 + r * 14
            if ((x - 160) / 104) ** 2 + ((y - 168) / 68) ** 2 < .9:
                im.ellipse(x, y, 8, 6, 'uv' if r < 1 else 'slate3'); im.ellipse(x, y - 2, 8, 6, 'violet' if r < 1 and c % 2 else 'mist' if r < 1 else 'slate4')
    im.ellipse(160, 60, 55, 59, 'ink'); im.ellipse(160, 60, 52, 56, 'slate4'); im.ellipse(146, 40, 30, 28, 'mist'); im.ellipse(160, 68, 46, 44, 'slate4')
    for s in (-1, 1):
        x = 160 + s * 33
        im.ellipse(x, 52, 17, 17, 'ink'); im.ellipse(x, 52, 15, 15, 'gold'); im.ellipse(x, 52, 11, 11, 'red')
        if f == 3:
            im.ellipse(x, 52, 15, 15, 'slate3'); im.hline(x - 14, x + 14, 54, 'ink')
        else:
            im.ellipse(x, 52, 7, 7, 'ink'); im.rect(x + 2, 47, 3, 3, 'white')
    im.ellipse(152, 70, 10, 7, 'ink'); im.ellipse(168, 70, 10, 7, 'ink'); im.ellipse(152, 70, 9, 6, 'fog'); im.ellipse(168, 70, 9, 6, 'fog')
    o = (0, 5, 1, 0)[f]
    im.poly([(147, 74), (173, 74), (160, 98)], 'ink'); im.poly([(149, 75), (171, 75), (160, 95)], 'gold'); im.poly([(152, 88 + o), (168, 88 + o), (160, 100 + o)], 'ink') if o > 2 else None; im.line(160, 76, 160, 92, 'brass')
    return im


SHOTS = [
    ('lunch-zaven-1', zaven_1, False), ('lunch-zaven-2', zaven_2, False), ('lunch-zaven-3a', zaven_3a, False), ('lunch-zaven-3b', zaven_3b, False), ('lunch-zaven-3c', zaven_3c, False),
    ('lunch-bum-1', bum_1, False), ('lunch-bum-2', bum_2, False), ('lunch-bum-3a', bum_3a, False), ('lunch-bum-3b', bum_3b, False), ('lunch-bum-3c', bum_3c, False),
    ('lunch-atm-1', atm_1, False), ('lunch-atm-2', atm_2, False), ('lunch-atm-3a', atm_3a, False), ('lunch-atm-3b', atm_3b, False), ('lunch-atm-3c', atm_3c, False), ('lunch-atm-3d', atm_3d, False),
    ('lunch-fil-1', fil_1, False), ('lunch-fil-2', fil_2, False), ('lunch-fil-3a', fil_3a, True), ('lunch-fil-3b', fil_3b, False), ('lunch-fil-3c', fil_3c, True),
    ('lunch-granny-1', granny_1, False), ('lunch-granny-2', granny_2, False), ('lunch-granny-3a', granny_3a, False), ('lunch-granny-3b', granny_3b, False),
    ('lunch-pigeons-1', pigeons_1, True), ('lunch-pigeons-2', pigeons_2, False), ('lunch-pigeons-3a', pigeons_3a, False), ('lunch-pigeons-3b', pigeons_3b, False),
]
