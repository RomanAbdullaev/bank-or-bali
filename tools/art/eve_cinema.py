"""Вечерние кат-сцены: кинотеатр «Дождливый сеанс» (docs/evening-scenes.md). Свет — от экрана, с потолка капает."""
import math

from eve_home import DARK_HAIR, drop, glow, plaid, wallpaper
from lunch_kit import *  # noqa: F401,F403

SX, SY, SW, SH = 50, 8, 220, 78  # экран в зале


# ---------- обстановка ----------
def curtain(im, x, w, h=H):
    im.rect(x, 0, w, h, 'redd')
    for k in range(0, w, 9):
        im.rect(x + k, 0, 3, h, 'red'); im.rect(x + k + 6, 0, 2, h, 'ink')


def screen(im, pic, x=SX, y=SY):
    im.rect(x - 5, y - 5, pic.w + 10, pic.h + 10, 'ink'); im.rect(x - 3, y - 3, pic.w + 6, pic.h + 6, 'slate2'); im.blit(pic, x, y)


def head(im, x, y, r=11, c='ink'):
    """Затылок и спинка кресла."""
    im.ellipse(x, y, r, r * 1.15, c); im.rect(x - r * .4, y + r, r * .8, r * .6, c)
    im.ellipse(x, y + r * 2.2, r * 1.75, r * .9, c); im.rect(x - r * 1.75, y + r * 2.2, r * 3.5, H, c)


def rows(im, light='slate3', skip=()):
    """Два ряда затылков с бликом от экрана."""
    for n, (y, r, step, x0) in enumerate(((100, 9, 38, 18), (124, 12, 48, 0))):
        im.rect(0, y + 17, W, H, 'night' if n == 0 else 'ink')
        for i, x in enumerate(range(x0, W + 20, step)):
            if (n, i) not in skip:
                head(im, x, y - 1, r + 1, light); head(im, x, y, r, 'night' if n == 0 else 'ink')


def hall(pic, light='slate3', skip=(), people=True):
    im = Img(W, H, 'night')
    im.rect(0, 0, W, 92, 'slate1'); curtain(im, 0, 36, 92); curtain(im, 284, 36, 92)
    screen(im, pic)
    if people:
        rows(im, light, skip)
    return im


def pail(im, x, y, f, k=1.0, drip=True):
    """Ведро под течью: x — середина, y — верх."""
    im.poly([(x - 15 * k, y), (x + 15 * k, y), (x + 11 * k, y + 24 * k), (x - 11 * k, y + 24 * k)], 'ink'); im.poly([(x - 13 * k, y + 1), (x + 13 * k, y + 1), (x + 10 * k, y + 22 * k), (x - 10 * k, y + 22 * k)], 'mist'); im.rect(x - 11 * k, y + 2, 4 * k, 18 * k, 'fog')
    im.ellipse(x, y, 15 * k, 4 * k, 'ink'); im.ellipse(x, y, 13 * k, 3 * k, 'uv')
    if f == 3:
        im.ellipse(x, y, 9 * k, 2 * k, 'cyan')
    if drip and f < 3:
        drop(im, x, int(y * (.15, .5, .85)[f]))


def umbrella(im, x, y, r, c=('redl', 'red', 'redd'), stick=40):
    im.rect(x - 1, y, 4, stick, 'ink'); im.rect(x, y, 2, stick, 'fog')
    for rr, cc in ((r + 1.5, 'ink'), (r, c[1])):
        for yy in range(int(-rr * .75), 1):
            w = rr * math.sqrt(max(0, 1 - (yy / (rr * .75)) ** 2)); im.hline(int(x - w), int(x + w), y + yy, cc)
    im.poly([(x - r * .35, y), (x, y - r * .73), (x + r * .35, y)], c[0]); im.poly([(x + r * .6, y), (x + r * .3, y - r * .68), (x + r - 2, y)], c[2])
    for k in (-.75, -.25, .25, .75):
        im.ellipse(x + r * k, y + 1, r * .24, 3, 'ink')
    im.rect(x, y - r * .75 - 4, 2, 5, 'ink')


def cyborg(im, x, y, w, f=0, talk=False):
    """Киборг под зонтиком: x, y — левый верх портрета, w — его размер."""
    k = w / 128
    b = bust('npc_cyborg', talk=talk)
    im.blit(shrink(b, (0, 0, 128, 128), w, w), x, y)
    ex, ey = x + 78 * k, y + 55 * k
    im.ellipse(ex, ey, 6 * k + 1, 6 * k + 1, 'red'); im.ellipse(ex, ey, 3 * k + 1, 3 * k + 1, 'yellow' if f % 2 else 'redl')


def corn(im, x, y, k=1):
    x, y = int(x), int(y)
    im.ellipse(x, y + 1, 4 * k, 3 * k + 1, 'brass')
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 1)):
        im.ellipse(x + dx * k, y + dy * k, 2 * k, 2 * k, 'white' if dy < 1 else 'lamp')


def heap(im, cx, y, w, h, seed=5, k=1):
    """Гора попкорна: cx — середина, y — низ."""
    im.poly([(cx - w / 2, y), (cx - w * .25, y - h * .75), (cx, y - h), (cx + w * .27, y - h * .72), (cx + w / 2, y)], 'lamp')
    r = seed
    for yy in range(int(y - h), int(y) + 1, 4 * k):
        half = w / 2 * min(1, ((yy - y + h) / h + .12) ** .8)
        for xx in range(int(cx - half), int(cx + half) + 1, 6 * k):
            r = (r * 1103515245 + 12345) % 2147483648
            corn(im, xx + (r >> 9) % 4 - 2, yy + (r >> 14) % 3, k)


def tub(im, cx, y, w, h, f=0, fill=True):
    """Полосатое ведро: cx — середина, y — верх."""
    if fill:
        heap(im, cx, y + 3, w, w * .32)
    im.poly([(cx - w / 2 - 1, y), (cx + w / 2 + 1, y), (cx + w * .38 + 1, y + h + 1), (cx - w * .38 - 1, y + h + 1)], 'ink'); im.poly([(cx - w / 2 + 1, y + 1), (cx + w / 2 - 1, y + 1), (cx + w * .38, y + h), (cx - w * .38, y + h)], 'white')
    n = 5
    for i in range(0, n, 2):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        im.poly([(cx + a * w / 2 + 1, y + 1), (cx + b * w / 2, y + 1), (cx + b * w * .38, y + h), (cx + a * w * .38, y + h)], 'red')


