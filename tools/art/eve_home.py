"""Вечерние кат-сцены: квартира (docs/evening-scenes.md). Тёмно-синяя комната и один тёплый источник света."""
import math

from lunch_kit import *  # noqa: F401,F403
from lunch_single import wrap

DARK_HAIR = ('2a191c',) * 4


# ---------- обстановка ----------
def wallpaper(im, line=104, c='slate1', c2='slate2'):
    im.rect(0, 0, W, line, c)
    for x in range(0, W, 16):
        im.rect(x, 0, 5, line, c2)
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 1, W, 4, 'woodl'); im.rect(0, line + 5, W, H - line - 5, 'woodd')
    for y in range(line + 16, H, 13):
        im.hline(0, W - 1, y, 'ink')


def glow(im, cx, cy, r, c='lamp', y1=H):
    """Свет точками: к середине гуще."""
    for rr, k in ((r, 7), (r * .72, 5), (r * .46, 3)):
        for y in range(max(0, int(cy - rr)), min(y1, int(cy + rr))):
            for x in range(max(0, int(cx - rr)), min(W, int(cx + rr))):
                if (x - cx) ** 2 + (y - cy) ** 2 < rr * rr and (x + y * 2) % k == 0:
                    im.set(x, y, c)


def city(im, x, y, w, h, f, rain=True, seed=0):
    """Ночной город за стеклом."""
    im.rect(x, y, w, h, 'uv')
    for i, bx in enumerate(range(x, x + w, 22)):
        bh = h * (.35 + ((i * 7 + seed) % 5) * .1); bw = min(21, x + w - bx)
        im.rect(bx, y + h - bh, bw, bh, 'night')
        for r in range(int(bh // 9)):
            for c in range(max(0, bw // 7)):
                if (i * 5 + r * 3 + c * 7 + seed) % 4 == 0:
                    im.rect(bx + 3 + c * 7, int(y + h - bh + 4 + r * 9), 3, 4, 'lamp')
    if rain:
        k = 7 + seed
        for _ in range(w * h // 240):
            k = (k * 1103515245 + 12345) % 2147483648
            a, b = x + 1 + (k >> 8) % (w - 2), y + ((k >> 16) + f * h // 4) % max(1, h - 5)
            im.line(a, b, a - 1 if a > x else a, b + 4, 'mist')


def window(im, x, y, w, h, f, **kw):
    im.rect(x - 6, y - 6, w + 12, h + 12, 'ink'); im.rect(x - 4, y - 4, w + 8, h + 8, 'fog'); im.rect(x - 1, y - 1, w + 2, h + 2, 'ink')
    city(im, x, y, w, h, f, **kw)
    im.rect(x + w // 2 - 2, y, 5, h, 'ink'); im.rect(x + w // 2 - 1, y, 3, h, 'fog')


def jar(im, x, y, w=46, h=58, coins=.45):
    """Банка «НА БАЛИ»: x, y — левый верх стекла."""
    im.rect(x + 3, y - 7, w - 6, 9, 'ink'); im.rect(x + 4, y - 6, w - 8, 7, 'brass'); im.rect(x + 4, y - 6, w - 8, 2, 'gold')
    im.rect(x - 1, y, w + 2, h + 1, 'ink'); im.rect(x, y + 1, w, h - 1, 'mist'); im.rect(x + 2, y + 2, w - 4, h - 4, 'slate4')
    n = int(h * coins)
    for r in range(n // 5):
        for c in range((w - 6) // 9):
            cx, cy = x + 8 + c * 9 + r % 2 * 3, y + h - 6 - r * 5
            im.ellipse(cx, cy, 5, 3, 'ink'); im.ellipse(cx, cy - 1, 4, 2, 'gold' if (r + c) % 3 else 'yellow')
    im.rect(x + 3, y + 10, w - 6, 20, 'ink'); im.rect(x + 4, y + 11, w - 8, 18, 'paper')
    text_mid(im, 'НА', x + w // 2 + 1, y + 13, 'red'); text_mid(im, 'БАЛИ', x + w // 2 + 1, y + 21, 'red')
    im.vline(x + 3, y + 4, y + h - 5, 'white')


def plaid(im, x, y, w, h):
    """Красный плед в клетку."""
    im.rect(x - 1, y - 1, w + 2, h + 2, 'ink'); im.rect(x, y, w, h, 'red')
    for k in range(6, int(w), 18):
        im.rect(x + k, y, 6, h, 'redd')
    for k in range(5, int(h), 16):
        im.rect(x, y + k, w, 5, 'redd'); im.hline(int(x), int(x + w - 1), int(y + k + 2), 'gold')
    for k in range(9, int(w), 18):
        im.vline(int(x + k), int(y), int(y + h - 1), 'gold')


def basin(im, x, y, r=36, f=0, water=True):
    im.poly([(x - r - 1, y), (x + r + 1, y), (x + r * .78, y + r * .62), (x - r * .78, y + r * .62)], 'ink'); im.poly([(x - r + 1, y), (x + r - 1, y), (x + r * .76, y + r * .58), (x - r * .76, y + r * .58)], 'blue')
    im.ellipse(x, y, r + 1, r * .26 + 1, 'ink'); im.ellipse(x, y, r, r * .26, 'cyan'); im.ellipse(x, y + 1, r * .86, r * .18, 'uv' if water else 'blue')
    if water:
        k = (.1, .3, .55, .75)[f]
        im.ellipse(x, y + 1, r * k, r * .18 * k, 'cyan'); im.ellipse(x, y + 1, r * k * .75, r * .13 * k, 'uv')


def drop(im, x, y, k=1):
    im.poly([(x, y - 6 * k), (x - 3 * k, y), (x + 3 * k, y)], 'cyan'); im.ellipse(x, y + k, 3 * k, 3 * k, 'cyan'); im.rect(x - k, y, k, 2 * k, 'white')


def mug(im, x, y, w, h, c, tea=True):
    """Кружка: x — середина, y — верх."""
    r = w / 2
    im.ellipse(x + r + 2, y + h * .48, w * .24, h * .3, 'ink'); im.ellipse(x + r + 2, y + h * .48, w * .24 - 2, h * .3 - 2, c[1]); im.ellipse(x + r + 1, y + h * .48, w * .13, h * .18, 'ink')
    im.rect(x - r - 1, y, w + 2, h, 'ink'); im.ellipse(x, y + h, r + 1, w * .13 + 1, 'ink'); im.rect(x - r, y, w, h, c[1]); im.ellipse(x, y + h, r, w * .13, c[1]); im.rect(x - r, y, w * .16, h, c[0]); im.rect(x + r - w * .16, y, w * .16, h, c[2])
    im.ellipse(x, y, r + 1, w * .15 + 1, 'ink'); im.ellipse(x, y, r, w * .15, c[0])
    if tea:
        im.ellipse(x, y + 1, r * .86, w * .11, 'wood')


def lampshade(im, x, y, w=46):
    im.vline(x, 0, y, 'ink'); im.poly([(x - w * .24, y), (x + w * .24, y), (x + w * .5, y + w * .4), (x - w * .5, y + w * .4)], 'ink'); im.poly([(x - w * .22, y + 1), (x + w * .22, y + 1), (x + w * .46, y + w * .38), (x - w * .46, y + w * .38)], 'brass')
    im.rect(x - w * .42, y + w * .4, w * .84, 3, 'white')


def radiator(im, x, y, n=5, h=40):
    for i in range(n):
        im.rect(x + i * 11, y, 10, h, 'ink'); im.rect(x + i * 11 + 1, y + 1, 8, h - 2, 'fog'); im.rect(x + i * 11 + 1, y + 1, 2, h - 2, 'white'); im.rect(x + i * 11 + 7, y + 1, 2, h - 2, 'mist')


# ================= Потоп сверху =================
def flood_1(f):
    """Крупно: капля падает в кружку."""
    im = Img(W, H)
    wallpaper(im, 96); glow(im, 160, 60, 130, 'slate3', 96)
    im.rect(0, 96, W, 84, 'ink'); im.rect(0, 98, W, 82, 'woodl'); im.rect(0, 98, W, 2, 'brass')
    im.ellipse(160, 130, 78, 14, 'wood')
    mug(im, 156, 62, 104, 62, ('ffffff', 'b9c4d4', '8797b0'))
    if f >= 2:
        k = (0, 0, 14, 32)[f]
        im.ellipse(156, 63, k + 3, k * .22 + 2, 'gold'); im.ellipse(156, 63, k, k * .22, 'wood')
        for s in (-1, 1):
            im.ellipse(156 + s * (8 + k // 2), 50 - k // 4, 2, 2, 'cyan')
    im.rect(120, 0, 74, 5, 'slate3'); im.ellipse(156, 5, 20 if f == 0 else 13, 5, 'slate3')
    if f == 0:
        drop(im, 156, 13, 2)
    elif f == 1:
        drop(im, 156, 40, 2)
    else:
        im.ellipse(156, 9, 3, 3 + f % 2 * 2, 'cyan')
    heart_y = 92
    im.rect(140, heart_y, 34, 14, 'greend'); text_mid(im, 'БАНК', 157, heart_y + 4, 'white', 1)
    return im


def flood_2(f):
    """Снизу вверх: пятно на потолке, тень со шваброй, герой задрал голову."""
    im = Img(W, H, 'slate1')
    for x in range(0, W, 16):
        im.rect(x, 0, 5, H, 'slate2')
    im.poly([(0, 0), (W, 0), (W, 74), (264, 92), (56, 92), (0, 74)], 'ink'); im.poly([(0, 0), (W, 0), (W, 72), (263, 90), (57, 90), (0, 72)], 'slate4')
    for dx, dy, rx, ry in ((0, 0, 44, 20), (-34, -10, 24, 12), (34, 12, 28, 12), (14, -16, 26, 10), (-20, 16, 18, 10)):
        im.ellipse(150 + dx, 46 + dy, rx + 3, ry + 3, 'brass')
    for dx, dy, rx, ry in ((0, 0, 44, 20), (-34, -10, 24, 12), (34, 12, 28, 12), (14, -16, 26, 10), (-20, 16, 18, 10)):
        im.ellipse(150 + dx, 46 + dy, rx, ry, 'slate3')
    t = Img(W, H); m = (0, 6, 12, 6)[f]  # тень соседей сквозь потолок
    shade(t, 246, 6, 46, 'slate2', 76); thick(t, [(232, 30), (204 + m, 78)], 'slate2', 5); t.poly([(194 + m, 74), (214 + m, 74), (220 + m, 84), (188 + m, 84)], 'slate2'); limb(t, [(236, 34), (226, 44)], 'slate2', 9)
    for y in range(88):
        for x in range(W):
            if t.get(x, y) is not None and (x + y) % 2 == 0:
                im.set(x, y, 'slate2')
    drop(im, 150, (68, 84, 98, 70)[f])
    # герой: затылок откинут, видны только волосы и плечи
    torso(im, 150, 124, 122, H, 'ink'); torso(im, 150, 126, 118, H, HERO_SLEEVE[1]); blob(im, 150, 118, 23, 19, DARK_HAIR)
    im.rect(20, 104, 40, 76, 'ink'); im.rect(22, 106, 36, 74, 'woodl'); glow(im, 40, 100, 34, 'lamp', 104); lampshade(im, 40, 80, 40)
    return im


def bucket(im, x, y):
    im.poly([(x - 26, y), (x + 26, y), (x + 34, y + 44), (x - 34, y + 44)], 'ink'); im.poly([(x - 25, y + 1), (x + 25, y + 1), (x + 32, y + 43), (x - 32, y + 43)], 'mist'); im.poly([(x - 25, y + 1), (x - 15, y + 1), (x - 20, y + 43), (x - 32, y + 43)], 'fog')


def flood_3a(f, key, skin='1'):
    """Кухня наверху: вода по щиколотку, двое на перевёрнутых вёдрах пьют чай."""
    im = Img(W, H)
    im.rect(0, 0, W, 104, 'wood')
    for x in range(0, W, 20):
        im.rect(x, 0, 2, 104, 'woodd')
    glow(im, 160, 26, 118, 'brass', 104); lampshade(im, 160, 8, 56)
    im.rect(4, 20, 44, 40, 'ink'); im.rect(6, 22, 40, 36, 'uv'); im.rect(24, 22, 3, 36, 'fog')
    im.rect(0, 100, W, 80, 'uv'); im.rect(0, 100, W, 2, 'cyan')
    for i in range(9):
        x = (i * 41 + f * 5) % 330 - 10; im.hline(x, x + 16, 106 + i * 7 % 40, 'blue'); im.hline(x + 4, x + 9, 107 + i * 7 % 40, 'cyan')
    for k in range(4):
        w = 34 - k * 7 + f % 2 * 4; im.hline(160 - w, 160 + w, 106 + k * 5, 'lamp')
    bucket(im, 92, 84); bucket(im, 232, 84)
    p = bust(key, blink=f == 3, mouth='smile')
    behind(im, shrink(p, (0, 0, 128, 128), 98, 98), 43, 0, 98)
    back(im, 232, 10, 84, DARK_HAIR, HERO_SLEEVE, bottom=98, neck=SKIN[skin][2])
    thick(im, [(306, 18), (296, 112)], 'ink', 6); thick(im, [(306, 18), (296, 112)], 'gold', 4); im.poly([(284, 110), (308, 110), (314, 122), (278, 122)], 'fog')
    sk, sl = skin_ramp(key), cloth_ramp('uv')
    sleeve_to(im, (62, 88), (70, 106), sl); mug(im, 118, 68, 22, 20, CLOTH['redl']); fist(im, 108, 82, sk, sl, (76, 106), cuff=None)
    mug(im, 196, 68, 22, 20, ('ffffff', 'b9c4d4', '8797b0')); limb(im, [(204, 98), (190, 84)], 'ink', 22); limb(im, [(204, 98), (190, 84)], HERO_SLEEVE[1], 20)
    steam(im, 118, 62, f, 22); steam(im, 196, 62, (f + 2) % 4, 22)
    return im


def flood_3b(f):
    """Ночь: таз в лунном круге, дорожка бликов к кровати."""
    im = Img(W, H, 'night')
    for x in range(0, W, 16):
        im.rect(x, 0, 5, 84, 'slate1')
    im.rect(0, 84, W, 2, 'ink'); im.poly([(40, 0), (104, 0), (160, 180), (30, 180)], 'slate1'); im.ellipse(100, 104, 70, 24, 'slate3'); im.ellipse(100, 102, 58, 18, 'slate4')
    basin(im, 100, 88, 42, f)
    if f < 3:
        drop(im, 100, (10, 34, 60)[f])
    for i, (x, y) in enumerate(((160, 106), (178, 100), (194, 105), (210, 98))):
        im.hline(x, x + 8, y, 'cyan' if (i + f) % 4 else 'white')
    im.rect(216, 70, 104, 110, 'ink'); im.rect(218, 72, 102, 20, 'mist'); im.ellipse(292, 66, 24, 11, 'ink'); im.ellipse(292, 66, 22, 9, 'fog'); im.ellipse(284, 58, 13, 11, 'ink'); plaid(im, 218, 84, 102, 96)
    text(im, 'КАП', 124, 40 - f * 2, 'cyan' if f in (0, 3) else 'slate4', 2)
    return im


def flood_3c(f, skin='1'):
    """Мастер под раковиной, луч фонарика дрожит от смеха."""
    im = Img(W, H)
    tiles(im, 104, 'slate3', 'slate2'); im.rect(0, 104, W, 76, 'woodd'); im.rect(0, 104, W, 2, 'ink')
    im.rect(26, 10, 116, 16, 'ink'); im.rect(28, 12, 112, 12, 'fog'); im.rect(28, 12, 112, 3, 'white'); im.rect(78, 0, 9, 12, 'mist'); im.rect(30, 26, 108, 82, 'ink'); im.rect(34, 28, 100, 80, 'night')
    im.rect(80, 26, 10, 30, 'mist'); im.rect(80, 52, 34, 10, 'mist'); im.rect(80, 26, 3, 30, 'white')
    j = (0, 2, 0, -2)[f]
    im.poly([(262, 50 + j), (262, 66 + j), (60, 112), (44, 34)], 'lamp'); im.rect(30, 26, 4, 82, 'ink')
    im.rect(80, 34, 10, 22, 'fog'); im.rect(80, 52, 34, 10, 'fog')
    torso(im, 74, 78, 58, 108, 'blue')
    for y, k in ((92, 0), (106, 1)):
        d = (0, -3, 0, 2)[f] if k else 0
        limb(im, [(92, y), (150, y - 10 + d), (206, y + 2)], 'ink', 22); limb(im, [(92, y), (150, y - 10 + d), (206, y + 2)], 'blue', 20)
        im.rect(204, y - 20, 14, 32, 'ink'); im.rect(206, y - 18, 10, 28, 'wood'); im.rect(214, y - 18, 3, 28, 'woodd')
    im.rect(238, 88, 60, 34, 'ink'); im.rect(240, 90, 56, 30, 'red'); im.rect(240, 98, 56, 3, 'redd'); im.rect(256, 82, 24, 7, 'ink'); im.rect(260, 84, 16, 5, 'slate1'); im.rect(264, 96, 8, 8, 'gold')
    thick(im, [(262, 58 + j), (292, 56 + j)], 'ink', 16); thick(im, [(262, 58 + j), (292, 56 + j)], 'gold', 12); im.ellipse(261, 58 + j, 5, 10, 'white')
    fist(im, 288, 58 + j, SKIN[skin], HERO_SLEEVE, (330, 88), flip=True)
    if f % 2:
        text(im, 'ХА', 232, 22, 'lamp', 2)
    else:
        text(im, 'ХА', 268, 14, 'lamp', 2)
    return im


def flood_note(f):
    """Кровать без пледа, на ней вернувшийся таз с запиской."""
    im = Img(W, H)
    wallpaper(im, 92); window(im, 24, 8, 84, 56, f)
    im.rect(120, 40, 200, 60, 'ink'); im.rect(122, 42, 198, 58, 'wood'); im.rect(0, 92, W, 88, 'ink'); im.rect(60, 88, 260, 92, 'ink'); im.rect(62, 90, 258, 90, 'fog'); im.rect(62, 90, 258, 3, 'white')
    for a, b in (((80, 112), (120, 104)), ((230, 108), (300, 116)), ((90, 134), (180, 140))):
        im.line(a[0], a[1], b[0], b[1], 'mist')
    im.ellipse(280, 84, 34, 14, 'ink'); im.ellipse(280, 84, 32, 12, 'white'); im.ellipse(276, 86, 16, 6, 'fog')
    glow(im, 172, 64, 62, 'lamp', 92)
    basin(im, 172, 88, 46, 0, False)
    j = f % 2
    im.poly([(150, 48 - j), (194, 42 - j), (200, 86), (156, 90)], 'ink'); im.poly([(152, 50 - j), (192, 44 - j), (198, 85), (158, 88)], 'white')
    for k, w in ((0, 26), (1, 20)):
        thick(im, [(160 + k, 59 + k * 10 - j), (160 + k + w * .5, 55 + k * 10 - j), (160 + k + w, 57 + k * 10 - j)], 'red', 3)
    thick(im, [(188, 70 - j), (188, 76 - j)], 'red', 3)
    return im


# ================= Звонок мамы =================
MS, MC = skin_ramp('npc_mom'), cloth_ramp('redl')


def mom_1(f):
    """Телефон ползёт по подоконнику."""
    im = Img(W, H)
    im.rect(0, 0, W, 104, 'fog'); city(im, 6, 0, W - 12, 100, f); im.rect(156, 0, 9, 100, 'ink'); im.rect(158, 0, 5, 100, 'fog')
    im.rect(0, 100, W, 80, 'ink'); im.rect(0, 102, W, 78, 'mist'); im.rect(0, 102, W, 4, 'white')
    d = (0, 3, 1, 4)[f]; x = 112 + d
    glow(im, x + 46, 60, 86, 'lamp', 100)
    phone(im, x, 6, 92, 122, 'greend'); im.rect(x + 14, 16, 64, 58, 'ink'); im.rect(x + 16, 18, 60, 54, 'paper'); im.blit(shrink(bust('npc_mom'), (14, 4, 100, 92), 58, 53), x + 17, 19)
    text_mid(im, 'МАМА', x + 47, 80, 'white', 3); im.ellipse(x + 26, 110, 8, 8, 'red'); im.ellipse(x + 66, 110, 8, 8, 'phos')
    for s, a in ((-1, x - 10), (1, x + 102)):
        for k in range(2 + f % 2):
            im.line(a + s * k * 7, 30, a + s * (k * 7 + 5), 44, 'lamp'); im.line(a + s * (k * 7 + 5), 44, a + s * k * 7, 58, 'lamp')
    return im


def kitchen(im, light=True):
    """Мамина кухня."""
    im.rect(0, 0, W, 98, 'woodl' if light else 'slate1')
    for y in range(8, 98, 22):
        for x in range(8 + (y // 22 % 2) * 14, W, 28):
            c = 'brass' if light else 'slate2'
            im.rect(x - 2, y, 5, 1, c); im.rect(x, y - 2, 1, 5, c)
    im.rect(0, 96, W, 84, 'ink'); im.rect(0, 98, W, 82, 'paper' if light else 'slate3'); im.rect(0, 98, W, 3, 'white' if light else 'slate4')
    for x in range(0, W, 24):
        im.rect(x, 104, 12, 76, 'redl' if light else 'slate2')
    im.rect(0, 101, W, 3, 'red' if light else 'slate1')


def soup(im, x, y, light=True):
    plate(im, x, y, 34, 10); im.ellipse(x, y, 23, 6, 'red' if light else 'redd'); im.ellipse(x - 4, y - 1, 8, 2, 'redl' if light else 'red')


def mom_2(f):
    """Мама с трубкой, на столе две тарелки."""
    im = Img(W, H)
    kitchen(im)
    im.rect(6, 38, 72, 60, 'ink'); im.rect(8, 40, 68, 58, 'white'); im.rect(8, 40, 68, 7, 'fog'); im.rect(18, 58, 48, 30, 'ink'); im.rect(20, 60, 44, 26, 'brass'); im.rect(26, 22, 34, 17, 'ink'); im.rect(28, 24, 30, 15, 'redl'); im.rect(24, 20, 38, 4, 'ink'); steam(im, 42, 18, f, 16)
    behind(im, shrink(bust('npc_mom', talk=f in (0, 2), blink=f == 3), (0, 0, 128, 128), 108, 108), 96, 0, 98)
    limb(im, [(188, 34), (192, 62)], 'ink', 13); limb(im, [(188, 34), (192, 62)], 'redd', 10); im.ellipse(184, 32, 9, 8, 'ink'); im.ellipse(184, 32, 8, 7, 'redd'); im.ellipse(188, 66, 9, 8, 'ink'); im.ellipse(188, 66, 8, 7, 'redd')
    for k in range(8):
        im.ellipse(196 + k * 6, 74 + (k % 2) * 4 + k * 3, 3, 3, 'ink')
    sleeve_to(im, (212, 92), (232, 104), MC); fist(im, 197, 50, MS, MC, (230, 102), flip=True, cuff=None)
    soup(im, 72, 114); soup(im, 270, 114); steam(im, 72, 106, f, 18); steam(im, 270, 106, (f + 2) % 4, 18)
    return im


def mom_3a(f, skin='1'):
    """Два окна в дожде, свет одинаково тёплый, между ними провод с искоркой."""
    im = Img(W, H, 'night')
    im.rect(0, 0, 146, H, 'slate2'); im.rect(174, 0, 146, H, 'slate3')
    for y in range(0, H, 16):
        im.hline(0, 145, y, 'slate1'); im.hline(174, W - 1, y, 'slate2')
    for x in (20, 200):
        im.rect(x - 5, 11, 110, 102, 'ink'); im.rect(x - 3, 13, 106, 98, 'fog'); im.rect(x, 16, 100, 92, 'lamp'); im.dither_rect(x, 16, 100, 92, 'gold', 2); im.rect(x - 8, 110, 116, 6, 'ink'); im.rect(x - 7, 111, 114, 4, 'white')
    t = Img(100, 92); back(t, 50, 14, 82, DARK_HAIR, HERO_SLEEVE, bottom=92, neck=SKIN[skin][2]); limb(t, [(84, 74), (76, 50)], 'ink', 16); limb(t, [(84, 74), (76, 50)], HERO_SLEEVE[1], 14); t.rect(70, 22, 8, 30, 'ink'); im.blit(t, 20, 16)
    t = Img(100, 92); t.blit(shrink(bust('npc_mom', talk=f in (0, 2)), (0, 0, 128, 118), 100, 92), 0, 0); limb(t, [(16, 34), (19, 58)], 'ink', 10); limb(t, [(16, 34), (19, 58)], 'redd', 8); im.blit(t, 200, 16)
    drops(im, f, 'mist', 90, H)
    pts = [(124 + i * 9, 60 + 14 * math.sin(math.pi * i / 8)) for i in range(9)]
    thick(im, pts, 'ink', 4); thick(im, pts, 'slate4', 2); a = pts[1 + f * 2]; im.ellipse(a[0], a[1], 5, 5, 'gold'); star(im, int(a[0]), int(a[1]), 6, 'white')
    return im


def mom_3b(f):
    """Трубка на рычаге, вторая тарелка накрыта блюдцем; гаснет свет."""
    im = Img(W, H)
    on = f < 2
    kitchen(im, on)
    if on:
        glow(im, 60, 20, 70, 'lamp', 96)
    lampshade(im, 60, 10, 50)
    im.rect(212, 8, 84, 62, 'ink'); im.rect(215, 11, 78, 56, 'uv'); im.rect(252, 11, 4, 56, 'fog')
    for k in range(9):
        x = 218 + k * 37 % 70; im.line(x, 14 + (k * 13 + f * 14) % 46, x - 1, 18 + (k * 13 + f * 14) % 46, 'mist')
    im.poly([(110, 78), (170, 78), (184, 108), (96, 108)], 'ink'); im.poly([(112, 80), (168, 80), (181, 106), (99, 106)], 'red' if on else 'redd'); im.ellipse(140, 93, 14, 9, 'ink'); im.ellipse(140, 93, 12, 7, 'paper'); im.ellipse(140, 93, 5, 3, 'ink')
    limb(im, [(102, 72), (178, 72)], 'ink', 15); limb(im, [(102, 72), (178, 72)], 'redl' if on else 'red', 12)
    for x in (100, 180):
        im.ellipse(x, 77, 13, 9, 'ink'); im.ellipse(x, 76, 11, 7, 'redl' if on else 'red')
    plate(im, 260, 112, 42, 11); im.ellipse(260, 104, 31, 12, 'ink'); im.ellipse(260, 103, 30, 11, 'fog'); im.ellipse(260, 101, 24, 7, 'white'); im.ellipse(260, 93, 6, 3, 'ink'); im.ellipse(260, 92, 5, 2, 'cyan')
    return im


# ================= Миллион за 3 дня =================
def yar(**kw):
    return bust('npc_yar', **kw)


def feed(im, x, y, w, h, f):
    """Лента: кот, дождь, шаурма, кот."""
    clip = Img(w, h, 'white'); off = f * 15
    for i in range(4):
        yy = i * 60 - off - 6
        if yy > h or yy + 56 < 0:
            continue
        k = i % 4
        clip.rect(4, yy, w - 8, 50, ('violet', 'slate3', 'gold', 'cyan')[k]); clip.rect(6, yy + 52, w // 2, 3, 'mist')
        if k in (0, 3):
            cat(clip, w // 2, yy + 32, HAIR['blond'] if k == 0 else HAIR['grey'], blink=f == 2)
        elif k == 1:
            for j in range(12):
                clip.line(10 + j * 9, yy + 4 + j * 17 % 36, 8 + j * 9, yy + 10 + j * 17 % 36, 'cyan')
        else:
            wrap(clip, w // 2, yy + 24, .5)
    im.blit(clip, x, y)


def course_1(f, skin='1'):
    """Палец листает ленту в темноте, холодный свет на пледе."""
    im = Img(W, H, 'night')
    plaid(im, 0, 96, W, 84); im.dither_rect(0, 96, W, 84, 'night', 2)
    glow(im, 160, 66, 140, 'cyan')
    phone(im, 104, 2, 112, 190, 'white'); feed(im, 106, 8, 108, 172, f)
    sk = SKIN[skin]; d = (10, 2, -6, 0)[f]
    limb(im, [(330, 170), (276, 128)], 'ink', 38); limb(im, [(330, 170), (276, 128)], HERO_SLEEVE[1], 36); blob(im, 254, 116, 27, 22, (sk[4],) * 4); blob(im, 254, 116, 26, 21, sk)
    finger(im, (192, 74 + d), (242, 106), sk, 17); im.ellipse(189, 71 + d, 5, 4, sk[0])
    return im


def yacht(im, x, y, k=1.0, tilt=0):
    """Картонная яхта: видны край картона и подпорка."""
    a = lambda dx, dy: (x + dx * k, y + dy * k + dx * tilt)
    im.poly([a(-92, 0), a(96, 0), a(72, 34), a(-72, 34)], 'ink'); im.poly([a(-89, 2), a(92, 2), a(70, 32), a(-70, 32)], 'white'); im.poly([a(-80, 14), a(83, 14), a(80, 19), a(-78, 19)], 'cyan')
    im.poly([a(-40, -24), a(40, -24), a(52, 0), a(-52, 0)], 'ink'); im.poly([a(-38, -22), a(38, -22), a(48, 0), a(-49, 0)], 'fog')
    for dx in (-30, -8, 14):
        im.poly([a(dx, -16), a(dx + 14, -16), a(dx + 14, -7), a(dx, -7)], 'uv')
    im.poly([a(92, 2), a(97, 5), a(75, 37), a(70, 32)], 'brass')


def course_2(f):
    """Реклама: Ярослав на картонной яхте, за краем фона батарея."""
    im = Img(W, H, 'slate2')
    radiator(im, 262, 58, 6, 54); im.rect(0, 112, W, 68, 'woodl'); im.rect(0, 112, W, 2, 'ink')
    im.poly([(0, 0), (256, 0), (248, 112), (0, 112)], 'ink'); im.poly([(0, 0), (253, 0), (245, 110), (0, 110)], 'cyan'); im.ellipse(34, 40, 17, 17, 'yellow')
    im.poly([(0, 82), (247, 82), (245, 110), (0, 110)], 'blue')
    for k in range(6):
        x = 12 + k * 40 + f * 3; im.hline(x, min(x + 16, 240), 94 + k % 2 * 8, 'white')
    im.poly([(253, 0), (232, 0), (249, 18)], 'brass')
    behind(im, shrink(yar(talk=f in (0, 2)), (0, 0, 128, 128), 90, 90), 79, -8, 84); yacht(im, 124, 80, 1.05)
    on = f % 2 == 0
    im.poly([(196, 22), (312, 14), (316, 50), (200, 58)], 'ink'); im.poly([(198, 24), (310, 16), (313, 48), (202, 56)], 'red' if on else 'yellow')
    text_mid(im, 'ВСЕГО', 257, 22, 'white' if on else 'red', 2); text_mid(im, '150!', 258, 36, 'yellow' if on else 'ink', 3)
    return im


def course_3a(f):
    """Ноутбук: «Урок 1 из 1», стрелка от человечка к кошельку."""
    im = Img(W, H, 'night')
    plaid(im, 0, 128, W, 52); glow(im, 160, 60, 150, 'slate3', 128)
    im.rect(34, 2, 252, 122, 'ink'); im.rect(37, 5, 246, 116, 'slate4'); im.rect(43, 10, 234, 106, 'ink'); im.rect(45, 12, 230, 102, 'greend'); im.rect(45, 12, 230, 3, 'woodl'); im.rect(45, 111, 230, 3, 'woodl')
    im.poly([(34, 124), (286, 124), (310, 146), (10, 146)], 'ink'); im.poly([(36, 126), (284, 126), (306, 144), (14, 144)], 'mist')
    text(im, 'УРОК 1 ИЗ 1', 58, 24, 'white', 2)
    im.ellipse(74, 58, 8, 8, 'white'); im.ellipse(74, 58, 6, 6, 'greend'); thick(im, [(74, 66), (74, 86)], 'white', 2); thick(im, [(62, 74), (86, 74)], 'white', 2); thick(im, [(74, 86), (65, 100)], 'white', 2); thick(im, [(74, 86), (83, 100)], 'white', 2)
    thick(im, [(94, 74), (142, 74)], 'yellow', 3); thick(im, [(134, 66), (143, 74), (134, 82)], 'yellow', 3)
    x = 98 + f * 11; im.ellipse(x, 62, 6, 6, 'ink'); im.ellipse(x, 62, 5, 5, 'gold')
    im.rect(152, 60, 36, 28, 'ink'); im.rect(154, 62, 32, 24, 'woodl'); im.rect(154, 62, 32, 5, 'brass'); im.ellipse(178, 75, 4, 4, 'gold')
    behind(im, shrink(yar(talk=f in (0, 2)), (0, 0, 128, 128), 88, 88), 190, 24, 111)
    return im


def course_3b(f, skin='1'):
    """Палец смахнул яхту; в чёрном экране силуэт героя."""
    im = Img(W, H, 'slate1')
    im.rect(0, 58, 84, 60, 'blue'); im.rect(0, 58, 84, 3, 'cyan'); yacht(im, 26, 64 + f * 4, .5, .5); im.rect(0, 92, 84, 26, 'blue')
    plaid(im, 0, 118, W, 62); im.dither_rect(0, 118, W, 62, 'night', 2)
    for i in range(5):
        r = 2 + i % 3; im.ellipse(16 + i * 14, 100 - (f * 7 + i * 11) % 44, r, r, 'white'); im.ellipse(16 + i * 14, 100 - (f * 7 + i * 11) % 44, r - 1, r - 1, 'cyan')
    phone(im, 92, 2, 140, 190, 'night'); glow(im, 162, 46, 58, 'slate2', 118)
    shade(im, 162, 14, 118, 'slate3', 178); im.line(200, 10, 184, 40, 'slate4'); im.line(208, 10, 192, 40, 'slate4')
    star(im, 114, 26, 2 + f % 3, 'lamp'); star(im, 212, 62, 1 + (f + 2) % 3, 'lamp')
    sk = SKIN[skin]; d = (0, -8, -14, -6)[f]
    limb(im, [(340, 168), (290, 124)], 'ink', 36); limb(im, [(340, 168), (290, 124)], HERO_SLEEVE[1], 34)
    finger(im, (222 + d, 92), (270, 108), sk, 14); blob(im, 274, 112, 23, 19, (sk[4],) * 4); blob(im, 274, 112, 22, 18, sk)
    return im


# ================= Кухня по видео =================
def cook_1(f):
    """Изнутри холодильника: лимон, горчица, силуэт героя в проёме."""
    im = Img(W, H, 'night')
    shade(im, 160, 12, 128, 'slate1', H); glow(im, 160, 60, 110, 'slate3', H); shade(im, 160, 14, 122, 'ink', H)
    im.poly([(0, 0), (64, 0), (84, 180), (0, 180)], 'fog'); im.poly([(320, 0), (256, 0), (236, 180), (320, 180)], 'fog'); im.poly([(64, 0), (70, 0), (90, 180), (84, 180)], 'white'); im.poly([(256, 0), (250, 0), (230, 180), (236, 180)], 'white')
    im.rect(130, 0, 60, 7, 'ink'); im.rect(132, 0, 56, 5, 'lamp' if f != 2 else 'white')
    for y in (96,):
        im.rect(0, y, W, 9, 'ink'); im.rect(0, y + 1, W, 7, 'cyan'); im.rect(0, y + 1, W, 2, 'white')
    im.ellipse(82, 84, 21, 14, 'ink'); im.ellipse(82, 84, 19, 12, 'yellow'); im.ellipse(103, 84, 5, 4, 'ink'); im.ellipse(102, 84, 4, 3, 'yellow'); im.ellipse(76, 79, 6, 3, 'white')
    im.rect(206, 44, 36, 53, 'ink'); im.rect(208, 46, 32, 50, 'gold'); im.rect(208, 46, 5, 50, 'yellow'); im.rect(212, 36, 24, 10, 'ink'); im.rect(214, 38, 20, 8, 'red'); im.rect(209, 60, 30, 20, 'paper'); im.rect(212, 65, 24, 2, 'red'); im.rect(214, 70, 20, 2, 'red'); im.rect(212, 75, 24, 1, 'slate4')
    return im


def table_top(im):
    im.rect(0, 0, W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')


def mini_dish(im, k, x, y):
    if k == 'tiramisu':
        im.rect(x - 16, y - 8, 32, 8, 'woodd'); im.rect(x - 16, y, 32, 4, 'lamp'); im.rect(x - 16, y + 4, 32, 4, 'brass'); im.rect(x - 16, y + 8, 32, 3, 'lamp')
    elif k == 'turkey':
        blob(im, x - 2, y, 16, 11, ('debd52', 'cd8d59', '99543a', '80432e')); limb(im, [(x + 9, y + 3), (x + 18, y + 8)], 'brass', 6); im.ellipse(x + 20, y + 9, 3, 3, 'white')
    else:
        im.ellipse(x, y - 4, 16, 8, 'gold'); im.rect(x - 17, y + 1, 34, 3, 'green'); im.rect(x - 16, y + 4, 32, 4, 'woodd'); im.rect(x - 16, y + 8, 32, 5, 'brass')


def cook_2(f):
    """Стол сверху: пакеты и планшет с тремя блюдами."""
    im = Img(W, H)
    table_top(im)
    for x, c in ((2, 'paper'), (252, 'papers')):
        im.poly([(x, 28), (x + 62, 22), (x + 66, 124), (x + 2, 128)], 'ink'); im.poly([(x + 2, 30), (x + 60, 24), (x + 63, 122), (x + 4, 126)], c); im.rect(x + 20, 84, 24, 3, 'brass')
    limb(im, [(18, 34), (10, 4)], 'green', 9); limb(im, [(30, 34), (32, 2)], 'green', 9); limb(im, [(44, 34), (56, 6)], 'greend', 9); im.ellipse(278, 24, 11, 10, 'red'); im.ellipse(298, 22, 12, 11, 'redl'); im.rect(264, 6, 9, 24, 'fog')
    im.rect(70, 14, 180, 102, 'ink'); im.rect(72, 16, 176, 98, 'slate2'); im.rect(79, 22, 162, 86, 'night')
    text_mid(im, 'РЕЦЕПТЫ', 161, 28, 'lamp', 2)
    for i, k in enumerate(('tiramisu', 'turkey', 'burger')):
        x = 84 + i * 52
        im.rect(x, 46, 48, 44, 'lamp' if i == f else 'slate4'); im.rect(x + 2, 48, 44, 40, 'paper'); mini_dish(im, k, x + 24, 68)
    im.rect(84, 97, 152, 4, 'slate3'); im.rect(84, 97, 20 + f * 8, 4, 'red'); im.ellipse(104 + f * 8, 99, 4, 4, 'white')
    return im


def cook_game(f, skin='1'):
    """Планшет погас, руки наготове, продукты вокруг."""
    im = Img(W, H)
    table_top(im)
    im.rect(104, 4, 112, 66, 'ink'); im.rect(106, 6, 108, 62, 'slate2'); im.rect(111, 11, 98, 52, 'night'); im.line(120, 54, 144, 16, 'slate2'); im.line(126, 54, 150, 16, 'slate2'); text_mid(im, '?', 162, 24, 'phos' if f % 2 else 'greend', 5)
    im.ellipse(160, 98, 48, 21, 'ink'); im.ellipse(160, 97, 46, 19, 'fog'); im.ellipse(160, 99, 38, 14, 'white')
    for x, y in ((40, 34), (62, 46), (38, 56)):
        im.ellipse(x, y, 11, 9, 'ink'); im.ellipse(x, y, 10, 8, 'paper'); im.ellipse(x - 3, y - 3, 3, 2, 'white')
    im.rect(246, 18, 50, 30, 'ink'); im.poly([(248, 20), (294, 20), (294, 46), (248, 46)], 'yellow'); im.ellipse(262, 30, 4, 4, 'gold'); im.ellipse(280, 38, 5, 4, 'gold'); im.ellipse(284, 26, 3, 2, 'gold')
    d = (0, -3, 0, 3)[f]; sk = SKIN[skin]
    fist(im, 88, 94 + d, sk, HERO_SLEEVE, (24, 146)); fist(im, 232, 94 - d, sk, HERO_SLEEVE, (296, 146), flip=True)
    thick(im, [(94, 84 + d), (126, 58 + d)], 'ink', 6); thick(im, [(94, 84 + d), (126, 58 + d)], 'brass', 4); im.ellipse(130, 55 + d, 9, 7, 'ink'); im.ellipse(130, 55 + d, 7, 5, 'brass')
    return im


def spot(im, line=92):
    """Стол в круге света: сама лампа выше кадра."""
    wallpaper(im, line); im.poly([(130, 0), (190, 0), (262, line), (58, line)], 'slate3'); glow(im, 160, 60, 86, 'lamp', line)
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 2, W, H - line - 2, 'woodl'); im.rect(0, line + 2, W, 2, 'brass'); im.ellipse(160, line + 24, 120, 20, 'brass')


def cook_3a_tiramisu(f):
    im = Img(W, H)
    spot(im)
    plate(im, 160, 110, 84, 18)
    im.rect(104, 56, 112, 54, 'ink')
    for i, (c, h) in enumerate((('woodd', 8), ('lamp', 13), ('brass', 9), ('lamp', 13), ('woodl', 9))):
        y = 57 + sum((8, 13, 9, 13, 9)[:i]); im.rect(105, y, 110, h, c)
    im.poly([(104, 57), (118, 46), (230, 46), (216, 57)], 'ink'); im.poly([(107, 56), (119, 47), (227, 47), (214, 56)], 'wood'); im.poly([(216, 57), (230, 46), (230, 98), (216, 110)], 'ink'); im.poly([(217, 58), (229, 49), (229, 97), (217, 108)], 'brass')
    k = 5
    for _ in range(46):
        k = (k * 1103515245 + 12345) % 2147483648
        im.rect(112 + (k >> 8) % 108, ((k >> 16) + f * 12) % 46, 2, 2, 'woodd')
    im.poly([(140, 24), (196, 24), (186, 36), (150, 36)], 'ink'); im.poly([(143, 25), (193, 25), (184, 34), (152, 34)], 'fog')
    return im


def cook_3a_turkey(f):
    """Духовка светится, прихватки держат противень."""
    im = Img(W, H, 'slate1')
    im.rect(40, 0, 240, 128, 'ink'); im.rect(43, 0, 234, 125, 'fog'); im.rect(56, 8, 208, 108, 'ink'); im.rect(59, 11, 202, 102, 'redd'); glow(im, 160, 60, 100, 'gold', 113); glow(im, 160, 60, 66, 'lamp', 113)
    for y in (20, 26):
        thick(im, [(66, y), (254, y)], 'red' if f % 2 else 'gold', 2)
    im.rect(76, 94, 168, 14, 'ink'); im.rect(78, 96, 164, 10, 'slate4'); im.rect(78, 96, 164, 2, 'mist')
    blob(im, 156, 68, 56, 31, DARK_HAIR); blob(im, 156, 68, 55, 30, ('fce497', 'cd8d59', '99543a', '80432e'))
    for s in (-1, 1):
        limb(im, [(156 + s * 34, 80), (156 + s * 62, 62)], 'ink', 19); limb(im, [(156 + s * 34, 80), (156 + s * 62, 62)], 'woodl', 17); im.ellipse(156 + s * 68, 57, 7, 7, 'ink'); im.ellipse(156 + s * 68, 57, 5, 5, 'white')
    thick(im, [(124, 52), (150, 44)], 'white', 3)
    for k in range(6):
        im.ellipse(100 + k * 22, 96, 7, 3, 'green')
    steam(im, 128, 40, f, 28); steam(im, 176, 38, (f + 2) % 4, 28)
    for s, x in ((1, 62), (-1, 258)):
        limb(im, [(x - s * 60, 160), (x, 108)], 'ink', 38); limb(im, [(x - s * 60, 160), (x, 108)], HERO_SLEEVE[1], 36); blob(im, x + s * 8, 100, 25, 20, DARK_HAIR); blob(im, x + s * 8, 100, 24, 19, CLOTH['green']); limb(im, [(x + s * 12, 94), (x + s * 24, 82)], 'ink', 15); limb(im, [(x + s * 12, 94), (x + s * 24, 82)], 'green', 13)
        im.rect(x + s * 4 - 8, 98, 16, 3, 'lamp')
    return im


def cook_3a_burger(f):
    """Башня с сыром выше кружки."""
    im = Img(W, H)
    spot(im)
    plate(im, 160, 112, 72, 15); mug(im, 262, 82, 34, 32, CLOTH['blue']); steam(im, 262, 76, f, 20)
    im.rect(116, 96, 88, 14, 'ink'); im.ellipse(160, 108, 45, 7, 'ink'); im.rect(117, 97, 86, 11, 'brass'); im.ellipse(160, 107, 43, 6, 'brass')
    for i in range(3):
        y = 82 - i * 15
        im.rect(112, y + 4, 96, 11, 'ink'); im.rect(114, y + 5, 92, 9, 'woodd'); im.rect(114, y + 5, 92, 3, 'wood'); im.rect(112, y, 96, 5, 'yellow')
        for x, l in ((120 + i * 9, 10), (150 - i * 5, 16 + f * 2), (184 + i * 4, 12 + (f + i) % 4 * 2)):
            im.rect(x, y + 3, 8, l, 'yellow'); im.ellipse(x + 4, y + 3 + l, 4, 4, 'yellow')
    for x in range(110, 208, 9):
        im.ellipse(x + 5, 48, 6, 4, 'green')
    im.ellipse(160, 32, 49, 21, 'ink'); im.rect(111, 32, 98, 13, 'ink'); blob(im, 160, 32, 47, 19, HAIR['blond']); im.rect(113, 32, 94, 11, 'brass'); im.rect(113, 32, 94, 4, 'gold')
    for x, y in ((136, 22), (152, 17), (170, 20), (186, 26), (146, 28), (176, 30)):
        im.rect(x, y, 4, 2, 'lamp')
    return im


def cook_3b(f):
    """Дым, нечто с вилкой, герой хохочет на полу, по батарее стучат."""
    im = Img(W, H)
    wallpaper(im, 108)
    radiator(im, 240, 44, 7, 60); im.rect(300, 0, 7, 46, 'fog')
    for k in range(3):
        r = 10 + k * 9 + f * 2
        for a in range(120, 241, 6):
            x, y = 236 + r * math.cos(math.radians(a)), 66 + r * math.sin(math.radians(a)); im.rect(int(x), int(y), 2, 2, 'lamp')
    text(im, 'ТУК' if f % 2 else 'ТУК!', 186, 14 + f % 2 * 4, 'lamp', 2)
    im.rect(0, 68, 112, 112, 'ink'); im.rect(0, 70, 110, 110, 'fog'); im.rect(0, 70, 110, 4, 'white'); im.rect(12, 88, 86, 50, 'ink'); im.rect(15, 91, 80, 44, 'redd')
    im.poly([(20, 52), (92, 52), (84, 70), (28, 70)], 'ink'); im.poly([(23, 54), (89, 54), (82, 68), (30, 68)], 'mist')
    for dx, dy, r in ((0, 0, 20), (-16, 6, 13), (17, 5, 14), (-4, -11, 13), (10, -8, 10)):
        im.ellipse(56 + dx, 46 + dy, r + 1, r * .8 + 1, 'ink')
    for dx, dy, r in ((0, 0, 20), (-16, 6, 13), (17, 5, 14), (-4, -11, 13), (10, -8, 10)):
        im.ellipse(56 + dx, 46 + dy, r, r * .8, 'woodd')
    im.ellipse(49, 42, 3, 3, 'lamp'); im.ellipse(63, 42, 3, 3, 'lamp'); im.rect(23, 54, 66, 3, 'mist'); thick(im, [(66, 8), (60, 40)], 'fog', 4)
    for i in range(3):
        puff(im, 24 + i * 36, 16 - (f * 3 + i * 5) % 10, 15, 'slate4', 'slate3')
    j = (18, 14, 18, 14)[f]  # сидит на полу
    torso(im, 170, 84 + j, 74, H, 'ink'); torso(im, 170, 86 + j, 70, H, HERO_SLEEVE[1]); blob(im, 162, 66 + j, 18, 20, DARK_HAIR); limb(im, [(200, 104 + j), (214, 82 + j)], 'ink', 16); limb(im, [(200, 104 + j), (214, 82 + j)], HERO_SLEEVE[1], 14)
    text(im, 'ХА', 122, 36 - f, 'white', 2); text(im, 'ХА', 142, 20 + f, 'mist', 2)
    return im


# ================= Ни одной пальмы =================
def window_1(f):
    """Панельный дом снаружи: окна гаснут, в одном герой."""
    im = Img(W, H, 'slate2')
    for y in range(0, H, 38):
        im.rect(0, y, W, 2, 'slate1')
    for x in range(0, W, 46):
        im.rect(x, 0, 2, H, 'slate1')
    for r in range(4):
        for c in range(7):
            x, y = 9 + c * 46, 7 + r * 38; k = (r * 5 + c * 3) % 11
            on = k < 3 - f + (1 if k == 9 else 0) and not (r == 1 and c == 3)
            im.rect(x, y, 30, 25, 'ink'); im.rect(x + 2, y + 2, 26, 21, 'gold' if on else 'night'); im.vline(x + 15, y + 2, y + 22, 'ink'); im.rect(x - 1, y + 24, 32, 3, 'slate4')
    x, y = 141, 35
    glow(im, x + 19, y + 16, 50, 'lamp'); im.rect(x, y, 39, 34, 'ink'); im.rect(x + 2, y + 2, 35, 30, 'lamp'); shade(im, x + 19, y + 7, 26, 'ink', y + 32); im.rect(x - 2, y + 32, 43, 4, 'fog')
    drops(im, f, 'slate4', 110)
    return im


def window_2(f, skin='1'):
    """Через плечо героя: город и банка на подоконнике."""
    im = Img(W, H, 'slate1')
    im.rect(20, 0, 300, 100, 'ink'); im.rect(24, 0, 296, 98, 'fog'); city(im, 30, 0, 290, 94, f, seed=2); im.rect(178, 0, 8, 96, 'ink'); im.rect(180, 0, 4, 96, 'fog')
    im.rect(0, 98, W, 10, 'ink'); im.rect(0, 99, W, 8, 'white'); im.rect(0, 107, W, 73, 'slate2')
    glow(im, 244, 70, 56, 'lamp', 98); jar(im, 218, 38, 50, 60, .5)
    im.set(262, 46, 'white'); star(im, 258, 50, 1 + f % 3, 'white')
    back(im, 88, 16, 146, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2])
    return im


def coin(im, x, y, r=7, c='gold'):
    im.ellipse(x, y + 1, r + 1, r + 1, 'ink'); im.ellipse(x, y, r, r, c); im.ellipse(x, y, r * .6, r * .6, 'yellow' if c == 'gold' else 'gold')


def window_3a(f, skin='1'):
    """Монеты сами складываются в пальму, одного листа не хватает."""
    im = Img(W, H)
    table_top(im); glow(im, 160, 60, 110, 'brass')
    for i in range(5):
        coin(im, 160 + (0, 2, 3, 2, 0)[i], 114 - i * 14)
    for dx, dy in ((-1, .35), (-.8, -.6), (0, -1), (.85, -.55)):
        for k in range(1, 4):
            coin(im, 160 + dx * k * 17, 46 + dy * k * 11 + k * k * 1.6)
    for k in range(1, 4):  # пустое место для пятого листа
        x, y = 160 + k * 17, 46 + .35 * k * 11 + k * k * 1.6
        for a in range(0, 360, 45):
            im.rect(int(x + 7 * math.cos(math.radians(a + f * 11))), int(y + 7 * math.sin(math.radians(a + f * 11))), 2, 2, 'woodd')
    jar(im, 14, 14, 44, 54, .1)
    sk = SKIN[skin]; d = (0, 2, 4, 2)[f]
    fist(im, 84, 104, sk, HERO_SLEEVE, (30, 158)); limb(im, [(330, 160), (276, 116)], 'ink', 34); limb(im, [(330, 160), (276, 116)], HERO_SLEEVE[1], 32)
    finger(im, (228 - d, 82), (256, 100), sk, 11); blob(im, 262, 106, 21, 17, (sk[4],) * 4); blob(im, 262, 106, 20, 16, sk); coin(im, 219 - d, 78)
    return im


def window_3b(f, skin='1'):
    """Серая стена, бирюзовый постер, его свет на плечах героя."""
    im = Img(W, H, 'slate2')
    for x in range(0, W, 16):
        im.rect(x, 0, 5, H, 'slate3')
    glow(im, 190, 52, 128, 'cyan')
    im.rect(116, 2, 150, 104, 'ink'); im.rect(118, 4, 146, 100, 'white'); im.rect(122, 8, 138, 92, 'cyan'); im.ellipse(236, 26, 10, 10, 'yellow')
    im.rect(122, 52, 138, 26, 'blue'); im.poly([(122, 78), (260, 70), (260, 100), (122, 100)], 'lamp')
    for i in range(7):
        x = 126 + (i * 23 + f * 6) % 120; im.hline(x, x + 11, 56 + i * 3, 'white')
    thick(im, [(178, 88), (184, 62), (196, 38)], 'woodd', 5)
    for dx, dy in ((-28, 6), (-20, -12), (2, -20), (22, -10), (28, 8)):
        thick(im, [(196, 38), (196 + dx * .6, 34 + dy * .8), (196 + dx, 40 + dy)], 'green', 5)
    text(im, 'БАЛИ', 127, 13, 'white', 2)
    for x, y in ((118, 4), (258, 4)):
        im.rect(x, y, 7, 7, 'red')
    back(im, 62, 34, 120, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2]); thick(im, [(94, 90), (114, 100), (120, 118)], 'cyan', 3); thick(im, [(82, 48), (86, 62)], 'cyan', 2)
    return im


# ================= Ещё одну серию =================
def tv(im, x, y, w, h, c='night'):
    im.rect(x - 9, y - 9, w + 18, h + 18, 'ink'); im.rect(x - 7, y - 7, w + 14, h + 14, 'woodd'); im.rect(x - 7, y - 7, w + 14, 2, 'wood'); im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, c)


def series_1(f):
    """Сыщик в телевизоре светит лупой на купюру; герой под пледом."""
    im = Img(W, H)
    wallpaper(im, 112); glow(im, 170, 54, 150, 'cyan' if f % 2 else 'slate4', 112)
    tv(im, 84, 9, 190, 98, 'slate3')
    s = Img(190, 98, 'slate3')
    for x in range(0, 190, 14):
        s.rect(x, 0, 3, 98, 'slate2')
    s.blit(bust('npc_tv', talk=f in (0, 2)), -4, -8)
    bill(s, 118, 42, 62, 32, -4); a = (0, 5, 10, 5)[f]
    thick(s, [(126 + a, 74), (112 + a, 94)], 'ink', 7); s.ellipse(138 + a, 58, 21, 21, 'ink'); s.ellipse(138 + a, 58, 18, 18, 'white'); s.ellipse(138 + a, 58, 16, 16, 'phos'); s.ellipse(138 + a, 58, 8, 9, 'greend'); s.line(128 + a, 50, 134 + a, 44, 'white')
    im.blit(s, 84, 9); im.rect(84, 9, 190, 5, 'ink'); im.rect(84, 102, 190, 5, 'ink')
    blob(im, 62, 74, 24, 27, DARK_HAIR); torso(im, 62, 96, 128, H, 'ink'); t = Img(W, H); plaid(t, 0, 94, 140, 86); m = Img(W, H); torso(m, 62, 98, 124, H, 'red')
    for y in range(90, H):
        for x in range(140):
            if m.get(x, y) is not None and t.get(x, y) is not None:
                im.set(x, y, t.get(x, y))
    return im


def series_2(f):
    """«Следующая серия через 5»; в углу экрана отражаются часы."""
    im = Img(W, H, 'ink')
    im.rect(4, 0, 312, H, 'woodd'); im.rect(12, 0, 296, 140, 'ink'); im.rect(15, 3, 290, 134, 'night')
    text_mid(im, 'СЛЕДУЮЩАЯ СЕРИЯ', 162, 22, 'white', 3); text_mid(im, 'ЧЕРЕЗ', 116, 60, 'fog', 3)
    im.ellipse(204, 72, 31, 31, 'red'); im.ellipse(204, 72, 26, 26, 'night'); text_mid(im, '5432'[f], 208, 58, 'lamp', 6)
    for k in range(f + 1):
        a = math.radians(-90 + k * 60); im.ellipse(204 + 28 * math.cos(a), 72 + 28 * math.sin(a), 4, 4, 'lamp')
    im.ellipse(50, 92, 20, 20, 'slate1'); im.ellipse(50, 92, 17, 17, 'slate2'); thick(im, [(50, 92), (50, 80)], 'slate4', 2); thick(im, [(50, 92), (42, 86)], 'slate4', 2)
    im.line(292, 92, 268, 126, 'slate2'); im.line(298, 98, 278, 126, 'slate2')
    return im


def series_3a(f):
    """Рассвет, «Вы ещё смотрите?», плед и две ноги в носках."""
    im = Img(W, H)
    wallpaper(im, 112, 'slate3', 'slate4')
    im.rect(8, 6, 92, 76, 'ink'); im.rect(10, 8, 88, 72, 'fog'); im.rect(14, 12, 80, 64, 'redl'); im.rect(14, 28, 80, 24, 'gold'); im.dither_rect(14, 24, 80, 8, 'gold', 2); im.ellipse(54, 58, 13 + f % 2, 13 + f % 2, 'lamp')
    for i, x in enumerate(range(14, 94, 16)):
        h = 14 + i * 7 % 16; im.rect(x, 76 - h, 15, h, 'slate1')
    im.rect(52, 12, 4, 64, 'fog');
    tv(im, 124, 14, 178, 82, 'night'); text_mid(im, 'ВЫ ЕЩЁ', 214, 28, 'white', 3); text_mid(im, 'СМОТРИТЕ?', 214, 50, 'white', 3)
    im.rect(176, 74, 32, 14, 'lamp' if f % 2 else 'slate4'); text_mid(im, 'ДА', 193, 79, 'ink'); im.rect(220, 74, 32, 14, 'slate2'); text_mid(im, 'НЕТ', 237, 79, 'fog')
    plaid(im, 0, 128, W, 52)
    for i, x in enumerate((110, 160)):
        d = (0, 2, 0, -2)[f] * (1 if i else -1)
        limb(im, [(x, 140), (x + d, 104)], 'ink', 28); limb(im, [(x, 140), (x + d, 104)], 'green', 26); im.ellipse(x + d, 100, 13, 14, 'green'); im.ellipse(x + d, 94, 9, 6, 'phos'); im.rect(x - 13, 118, 26, 4, 'lamp')
    plaid(im, 0, 130, W, 50)
    return im


def series_3b(f):
    """Сон: пляж, окошко кассы с табличкой «ПЕРЕРЫВ», очереди нет."""
    im = Img(W, H, 'cyan')
    im.ellipse(52, 34, 20, 20, 'white'); im.ellipse(52, 34, 17, 17, 'yellow')
    im.rect(0, 58, W, 30, 'blue'); im.rect(0, 58, W, 2, 'white')
    for i in range(10):
        x = (i * 37 + f * 9) % 330 - 12; im.hline(x, x + 15, 64 + i * 5 % 20, 'cyan')
    s = (0, 3, 6, 3)[f]
    im.poly([(0, 84 + s), (100, 88 + s), (220, 82 + s), (320, 90 + s), (320, 180), (0, 180)], 'white'); im.poly([(0, 88 + s), (100, 92 + s), (220, 86 + s), (320, 94 + s), (320, 180), (0, 180)], 'lamp')
    for k in range(24):
        im.rect(k * 53 % 316, 100 + k * 17 % 70, 3, 1, 'gold')
    thick(im, [(268, 116), (262, 70), (276, 34)], 'ink', 11); thick(im, [(268, 116), (262, 70), (276, 34)], 'woodl', 8)
    for dx, dy in ((-46, 12), (-34, -14), (0, -26), (34, -10), (42, 16)):
        thick(im, [(276, 32), (276 + dx * .6, 26 + dy * .7), (276 + dx, 36 + dy)], 'greend', 9); thick(im, [(276, 31), (276 + dx * .6, 25 + dy * .7), (276 + dx, 35 + dy)], 'green', 6)
    im.ellipse(160, 118, 70, 8, 'gold')
    im.rect(102, 20, 116, 98, 'ink'); im.rect(104, 22, 112, 94, 'slate4'); im.rect(98, 14, 124, 14, 'ink'); im.rect(100, 16, 120, 10, 'greend'); text_mid(im, 'КАССА', 161, 18, 'white', 1)
    im.rect(114, 34, 92, 48, 'ink'); im.rect(116, 36, 88, 44, 'cyan'); im.line(124, 74, 146, 40, 'white'); im.line(130, 74, 152, 40, 'white'); im.rect(108, 82, 104, 8, 'ink'); im.rect(110, 83, 100, 6, 'woodl')
    d = f % 2
    im.rect(126, 48 + d, 70, 20, 'ink'); im.rect(128, 50 + d, 66, 16, 'paper'); text_mid(im, 'ПЕРЕРЫВ', 162, 53 + d, 'red', 2)
    return im


SHOTS = [
    ('eve-flood-1', flood_1, False), ('eve-flood-2', flood_2, False), ('eve-flood-3a-f', lambda f, skin='1': flood_3a(f, 'npc_neigh', skin), True), ('eve-flood-3a-m', lambda f, skin='1': flood_3a(f, 'npc_neigh_m', skin), True),
    ('eve-flood-3b', flood_3b, False), ('eve-flood-3c', flood_3c, True), ('eve-flood-note', flood_note, False),
    ('eve-mom-1', mom_1, False), ('eve-mom-2', mom_2, False), ('eve-mom-3a', mom_3a, True), ('eve-mom-3b', mom_3b, False),
    ('eve-course-1', course_1, True), ('eve-course-2', course_2, False), ('eve-course-3a', course_3a, False), ('eve-course-3b', course_3b, True),
    ('eve-cook-1', cook_1, False), ('eve-cook-2', cook_2, False), ('eve-cook-game', cook_game, True), ('eve-cook-3a-tiramisu', cook_3a_tiramisu, False), ('eve-cook-3a-turkey', cook_3a_turkey, False),
    ('eve-cook-3a-burger', cook_3a_burger, False), ('eve-cook-3b', cook_3b, False),
    ('eve-window-1', window_1, False), ('eve-window-2', window_2, True), ('eve-window-3a', window_3a, True), ('eve-window-3b', window_3b, True),
    ('eve-series-1', series_1, False), ('eve-series-2', series_2, False), ('eve-series-3a', series_3a, False), ('eve-series-3b', series_3b, False),
]