def film(im, pts, w=9):
    """Хвост плёнки."""
    thick(im, pts, 'ink', w + 2); thick(im, pts, 'woodd', w)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = max(1, math.hypot(x1 - x0, y1 - y0)); px, py = -(y1 - y0) / d, (x1 - x0) / d
        for i in range(2, int(d), 6):
            x, y = x0 + (x1 - x0) * i / d, y0 + (y1 - y0) * i / d
            for s in (-1, 1):
                im.rect(int(x + px * s * w * .32), int(y + py * s * w * .32), 2, 2, 'lamp')


def elephant(im, x, y, k=1.0, c=('91e896', '566b35', '3e4d23')):
    """Зелёный слон боком, смотрит влево: x — середина туловища, y — земля."""
    e = lambda dx, dy, rx, ry, cc: im.ellipse(x + dx * k, y + dy * k, rx * k, ry * k, cc)
    for o, cc in ((1.6, 'ink'), (0, None)):
        for dx in (-18, -6, 14, 26):
            im.rect(x + (dx - 5) * k - o, y - 24 * k - o, 10 * k + 2 * o, 24 * k + o, cc or (c[2] if dx in (-6, 14) else c[1]))
        im.ellipse(x + 4 * k, y - 36 * k, 33 * k + o, 21 * k + o, cc or c[1]); im.ellipse(x - 34 * k, y - 46 * k, 16 * k + o, 15 * k + o, cc or c[1])
        limb(im, [(x - 46 * k, y - 42 * k), (x - 52 * k, y - 24 * k), (x - 50 * k, y - 8 * k), (x - 57 * k, y - 5 * k)], cc or c[1], 8 * k + 2 * o)
    thick(im, [(x + 36 * k, y - 40 * k), (x + 42 * k, y - 26 * k)], c[2], 2)
    e(-24, -45, 10, 14, 'ink'); e(-24, -45, 9, 13, c[2]); e(-25, -46, 6, 9, c[1])
    e(4, -48, 20, 5, c[0]); im.rect(int(x - 42 * k), int(y - 50 * k), max(2, int(3 * k)), max(2, int(3 * k)), 'white'); im.rect(int(x - 42 * k), int(y - 50 * k), max(1, int(2 * k)), max(1, int(2 * k)), 'ink')
    im.poly([(x - 44 * k, y - 34 * k), (x - 38 * k, y - 34 * k), (x - 49 * k, y - 24 * k)], 'white')


def clock(im, x, y, r, h, m):
    im.ellipse(x, y, r + 2, r + 2, 'ink'); im.ellipse(x, y, r, r, 'gold'); im.ellipse(x, y, r - 2, r - 2, 'white')
    for a, l, w in ((h * 30 + m * .5, .5, 3), (m * 6, .75, 2)):
        a = math.radians(a - 90); thick(im, [(x, y), (x + r * l * math.cos(a), y + r * l * math.sin(a))], 'ink', w)


def signboard(im, x, y, s, k=2, on=True, w=None):
    w = w or sum((len(glyph(ch)[0]) + 1) * k for ch in s) + 12
    im.rect(x - w // 2 - 2, y - 2, w + 4, 5 * k + 12, 'ink'); im.rect(x - w // 2, y, w, 5 * k + 8, 'redd'); text_mid(im, s, x, y + 4, 'lamp' if on else 'gold', k)
    for i in range(0, w, 8):
        c = 'yellow' if (i // 8 + on) % 2 else 'brass'
        im.rect(x - w // 2 + i, y - 1, 2, 2, c); im.rect(x - w // 2 + i, y + 5 * k + 7, 2, 2, c)


def seat(im, x, y, w=70, h=70):
    im.rect(x - 1, y + 7, w + 2, h, 'ink'); im.ellipse(x + w / 2, y + 9, w / 2 + 1, 10, 'ink'); im.rect(x, y + 9, w, h, 'red'); im.ellipse(x + w / 2, y + 10, w / 2, 9, 'red'); im.ellipse(x + w / 2, y + 7, w * .36, 4, 'redl'); im.rect(x + w - 7, y + 12, 7, h, 'redd')


def wave(im, x, y, sk, f, s=1):
    """Приветственно поднятая ладонь: x, y — середина ладони."""
    t = (-3, 0, 3, 0)[f]
    for i, dx in enumerate((-8, -3, 3, 8)):
        a, b = (x + dx, y - 5), (x + dx * 1.35 + t, y - 22 + abs(i - 1.5) * 2)
        limb(im, [a, b], sk[4], 8)
        limb(im, [a, b], sk[1], 6)
    limb(im, [(x - s * 8, y + 2), (x - s * 18 + t, y - 6)], sk[4], 8); limb(im, [(x - s * 8, y + 2), (x - s * 18 + t, y - 6)], sk[1], 6)
    blob(im, x, y, 13, 12, (sk[4],) * 4); blob(im, x, y, 12, 11, sk)


# ================= «Киборг-убийца» =================
def block_1(f):
    s = Img(SW, SH, 'redd')
    for x in range(0, SW, 4):
        s.rect(x, 0, 1, SH, 'ink')
    s.ellipse(110, 40, 96, 34, 'ink'); text_mid(s, 'КИБОРГ-', 112, 12, 'fog', 4); text_mid(s, 'УБИЙЦА', 112, 46, 'redl' if f % 2 else 'red', 4)
    im = hall(s, 'redd', skip=((0, 4), (1, 3)))
    for y in range(6, 90, 2):  # луч проектора
        if (y // 2 + f) % 3 == 0:
            im.hline(276, 284, y, 'slate3')
    pail(im, 160, 94, f)
    return im


def bag(im, x, y, w, h, word='ЧИПСЫ', k=2):
    im.poly([(x - 1, y), (x + w + 1, y - 3), (x + w - 4, y + h), (x + 5, y + h)], 'ink'); im.poly([(x + 1, y + 2), (x + w - 1, y - 1), (x + w - 6, y + h), (x + 7, y + h)], 'yellow')
    for i in range(0, w - 4, 6):
        im.poly([(x + i, y + 2), (x + i + 3, y - 4), (x + i + 6, y + 2)], 'gold')
    im.poly([(x + w * .72, y + 2), (x + w - 2, y), (x + w - 7, y + h), (x + w * .72, y + h)], 'gold'); im.ellipse(x + w * .45, y + h * .5, w * .4, 5 * k * .5 + 9, 'red'); text_mid(im, word, int(x + w * .45), int(y + h * .5 - 2.5 * k), 'white', k)
    for a, b in (((.1, .2), (.2, .3)), ((.85, .3), (.78, .45)), ((.15, .8), (.25, .72))):
        im.line(int(x + w * a[0]), int(y + h * a[1]), int(x + w * b[0]), int(y + h * b[1]), 'white')


def block_2(f):
    im = Img(W, H, 'night')
    im.rect(0, 0, 176, 126, 'ink'); im.rect(4, 0, 168, 122, 'uv')
    s = Img(168, 122, 'uv')
    for x in range(0, 168, 26):
        s.rect(x, 50 + x % 40, 22, 80, 'night')
    drops(s, f, 'cyan', 60, 122); umbrella(s, 84, 34, 62, stick=70); cyborg(s, 30, 22, 104, f, f in (0, 2)); im.blit(s, 4, 0)
    glow(im, 176, 60, 70, 'uv')
    d = (0, 2, 0, -2)[f]
    seat(im, 200, 96, 130, 90)
    sk = SKIN['1']; bag(im, 206 + d, 44, 76, 86)
    fist(im, 248 + d, 34, sk, CLOTH['green'], (326, 4), flip=True, cuff=None); im.rect(232 + d, 42, 34, 12, 'gold'); im.rect(232 + d, 42, 34, 2, 'ink')
    for i in range(1 + f % 3):
        r = 14 + i * 9
        for a in range(140, 221, 7):
            im.rect(int(206 + r * math.cos(math.radians(a))), int(84 + r * math.sin(math.radians(a))), 2, 2, 'lamp')
    return im


def block_3a(f):
    im = Img(W, H, 'redd')
    for i in range(16):
        a, b = math.radians(i * 22.5 + f * 4), math.radians(i * 22.5 + 11 + f * 4)
        im.poly([(160, 52), (160 + 330 * math.cos(a), 52 + 330 * math.sin(a)), (160 + 330 * math.cos(b), 52 + 330 * math.sin(b))], 'brass' if i % 2 else 'gold')
    for x in (34, 286):
        head(im, x, 64, 25, 'ink')
    im.rect(0, 116, W, H, 'ink')
    seat(im, 88, 52, 144, 130); p = bust('npc_crunch', mouth='o', eyes='wide'); im.blit(p, 96, -4); im.rect(96, 122, 128, 60, CLOTH['green'][1])
    c = 'debd52'; im.ellipse(160, 74, 13, 8, 'ink'); im.ellipse(160, 74, 12, 7, 'yellow'); im.ellipse(158, 73, 6, 3, 'gold')
    for s in (-1, 1):
        im.ellipse(160 + s * 24, 72, 10, 9, SKIN['1'][1]); im.ellipse(160 + s * 25, 73, 6, 4, SKIN['1'][2])
    fist(im, 190, 92, SKIN['1'], CLOTH['green'], (240, 140), flip=True, cuff=None)
    if f % 2:
        drop(im, 128, 34)
    return im


def block_3b(f):
    im = Img(W, H, 'night')
    im.rect(196, 0, 124, 84, 'ink'); s = Img(118, 80, 'uv'); cyborg(s, 24, 0, 76, f, True); drops(s, f, 'cyan', 24, 80); im.blit(s, 200, 0)
    d = (0, 3, -1, 2)[f]
    bag(im, -8 + d, 26 - f % 2 * 2, 234, 170, 'МАКСИ', 7)
    fist(im, 208 + d, 98, SKIN['1'], CLOTH['green'], (330, 150), flip=True, cuff=None)
    for x, y in ((70, 10), (120, 4), (160, 14)):
        im.ellipse(x, y + f * 2, 9, 5, 'ink'); im.ellipse(x, y + f * 2, 8, 4, 'yellow'); im.ellipse(x - 2, y - 1 + f * 2, 4, 2, 'gold')
    text(im, 'ХРУМ', 20 + d, 42 - f % 2 * 2, 'red' if f % 2 else 'redd', 4)
    return im


def cyborg_poster(im, x, y, w, h, f):
    im.rect(x - 2, y - 2, w + 4, h + 4, 'ink'); im.rect(x, y, w, h, 'redd'); im.dither_rect(x, y, w, h // 2, 'ink', 2)
    s = Img(w, h - 18); umbrella(s, w // 2, 26, int(w * .42), ('white', 'fog', 'mist'), 40); cyborg(s, w // 2 - 36, 18, 72, f); im.blit(s, x, y)
    im.rect(x, y + h - 18, w, 18, 'ink'); text_mid(im, 'КИБОРГ', x + w // 2 + 1, y + h - 14, 'redl', 2)


def block_3c(f):
    im = Img(W, H)
    wallpaper(im, 110)
    glow(im, 160, 52, 90, 'red' if f % 2 else 'slate3', 110)
    cyborg_poster(im, 112, 4, 96, 92, f); im.rect(108, 2, 9, 5, 'paper'); im.rect(203, 2, 9, 5, 'paper')
    pail(im, 160, 104, f, .8, False)
    if f < 3:
        drop(im, 160, 98 + f * 2)
    im.rect(238, 74, 90, 110, 'ink'); im.rect(240, 76, 80, 18, 'fog'); plaid(im, 240, 88, 82, 94)
    im.rect(10, 70, 60, 6, 'ink'); im.rect(12, 71, 56, 4, 'woodl'); im.rect(22, 48, 14, 22, 'ink'); im.rect(23, 49, 12, 20, 'green'); im.rect(38, 54, 10, 16, 'ink'); im.rect(39, 55, 8, 14, 'blue')
    return im


# ================= Свидание вслепую =================
def date_1(f, skin='1'):
    im = Img(W, H, 'night')
    glow(im, 160, 20, 170, 'slate2')
    for x in (4, 122, 240):
        seat(im, x, 66, 108, 120)
    im.rect(140, 82, 74, 26, 'ink'); im.rect(142, 84, 70, 22, 'white'); text_mid(im, 'ЗАНЯТО', 178, 90, 'red', 2); im.line(150, 84, 176, 70, 'fog'); im.line(204, 84, 178, 70, 'fog')
    j = (0, -1, 0, 1)[f]
    im.poly([(24, 10 + j), (124, 4 + j), (128, 62 + j), (28, 68 + j)], 'ink'); im.poly([(26, 12 + j), (122, 6 + j), (126, 60 + j), (30, 66 + j)], 'paper')
    text(im, 'РЯД 5', 36, 17 + j, 'uv', 2); text(im, 'МЕСТО 6', 36, 32 + j, 'uv', 2); im.line(36, 47 + j, 92, 44 + j, 'uv'); text(im, 'Р А', 98, 48 + j, 'red', 2)
    for y in range(12, 62, 7):
        im.rect(119, y + j, 3, 3, 'night')
    fist(im, 50, 78 + j, SKIN[skin], HERO_SLEEVE, (-6, 150))
    return im


def date_2(f, key):
    im = Img(W, H, 'night')
    glow(im, 160, 0, 190, 'blue' if f % 2 else 'uv')
    for x in (-60, 44, 170, 294):
        seat(im, x, 34, 108, 150)
    p = bust(key, blink=f == 3, talk=f == 0); im.blit(p, 34, -2); im.rect(34, 124, 128, 60, cloth_ramp(NAMED[key]['cloth'])[1])
    shade(im, 224, 14, 118, 'ink'); im.line(204, 28, 200, 44, 'cyan'); im.line(200, 44, 203, 56, 'cyan'); thick(im, [(168, 92), (178, 84), (190, 80)], 'cyan', 1)
    im.rect(146, 104, 40, 80, 'ink'); im.rect(148, 106, 36, 76, 'woodl'); im.rect(148, 106, 36, 3, 'brass')
    d = f % 2
    limb(im, [(130, 128), (158 + d, 102)], 'ink', 19); limb(im, [(130, 128), (158 + d, 102)], cloth_ramp(NAMED[key]['cloth'])[1], 17); limb(im, [(206, 128), (176 + d, 102)], 'slate4', 19); limb(im, [(206, 128), (176 + d, 102)], 'ink', 17)
    return im


def pair(im, x, y, c=None):
    """Двое со спины за руку; c — один цвет для отражения."""
    a, b = (HERO_SLEEVE, CLOTH['yellow']) if c is None else ((c,) * 4, (c,) * 4)
    o = c or 'ink'
    for dx, cl in ((-17, a), (17, b)):
        im.rect(x + dx - 7, y + 58, 6, 20, o); im.rect(x + dx + 2, y + 58, 6, 20, o)
        torso(im, x + dx, y + 19, 28, y + 62, o); torso(im, x + dx, y + 20, 25, y + 60, cl[1])
        blob(im, x + dx, y + 10, 9, 10, (c or '2a191c',) * 4 if dx < 0 else ((c,) * 4 if c else HAIR['brown']))
    im.rect(x + 9, y + 10, 17, 18, c or HAIR['brown'][1])
    thick(im, [(x - 8, y + 34), (x, y + 44), (x + 8, y + 34)], o, 5)


def date_3a(f):
    im = Img(W, H, 'slate1')
    for x, h, c in ((0, 74, 'night'), (44, 88, 'slate2'), (238, 84, 'slate2'), (284, 70, 'night')):
        im.rect(x, 94 - h, 42, h, c)
        for i in range(8):
            if (i * 3 + x) % 5 < 2:
                im.rect(x + 6 + i % 3 * 12, 94 - h + 14 + i // 3 * 16, 6, 8, 'lamp')
    glow(im, 216, 60, 90, 'brass', 94)
    im.rect(140, 22, 152, 74, 'ink'); im.rect(142, 24, 148, 72, 'wood'); signboard(im, 216, 16, 'ДОЖДЛИВЫЙ СЕАНС', 2, f % 2 == 0, 160)
    im.rect(166, 46, 100, 50, 'ink'); im.rect(168, 48, 96, 48, 'gold'); im.dither_rect(168, 48, 96, 48, 'lamp', 2); im.rect(215, 48, 3, 48, 'ink')
    im.rect(0, 94, W, 86, 'night'); im.rect(0, 94, W, 2, 'slate3')
    im.ellipse(120, 124, 118, 26, 'slate2'); im.ellipse(120, 124, 112, 23, 'uv')
    r = Img(W, 80); pair(r, 90, 0, 'night')
    for y in range(40):  # отражение вверх ногами, с рябью
        for x in range(W):
            if r.get(x, 77 - y) is not None and (y + f) % 5:
                im.set(x + (1 if (y // 3 + f) % 2 else -1), 104 + y, 'night')
    for i in range(7):
        x = 30 + (i * 47 + f * 6) % 160; im.hline(x, x + 14, 108 + i * 5 % 32, ('redl', 'gold', 'cyan')[i % 3])
    pair(im, 90, 30); umbrella(im, 90, 34, 42, stick=34)
    drops(im, f, 'mist', 110)
    return im


def date_3b(f):
    im = Img(W, H, 'wood')
    for y in range(0, 112, 9):
        im.hline(0, W - 1, y, 'woodd')
        for x in range((y // 9 % 2) * 11, W, 22):
            im.vline(x, y, y + 8, 'woodd')
    im.rect(0, 112, W, 68, 'night'); im.rect(0, 112, W, 2, 'ink')
    im.rect(52, 10, 84, 42, 'ink'); im.rect(54, 12, 80, 38, 'fog'); im.rect(58, 16, 72, 30, 'gold'); im.dither_rect(58, 16, 72, 30, 'lamp', 2)
    d = (0, 7, 0, -7)[f]
    torso(im, 94, 14, 58, 50, 'ink'); torso(im, 94, 16, 54, 50, HERO_SLEEVE[2])
    for s in (-1, 1):
        k = d * s
        a, b, c = (94 + s * 14, 42), (94 + s * 20, 64), (94 + s * 22 + k, 84)
        limb(im, [a, b, c], 'ink', 18); limb(im, [a, b, c], 'uv', 16); limb(im, [c, (c[0] + s * 10, c[1] + 4)], 'ink', 13); limb(im, [c, (c[0] + s * 10, c[1] + 3)], 'woodl', 10)
    im.rect(54, 100, 82, 50, 'ink'); im.rect(56, 102, 78, 48, 'greend'); im.rect(50, 96, 90, 8, 'ink'); im.rect(52, 97, 86, 5, 'green'); im.rect(62, 110, 4, 34, 'green'); im.rect(92, 110, 4, 34, 'green')
    im.rect(196, 0, 8, 112, 'ink'); im.rect(204, 0, W, 112, 'slate2'); im.ellipse(262, 6, 60, 26, 'slate3')
    im.blit(shrink(bust('npc_tolik', eyes='wide', mouth='o' if f % 2 else 'smile'), (0, 0, 128, 128), 116, 116), 200, 0); im.rect(200, 112, 116, 70, CLOTH['night'][1])
    im.poly([(212, 66), (232, 66), (222, 94)], 'ink'); im.poly([(214, 67), (230, 67), (222, 90)], 'brass'); blob(im, 222, 60, 12, 10, (rgb('ink'),) * 0 or ('2a191c',) * 4); blob(im, 222, 60, 11, 9, ('ffffff', 'ffe5ce', 'd6bfc7', 'c03a5b')); im.ellipse(219, 56, 4, 3, 'redl')
    fist(im, 224, 94, skin_ramp('npc_tolik'), CLOTH['night'], (262, 142), flip=True, cuff=None)
    return im


# ================= Последний ряд =================
def boss_1(f):
    lit = Img(W, H, 'slate2')
    for y, x0 in ((30, -20), (84, 16)):
        for x in range(x0, W, 78):
            seat(lit, x, y, 70, 90)
    corn(lit, 40, 60, 2); im = lit
    # чья-то шляпа, знакомый дипломат
    im.ellipse(170, 36, 30, 6, 'ink'); im.ellipse(170, 35, 28, 4, 'woodl'); im.ellipse(170, 26, 17, 12, 'ink'); im.ellipse(170, 26, 15, 10, 'woodl'); im.rect(155, 29, 30, 4, 'red')
    im.rect(238, 66, 60, 40, 'ink'); im.rect(240, 68, 56, 36, 'wood'); im.rect(240, 82, 56, 2, 'ink'); im.rect(258, 60, 20, 7, 'ink'); im.rect(261, 62, 14, 5, 'slate1'); im.rect(248, 80, 7, 6, 'gold'); im.rect(281, 80, 7, 6, 'gold')
    cx, cy = ((52, 62), (170, 40), (266, 82), (120, 92))[f]
    o = Img(W, H, 'night')
    for y in range(H):
        for x in range(W):
            r = (x - cx) ** 2 + (y - cy) ** 2; p = lit.get(x, y)
            if r < 42 ** 2 or (r < 48 ** 2 and (x + y) % 2):
                o.set(x, y, p)
            elif sum(p[:3]) < 110:
                o.set(x, y, 'ink')
    for a in range(0, 360, 6):
        if a % 12 == 0:
            o.set(int(cx + 50 * math.cos(math.radians(a))), int(cy + 50 * math.sin(math.radians(a))), 'gold')
    return o


def boss_2(f):
    im = Img(W, H, 'night')
    glow(im, 160, 0, 200, ('uv', 'violet', 'uv', 'blue')[f])
    for x in (-46, 48, 164, 262):
        seat(im, x, 28, 104, 160)
    im.blit(palych(), 40, -4); im.rect(40, 122, 128, 60, 'ink')
    im.blit(bust('npc_snezh', blink=f == 3), 160, -4); im.rect(160, 122, 128, 60, cloth_ramp('redl')[1])
    tub(im, 164, 104, 58, 60)
    sn = skin_ramp('npc_snezh')
    limb(im, [(92, 134), (150, 100)], 'ink', 20); limb(im, [(92, 134), (146, 100)], 'woodd', 18); limb(im, [(238, 134), (180, 100)], 'ink', 20); limb(im, [(238, 134), (184, 100)], 'redl', 18)
    for x, s in ((156, 1), (172, -1)):
        blob(im, x, 92, 13, 11, (sn[4],) * 4); blob(im, x, 92, 12, 10, sn)
    for i in range(4):
        limb(im, [(158 + i * 5, 86), (160 + i * 5, 97)], sn[4], 6); limb(im, [(158 + i * 5, 86), (160 + i * 5, 97)], sn[0 if i % 2 else 1], 4)
    heart = (164, 66 - f * 2)
    for dx in (-3, 3):
        im.ellipse(heart[0] + dx, heart[1], 4, 4, 'redl')
    im.poly([(heart[0] - 7, heart[1] + 2), (heart[0] + 7, heart[1] + 2), (heart[0], heart[1] + 10)], 'redl')
    return im


def boss_3a(f):
    im = Img(W, H, 'fog')
    for i in range(14):
        a, b = math.radians(i * 360 / 14 + f * 5), math.radians(i * 360 / 14 + 12 + f * 5)
        im.poly([(120, 50), (120 + 330 * math.cos(a), 50 + 330 * math.sin(a)), (120 + 330 * math.cos(b), 50 + 330 * math.sin(b))], 'white')
    for x in (-40, 58, 176, 274):
        seat(im, x, 44, 104, 150)
    p = palych(mouth='flat')
    for y in range(100):  # белый как билет
        for x in range(128):
            q = p.get(x, y)
            if q is not None and q[0] > 150 and q[0] > q[2] + 20:
                p.set(x, y, tuple(int(v + (240 - v) * .72) for v in q[:3]) + tuple(q[3:]))
    im.blit(p, 46, -2); im.rect(46, 124, 128, 60, 'ink'); drop(im, 78, 24 + f * 4)
    im.blit(bust('npc_snezh', mouth='grin', eyes='wide'), 164, -2); im.rect(164, 124, 128, 60, cloth_ramp('redl')[1])
    sn = skin_ramp('npc_snezh')
    limb(im, [(280, 128), (300, 66)], 'ink', 20); limb(im, [(280, 128), (300, 66)], 'redl', 18); wave(im, 300, 48, sn, f)
    for i, (x, y) in enumerate(((22, 30), (40, 72), (152, 14), (168, 92), (190, 104), (24, 96), (150, 108), (58, 12))):
        corn(im, x, y + (f + i) % 2 * 2, 2)
    return im


def boss_3b(f):
    im = Img(W, H, 'night')
    curtain(im, 0, 30, 104); curtain(im, 290, 30, 104)
    im.poly([(26, 0), (294, 0), (262, 86), (58, 86)], 'ink'); im.poly([(30, 0), (290, 0), (259, 83), (61, 83)], ('cyan', 'fog', 'cyan', 'blue')[f])
    s = bust('npc_cyborg', talk=f in (0, 2)); s = shrink(s, (0, 0, 128, 100), 106, 83); im.blit(s, 107, 0)
    for r, y in enumerate((92, 100)):
        im.rect(0, y, W, 9, 'ink')
        for x in range(8, W, 22):
            im.rect(x, y - 3, 17, 10, 'redd' if r else 'red')
    im.ellipse(160, 88, 6, 6, 'white'); im.ellipse(160, 89, 5, 6, 'ink'); torso(im, 160, 94, 20, 106, 'ink')  # герой в первом ряду
    im.rect(0, 109, W, 80, 'ink')
    for c, o in (('slate3', 1.5), ('ink', 0)):  # две слившиеся тени в последнем ряду
        im.ellipse(262, 82 - o, 15 + o, 18 + o, c); im.ellipse(284, 86 - o, 14 + o, 17 + o, c); torso(im, 256, 98 - o, 62 + 2 * o, H, c); torso(im, 294, 100 - o, 56 + 2 * o, H, c)
    return im


# ================= «Зелёный слон» =================
def art_1(f, skin='1'):
    im = Img(W, H, 'slate2')
    for y in range(0, 112, 9):
        im.hline(0, W - 1, y, 'slate1')
    im.rect(0, 112, W, 68, 'night'); im.rect(0, 112, W, 2, 'ink')
    im.rect(128, 0, 168, 112, 'ink'); im.rect(131, 2, 162, 107, 'gold'); im.rect(135, 6, 154, 99, 'paper')
    text_mid(im, 'ЗЕЛЁНЫЙ СЛОН', 213, 14, 'greend', 2); elephant(im, 224, 84, .85)
    text_mid(im, '3 ЧАСА', 172, 88, 'red', 2); text_mid(im, 'БЕЗ СЛОВ', 248, 88, 'red', 2)
    for x in (134, 212, 288):
        im.rect(x - 2, 0, 5, 3, 'white' if (f + x) % 2 else 'lamp')
    back(im, 66, 30, 78, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2]); drops(im, f, 'mist', 120)
    im.rect(104, 82, 5, 40, 'ink'); im.rect(105, 82, 3, 40, 'gold'); im.ellipse(106, 81, 5, 5, 'gold'); thick(im, [(106, 88), (118, 98), (128, 100)], 'red', 4)
    return im


def art_2(f):
    s = Img(SW, SH, 'lamp'); s.rect(0, 62, SW, 16, 'gold'); s.rect(20, 0, 30, 62, 'fog'); s.rect(20, 0, 2, 62, 'mist'); elephant(s, 118, 68, .95)
    im = hall(s, people=False)
    clock(im, 296, 22, 14, 11 - f * 2, 60 - f * 15)
    im.rect(0, 112, W, 70, 'ink')
    for x in range(-10, W, 52):
        im.rect(x, 98, 46, 90, 'ink'); im.rect(x + 1, 99, 44, 90, 'redd'); im.rect(x + 1, 99, 44, 2, 'red')
    blob(im, 74, 100, 13, 12, HAIR['brown']); im.ellipse(66, 97, 8, 4, 'ink')
    text(im, 'ХР', 82 + f * 2, 78 - f * 3, 'white', 2)
    blob(im, 160, 88, 13, 15, DARK_HAIR); im.rect(148, 102, 24, 10, 'slate4')
    j = -1 if f == 2 else 0
    blob(im, 246, 84 + j, 14, 15, HAIR['grey']); im.ellipse(246, 76 + j, 14, 9, 'ink'); im.ellipse(246, 75 + j, 13, 8, 'night'); limb(im, [(234, 101), (258, 101)], 'ink', 11); limb(im, [(234, 101), (258, 101)], 'red', 9); limb(im, [(256, 102), (262, 120)], 'red', 7)
    limb(im, [(270, 108), (264, 88)], SKIN['1'][1], 5)
    return im


def art_3a(f):
    im = Img(W, H, 'green')
    for i in range(9):
        r = 74 + i * 15
        for a in range(0, 360, 2):
            x, y = 160 + r * 1.35 * math.cos(math.radians(a)), 58 + r * .8 * math.sin(math.radians(a))
            if (a // 14 + i) % 4:
                im.rect(int(x), int(y), 2, 2, 'greend')
    im.ellipse(160, 58, 100, 56, 'ink'); im.ellipse(160, 58, 97, 53, 'greend')
    if f == 2:
        thick(im, [(66, 58), (110, 74), (160, 80), (210, 74), (254, 58)], 'ink', 4)
        for x in (90, 120, 160, 200, 230):
            thick(im, [(x, 74), (x + (x - 160) * .12, 92)], 'ink', 3)
        return im
    im.ellipse(160, 58, 88, 44, 'white'); im.ellipse(160, 58, 46, 43, 'ink'); im.ellipse(160, 58, 43, 41, 'brass'); im.ellipse(160, 58, 34, 34, 'ink')
    for i, y in enumerate((58, 67, 77)):  # пустой зал в зрачке
        w = 38 + i * 6
        for x in range(160 - w // 2, 160 + w // 2 - 4, 9):
            im.rect(x, y, 7, 6, 'red' if i == 1 else 'redd')
    im.ellipse(160, 60, 4, 5, 'fog'); im.rect(155, 65, 10, 6, HERO_SLEEVE[0]); im.ellipse(142, 38, 9, 7, 'white'); im.ellipse(180, 36, 4, 3, 'white')
    im.poly([(62, 40), (110, 14), (160, 6), (210, 14), (258, 40), (210, 24), (160, 17), (110, 24)], 'ink')
    if f == 3:
        drop(im, 226, 92, 2)
    return im


def art_3b(f, skin='1'):
    im = Img(W, H, 'uv')
    for i, (x, h, c) in enumerate(((70, 60, 'redl'), (104, 78, 'cyan'), (142, 52, 'phos'), (176, 72, 'violet'), (212, 58, 'yellow'))):
        im.rect(x, 96 - h, 32, h, 'night'); im.rect(x + 5, 100 - h, 22, 9, c if (f + i) % 4 else 'slate4')
        for k in range(4):
            im.rect(x + 6 + k % 2 * 12, 118 - h + k // 2 * 14, 6, 7, 'lamp')
    im.rect(0, 96, W, 84, 'slate1')
    for i in range(16):
        x = 58 + (i * 43 + f * 5) % 194; im.hline(x, x + 20, 99 + i * 5 % 40, ('redl', 'cyan', 'phos', 'violet', 'yellow')[i % 5])
    for x, s in ((0, 1), (262, -1)):  # распахнутые двери
        im.rect(x, 0, 58, 180, 'ink'); im.rect(x + 2, 0, 54, 180, 'redd'); im.rect(x + 10, 8, 38, 72, 'ink'); im.rect(x + 12, 10, 34, 68, 'gold'); im.dither_rect(x + 12, 10, 34, 68, 'brass', 2); im.rect(x + (48 if s > 0 else 4), 90, 5, 20, 'gold')
    sk = SKIN[skin]; d = (0, -2, 0, 2)[f]
    for s in (-1, 1):
        a, b, c = (160 + s * 24, 78), (160 + s * 50, 66 + d), (160 + s * 74, 42 + d)
        limb(im, [a, b, c], 'ink', 20); limb(im, [a, b, c], HERO_SLEEVE[1], 18); wave(im, 160 + s * 80, 30 + d, sk, f, s)
    back(im, 160, 26, 76, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=sk[2]); drops(im, f, 'white', 120)
    return im


# ================= Крыло самолёта =================
def pop_1(f):
    im = Img(W, H, 'night')
    for x in range(0, W, 40):
        im.rect(x, 0, 2, 112, 'slate1')
    im.rect(0, 112, W, 68, 'ink')
    im.rect(90, 0, 214, 118, 'ink'); im.rect(94, 18, 206, 78, 'gold'); im.dither_rect(94, 18, 206, 78, 'lamp', 2); signboard(im, 198, 1, 'БУФЕТ', 2, f % 2 == 0, 206)
    lx = 198; im.poly([(lx - 16, 20), (lx + 16, 20), (lx + 24, 30), (lx - 24, 30)], 'ink'); im.poly([(lx - 14, 21), (lx + 14, 21), (lx + 20, 28), (lx - 20, 28)], 'red')
    heap(im, 198, 94, 150, 56); im.rect(92, 92, 210, 28, 'ink'); im.rect(94, 94, 206, 24, 'red'); im.rect(94, 94, 206, 3, 'redl')
    for i in range(3):
        corn(im, 150 + i * 46, 46 - (f * 5 + i * 7) % 16)
    for i in range(3):  # запах тянется к герою
        pts = [(110 - k * 7, 66 + i * 9 + 4 * math.sin(k * .9 + f * 1.57 + i)) for k in range(7)]
        thick(im, pts, 'lamp', 1)
    shade(im, 48, 34, 84, 'ink'); im.line(66, 40, 70, 54, 'gold'); thick(im, [(74, 80), (86, 88), (90, 104)], 'gold', 1)
    return im


def tag(im, x, y, s):
    im.rect(x - 1, y - 1, 24, 17, 'ink'); im.rect(x, y, 22, 15, 'yellow'); text_mid(im, s, x + 12, y + 3, 'red', 2)


def pop_2(f):
    im = Img(W, H, 'woodl')
    for x in range(0, W, 24):
        im.rect(x, 0, 12, 100, 'wood')
    im.rect(8, 18, 70, 30, 'ink'); im.rect(10, 20, 66, 26, 'night'); text_mid(im, 'ВКУСНО', 44, 28, 'lamp' if f % 2 else 'gold', 2)
    behind(im, bust('npc_kassa', talk=f in (0, 2), blink=f == 3), 74, -14, 98)
    im.rect(0, 96, W, 84, 'ink'); im.rect(0, 98, W, 82, 'red'); im.rect(0, 98, W, 4, 'redl')
    tub(im, 254, 42, 104, 70); tag(im, 243, 66, '50')
    tub(im, 48, 88, 20, 20); tag(im, 12, 95, '20')
    sk, sl = skin_ramp('npc_kassa'), cloth_ramp('violet')
    sleeve_to(im, (112, 98), (102, 112), sl); fist(im, 78, 84 if f % 2 else 85, sk, sl, (104, 112), flip=True, cuff=None)
    return im


def ad(w, h, f, word=None):
    """Реклама: запотевшая банка PEPIS."""
    s = Img(w, h, 'blue'); s.dither_rect(0, 0, w, h, 'uv', 2)
    cx = w // 2; ch = h - 14
    s.rect(cx - 25, 7, 50, ch, 'ink'); s.rect(cx - 23, 9, 46, ch - 4, 'cyan'); s.rect(cx - 23, 9, 8, ch - 4, 'white'); s.rect(cx + 14, 9, 9, ch - 4, 'blue'); s.ellipse(cx, 9, 24, 4, 'ink'); s.ellipse(cx, 9, 22, 3, 'fog')
    s.rect(cx - 23, h // 2 - 9, 46, 18, 'red'); text_mid(s, 'РЕРIS', cx + 1, h // 2 - 5, 'white', 2)
    for i, x in enumerate((-17, 8, 17, -6)):
        s.ellipse(cx + x, 18 + (i * 17 + f * 6) % (ch - 14), 2, 3, 'white')
    if word:
        text_mid(s, word[0], cx // 2 - 10, h // 2 - 5, 'white', 2); text_mid(s, word[1], w - cx // 2 + 11, h // 2 - 5, 'white', 2)
    return s


def pop_3a(f, skin='1'):
    im = hall(ad(SW, SH, f), people=False)
    im.rect(0, 92, W, 90, 'ink'); seat(im, 70, 58, 180, 130)
    heap(im, 160, 180, 250, 122, k=2)
    sk = SKIN[skin]
    im.ellipse(160, 90, 38, 13, 'ink'); im.ellipse(160, 90, 36, 11, sk[1]); im.rect(126, 82, 68, 5, sk[2])
    for s in (-1, 1):
        im.ellipse(160 + s * 16, 90, 9, 7, 'white'); im.ellipse(160 + s * 16 + (0, 0, 2, 0)[f], 86, 4, 4, 'ink'); im.set(161 + s * 16, 84, 'white'); thick(im, [(160 + s * 8, 78), (160 + s * 25, 77)], '2a191c', 3)
        if f == 3:
            im.ellipse(160 + s * 16, 90, 9, 7, sk[2]); im.hline(152 + s * 16, 168 + s * 16, 91, 'ink')
    blob(im, 160, 69, 34, 10, DARK_HAIR)
    for x in range(112, 212, 9):
        corn(im, x, 102 + x % 4, 2)
    corn(im, 146, 60, 2); corn(im, 178, 63, 2)
    return im


def pop_3b(f, skin='1'):
    im = hall(ad(SW, SH, f, ('СКОРО', 'НАЧНЁМ')), people=False)
    im.rect(0, 92, W, 90, 'ink')
    palm(im, 152, 104, SKIN[skin], HERO_SLEEVE, (300, 176)); glow(im, 152, 92, 22, 'lamp'); corn(im, 152, 96 - f % 2, 2)
    im.poly([(30, 92), (52, 96), (44, 124), (24, 118)], 'ink'); im.poly([(32, 94), (50, 98), (43, 122), (26, 116)], 'white'); im.poly([(38, 95), (44, 97), (37, 120), (32, 118)], 'red')
    return im


# ================= Технические неполадки =================
def profile(im, x, y, s, c, hair, long=False):
    """Лицо в профиль: s=1 — смотрит вправо."""
    if long:
        blob(im, x - s * 14, y + 16, 22, 40, hair)
    im.rect(x - 12, y + 26, 22, 30, c[2]); im.ellipse(x, y, 27, 31, 'ink'); im.ellipse(x, y, 26, 30, c[1])
    im.poly([(x + s * 22, y - 8), (x + s * 34, y + 6), (x + s * 22, y + 8)], c[1]); im.line(x + s * 23, y - 8, x + s * 34, y + 6, 'ink'); im.line(x + s * 34, y + 6, x + s * 25, y + 8, 'ink')
    im.ellipse(x + s * 24, y + 14, 5, 3, 'red'); thick(im, [(x + s * 9, y - 4), (x + s * 18, y - 2)], 'ink', 2); thick(im, [(x + s * 7, y - 13), (x + s * 19, y - 12)], hair[2], 3); im.ellipse(x + s * 8, y + 9, 6, 4, 'redl')
    blob(im, x - s * 6, y - 20, 25, 15, hair); blob(im, x - s * 17, y - 5, 12, 20, hair)


def broken_1(f):
    im = Img(W, H, 'uv')
    for x in range(0, W, 30):
        im.rect(x, 50 + x * 7 % 40, 26, 130, 'night')
    drops(im, f, 'cyan', 90)
    torso(im, 92, 100, 110, H, 'ink'); torso(im, 92, 102, 106, H, 'woodd'); torso(im, 232, 100, 104, H, 'ink'); torso(im, 232, 102, 100, H, 'red')
    profile(im, 118, 56, 1, SKIN['2'], HAIR['dark']); profile(im, 206, 58, -1, SKIN['1'], HAIR['blond'], True)
    r = (6, 14, 24, 36)[f]
    for k, c in ((1.35, 'brass'), (1.18, 'woodd'), (1.0, 'ink'), (.78, 'lamp'), (.6, 'white')):
        for dx, dy, q in ((0, 0, 1), (-.5, .3, .7), (.55, -.3, .7), (.2, .6, .6)):
            im.ellipse(164 + dx * r, 60 + dy * r, r * k * q, r * k * q * .85, c)
    for x in (0, 308):  # перфорация: видно, что это плёнка
        im.rect(x, 0, 12, H, 'ink')
        for y in range(4, H, 16):
            im.rect(x + 3, y, 6, 9, 'fog')
    return im


def broken_2(f):
    im = Img(W, H, 'night')
    im.rect(0, 0, W, 104, 'slate1')
    for x in range(0, W, 40):
        im.rect(x, 0, 2, 104, 'night')
    im.rect(84, 0, 152, 88, 'ink'); im.rect(88, 0, 144, 84, 'wood'); im.dither_rect(88, 0, 144, 84, 'woodd', 2)
    p = shrink(bust('npc_kassa', eyes='wide'), (0, 0, 128, 128), 104, 104); behind(im, p, 106, -8, 84)
    j = (0, 2, 0, -2)[f]
    im.poly([(150, 62), (150, 68), (18, 112 + j), (0, 60 + j)], 'lamp')
    limb(im, [(150, 65), (170, 65)], 'ink', 11); limb(im, [(150, 65), (170, 65)], 'gold', 8); im.ellipse(149, 65, 3, 6, 'white')
    film(im, [(92, 80), (130, 74), (176, 82), (228, 72)]); film(im, [(200, 0), (214, 24), (198, 48), (222, 80)]); film(im, [(120, 0), (112, 22), (124, 34)])
    im.rect(78, 84, 164, 8, 'ink'); im.rect(80, 85, 160, 5, 'woodl')
    im.rect(0, 104, W, 76, 'ink')
    for i, x in enumerate(range(16, W, 48)):
        head(im, x, 112, 11, 'ink')
        if (i + f) % 3:
            im.rect(x + 12, 94, 11, 16, 'ink'); im.rect(x + 13, 95, 9, 13, ('cyan', 'white', 'phos')[i % 3])
    return im


def broken_3a(f, skin='1'):
    im = Img(W, H, 'redd')
    for x in range(0, W, 16):
        im.rect(x, 0, 7, H, 'red')
    signboard(im, 128, 0, '', 2, f % 2 == 0, 180); text_mid(im, 'КАССА', 180, 4, 'lamp' if f % 2 == 0 else 'gold', 2)
    im.rect(34, 20, 188, 84, 'ink'); im.rect(38, 23, 180, 78, 'gold'); im.dither_rect(38, 23, 180, 78, 'lamp', 2)
    p = shrink(bust('npc_kassa', talk=f == 0, blink=f == 3), (0, 0, 128, 128), 88, 88); behind(im, p, 60, 18, 101)
    film(im, [(82, 101), (90, 84), (76, 70), (84, 52)], 8)
    for a in (46, 54):
        im.line(a, 60, a + 26, 26, 'white')
    im.rect(26, 100, 204, 12, 'ink'); im.rect(28, 102, 200, 8, 'brass')
    bill(im, 146, 76 - f % 2, 54, 26); sk, sl = skin_ramp('npc_kassa'), cloth_ramp('violet'); fist(im, 142, 90 - f % 2, sk, sl, (110, 118), cuff=None)
    back(im, 262, 20, 104, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2])
    return im


def broken_3b(f, skin='1'):
    s = Img(SW, SH, 'night'); s.rect(4, 4, SW - 8, SH - 8, 'fog' if f % 2 else 'white'); s.rect(10, 10, SW - 20, SH - 20, 'ink'); text_mid(s, 'КОНЕЦ', 113, 24, 'white' if f % 2 else 'lamp', 6)
    im = hall(s, people=False)
    for n, y in enumerate((96, 112, 132)):
        im.rect(0, y + 4, W, H, 'ink')
        for x in range(-12 + n * 7, W, 30 + n * 8):
            im.rect(x, y, 25 + n * 7, 60, 'redd'); im.rect(x, y, 25 + n * 7, 2, 'red')
    back(im, 130, 80, 50, DARK_HAIR, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2])
    sk = SKIN[skin]  # рука с часами: два ночи
    limb(im, [(340, 172), (290, 126)], 'ink', 40); limb(im, [(340, 172), (290, 126)], HERO_SLEEVE[1], 38); limb(im, [(278, 117), (254, 104)], sk[4], 28); limb(im, [(278, 117), (254, 104)], sk[1], 26); blob(im, 240, 98, 18, 15, (sk[4],) * 4); blob(im, 240, 98, 17, 14, sk)
    limb(im, [(278, 98), (260, 126)], 'ink', 9); clock(im, 269, 111, 15, 2, 0)
    return im


SHOTS = [
    ('eve-block-1', block_1, False), ('eve-block-2', block_2, False), ('eve-block-3a', block_3a, False), ('eve-block-3b', block_3b, False), ('eve-block-3c', block_3c, False),
    ('eve-date-1', date_1, True), ('eve-date-2-f', lambda f: date_2(f, 'npc_date_f'), False), ('eve-date-2-m', lambda f: date_2(f, 'npc_date_m'), False), ('eve-date-3a', date_3a, False), ('eve-date-3b', date_3b, False),
    ('eve-boss-1', boss_1, False), ('eve-boss-2', boss_2, False), ('eve-boss-3a', boss_3a, False), ('eve-boss-3b', boss_3b, False),
    ('eve-art-1', art_1, True), ('eve-art-2', art_2, False), ('eve-art-3a', art_3a, False), ('eve-art-3b', art_3b, True),
    ('eve-pop-1', pop_1, False), ('eve-pop-2', pop_2, False), ('eve-pop-3a', pop_3a, True), ('eve-pop-3b', pop_3b, True),
    ('eve-broken-1', broken_1, False), ('eve-broken-2', broken_2, False), ('eve-broken-3a', broken_3a, True), ('eve-broken-3b', broken_3b, True),
]
