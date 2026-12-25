"""Обеденные кат-сцены: туалет (docs/lunch-scenes.md, сцены 15–19)."""
import math

from lunch_kit import *  # noqa: F401,F403


def wall(im, y1=110, f=0):
    """Холодный кафель с трещиной; в четвёртой фазе лампа мигает."""
    c = 'slate4' if f != 3 else 'slate3'
    im.rect(0, 0, W, y1, c)
    for y in range(0, y1, 16):
        im.hline(0, W - 1, y, 'mist' if f != 3 else 'slate4'); im.hline(0, W - 1, y + 1, 'slate3')
    for x in range(0, W, 16):
        im.vline(x, 0, y1 - 1, 'slate3')
    for a, b in (((250, 0), (243, 13)), ((243, 13), (251, 24)), ((251, 24), (246, 38)), ((251, 24), (260, 31))):
        im.line(a[0], a[1], b[0], b[1], 'ink')


def floor(im, y):
    im.rect(0, y, W, H - y, 'slate2'); im.rect(0, y, W, 2, 'ink')
    for x in range(-200, 520, 40):
        im.line(160 + (x - 160) // 2, y, x, H, 'slate1')
    for k in (12, 30, 56):
        im.hline(0, W - 1, y + k, 'slate1')


def shoe(im, x, y, c='wood', s=1, sole='woodd'):
    im.poly([(x - s * 8, y - 14), (x + s * 8, y - 14), (x + s * 12, y - 6), (x + s * 26, y - 3), (x + s * 27, y + 3), (x - s * 9, y + 3)], 'ink')
    im.poly([(x - s * 7, y - 13), (x + s * 7, y - 13), (x + s * 11, y - 5), (x + s * 24, y - 2), (x + s * 25, y), (x - s * 8, y)], c); im.line(x + s * 2, y - 9, x + s * 9, y - 7, 'fog'); im.rect(min(x - s * 8, x + s * 25), y, 34, 2, sole)


def roll(im, x, y, r=17, tail=0):
    """Рулон бумаги торцом."""
    if tail:
        im.rect(x + r - 7, y, 8, tail + 1, 'ink'); im.rect(x + r - 6, y, 6, tail, 'white')
    im.ellipse(x, y, r + 1, r + 1, 'ink'); im.ellipse(x, y, r, r, 'white'); im.ellipse(x, y, r * .68, r * .68, 'fog'); im.ellipse(x, y, r * .62, r * .62, 'white'); im.ellipse(x, y, r * .34, r * .34, 'ink'); im.ellipse(x, y, r * .28, r * .28, 'woodl')


# ================= Рулон пуст =================
def paper_1(f):
    """Пустая втулка, последний клочок качается."""
    im = Img(W, H)
    wall(im, H, f)
    im.rect(92, 22, 136, 14, 'ink'); im.rect(94, 24, 132, 10, 'fog'); im.rect(94, 24, 132, 3, 'white')
    for x in (94, 216):
        im.rect(x - 2, 30, 14, 42, 'ink'); im.rect(x, 30, 10, 40, 'mist'); im.rect(x, 30, 3, 40, 'white')
    im.rect(106, 50, 110, 26, 'ink'); im.rect(107, 51, 108, 24, 'brass'); im.rect(107, 53, 108, 5, 'gold'); im.rect(107, 69, 108, 6, 'woodl')
    for x in range(116, 210, 14):
        im.line(x, 52, x + 8, 74, 'woodl')
    d = (0, 3, 0, -3)[f]
    im.poly([(146, 74), (178, 74), (181 + d, 100), (170 + d, 96), (162 + d, 103), (153 + d, 97), (147 + d, 101)], 'ink'); im.poly([(147, 75), (177, 75), (179 + d, 97), (170 + d, 94), (162 + d, 100), (153 + d, 94), (149 + d, 98)], 'white')
    im.line(152, 80, 154 + d, 92, 'fog'); im.line(170, 80, 171 + d, 90, 'fog')
    return im


def partition(im, y, x0=0, x1=W):
    """Низ перегородки: всё ниже строки y видно."""
    im.rect(x0, 0, x1 - x0, y, 'slate3'); im.rect(x0, y - 8, x1 - x0, 8, 'ink'); im.rect(x0, y - 7, x1 - x0, 5, 'mist')
    for x in range(x0 + 30, x1, 90):
        im.vline(x, 0, y - 9, 'slate2')


def paper_2(f):
    """Чужие ботинки и край газеты под перегородкой."""
    im = Img(W, H)
    floor(im, 40)
    for x in (112, 176):
        im.rect(x - 10, 46, 24, 40, 'ink'); im.rect(x - 8, 46, 20, 40, 'uv'); im.rect(x - 14, 72, 32, 16, 'ink'); im.rect(x - 12, 73, 28, 14, 'blue')
        shoe(im, x, 102)
    d = (0, 0, 7, 12)[f]
    im.poly([(206, 40), (292, 40), (288, 94), (210, 88)], 'ink'); im.poly([(208, 40), (290, 40), (286, 92), (212, 86)], 'paper')
    im.rect(248, 40, 2, 49, 'papers'); text(im, 'КУРС', 254, 60, 'ink', 1); text(im, 'НОВОСТИ', 214, 60, 'ink', 1)
    for k in range(4):
        im.hline(216, 242, 69 + k * 4, 'slate4'); im.hline(254, 280, 71 + k * 4, 'slate4')
    if f >= 2:
        im.poly([(249, 40), (249 + d, 40), (246 + d * 2, 84), (249, 89)], 'ink'); im.poly([(250, 40), (248 + d, 40), (245 + d * 2, 82), (250, 87)], 'white')
    partition(im, 56)
    return im


NB = SKIN['2']


def paper_3a(f):
    """Одна рука даёт рулон, другая ждёт купюру."""
    im = Img(W, H)
    floor(im, 40); partition(im, 40)
    d = (0, -1, 0, 1)[f]
    roll(im, 100, 82 + d, 20, 22)
    fist(im, 124, 84 + d, NB, CLOTH['uv'], (176, 52), flip=True)
    palm(im, 232, 92 - d, NB, CLOTH['uv'], (300, 50))
    text_mid(im, '100', 218, 60, 'lamp', 2)
    partition(im, 46)
    return im


def paper_3b(f):
    """Рулон уезжает обратно под перегородку."""
    im = Img(W, H)
    floor(im, 40)
    x = 150 + (0, 10, 20, 30)[f]
    im.rect(20, 101, x - 20, 8, 'ink'); im.rect(20, 102, x - 20, 6, 'white')
    for k in range(24, x - 16, 16):
        im.vline(k, 102, 107, 'fog')
    roll(im, x, 90, 19)
    fist(im, x + 24, 84, NB, CLOTH['uv'], (x + 78, 44), flip=True)
    for k in range(3):
        im.hline(x - 62 + k * 5, x - 34, 78 + k * 7, 'fog')
    partition(im, 50)
    return im


def hall(im, line=98):
    """Зал банка: стена, часы работы, пол."""
    im.rect(0, 0, W, line, 'slate3'); im.rect(0, 0, W, 10, 'slate2')
    for x in range(14, W, 74):
        im.rect(x, 0, 44, 5, 'lamp')
    im.rect(0, line, W, H - line, 'slate2'); im.rect(0, line, W, 2, 'ink')


def paper_3c(f):
    """Очередь отступила от окошка на шаг."""
    im = Img(W, H)
    hall(im, 104)
    for i, (k, x, ey) in enumerate((('granny', 128, 1), ('courier', 186, 0), ('npc_fil', 244, 1))):
        im.blit(mini(bust(k, blink=(f == i), mouth='flat', eyeshape='narrow'), 78), x, 32 + i % 2 * 4)
    im.rect(120, 108, 200, 72, 'slate2')
    im.rect(116, 104, 204, 3, 'redd'); im.rect(118, 96, 5, 84, 'ink'); im.rect(119, 96, 3, 84, 'gold')  # канат
    im.rect(0, 0, 40, 180, 'ink'); im.rect(0, 0, 37, 180, 'wood'); im.rect(0, 92, 62, 88, 'ink'); im.rect(0, 94, 60, 86, 'woodl'); im.rect(0, 94, 60, 2, 'brass')
    for x in range(66, 114, 9):  # пустой шаг
        im.rect(x, 126, 5, 3, 'lamp')
    im.poly([(64, 122), (64, 133), (56, 127)], 'lamp'); im.poly([(112, 122), (112, 133), (120, 127)], 'lamp')
    for i in range(3):
        steam(im, 74 + i * 14, 104, (f + i) % 4, 34)
    return im


# ================= Репетиция лица =================
def basin(im, f, y=116):
    im.rect(58, y, 204, 64, 'ink'); im.rect(60, y + 2, 200, 62, 'white'); im.rect(60, y + 2, 200, 3, 'fog'); im.ellipse(160, y + 12, 74, 7, 'mist')


def mirror_frame(im, c='mist', edge='fog'):
    """Зеркало под портрет: лицо 128×128 ставит игра в (96, −14), низ портрета — на раме."""
    im.rect(70, 0, 180, 118, 'ink'); im.rect(73, 0, 174, 115, edge); im.rect(77, 0, 166, 112, c); im.rect(66, 114, 188, 6, 'ink'); im.rect(68, 115, 184, 4, 'fog')


def mirror_1(f):
    """Капает кран, в запотевшем зеркале — размытый силуэт."""
    im = Img(W, H)
    wall(im, H, f)
    mirror_frame(im, 'fog', 'white')
    im.ellipse(160, 46, 27, 33, 'mist'); torso(im, 160, 76, 96, 112, 'mist')
    for y in range(112, 128):
        for x in range(108, 212):
            im.set(x, y, 'slate3' if x % 16 == 0 else 'mist' if y % 16 == 0 else 'slate4')
    for y in range(0, 112):
        for x in range(77, 243):
            if (x * 3 + y * 5) % 7 == 0:
                im.set(x, y, 'fog')
    for x, y in ((96, 40), (118, 70), (214, 30), (226, 76)):
        im.vline(x, y, y + 22, 'white')
    im.rect(66, 114, 188, 6, 'ink'); im.rect(68, 115, 184, 4, 'fog')
    im.rect(150, 96, 20, 24, 'ink'); im.rect(152, 98, 16, 20, 'mist'); im.rect(152, 98, 4, 20, 'white'); im.rect(142, 92, 36, 7, 'ink'); im.rect(144, 93, 32, 5, 'fog')
    im.ellipse(160, 122 + f * 3, 2, 3, 'cyan')
    return im


def mirror_2(f, skin='1'):
    """Рука протёрла зеркало; лицо героя ставит игра."""
    im = Img(W, H)
    wall(im, H, f)
    mirror_frame(im, 'cyan', 'fog')
    for y in range(0, 112):
        for x in range(77, 243):
            if (x - 160) ** 2 / 74 ** 2 + (y - 50) ** 2 / 66 ** 2 > 1:
                im.set(x, y, 'fog' if (x + y) % 5 else 'white')
    d = (0, -3, 0, 3)[f]
    im.poly([(246 + d, 52), (276 + d, 46), (282 + d, 78), (250 + d, 84)], 'ink'); im.poly([(248 + d, 54), (275 + d, 48), (280 + d, 76), (251 + d, 82)], 'white')
    fist(im, 268 + d, 66, SKIN[skin], HERO_SLEEVE, (316, 116), flip=True)
    return im


def mirror_3a(f):
    """Улыбка: рядом точно так же улыбается плакат председателя."""
    im = Img(W, H)
    wall(im, H, 0)
    mirror_frame(im, 'cyan', 'gold')
    m = shrink(bust('chair'), (14, 4, 100, 100), 44, 44)
    im.rect(258, 30, 54, 74, 'ink'); im.rect(260, 32, 50, 70, 'paper'); im.rect(262, 34, 46, 46, 'cyan'); im.blit(m, 263, 36); text_mid(im, 'ЧЕСТНО', 286, 88, 'red')
    for i, (x, y) in enumerate(((40, 24), (24, 72), (52, 98), (300, 18))):
        star(im, x, y, 2 + (f + i) % 3, 'lamp')
    star(im, 284, 66, 2 + f % 2, 'white')
    return im


def mirror_3b(f):
    """Оскал: свет снизу, трещины, лампа мигает."""
    im = Img(W, H)
    wall(im, H, 3)
    im.dither_rect(0, 0, W, H, 'night', 2 if f != 2 else 3)
    mirror_frame(im, 'redd' if f != 2 else 'night', 'slate4')
    for y in range(60, 112):
        for x in range(77, 243):
            if (x + y * 2) % 4 == 0:
                im.set(x, y, 'red')
    for pts in (((243, 10), (226, 22), (232, 38), (216, 46)), ((226, 22), (214, 14), (208, 2)), ((232, 38), (243, 52)), ((77, 88), (92, 80), (98, 92), (108, 90)), ((92, 80), (90, 62), (80, 54))):
        for a, b in zip(pts, pts[1:]):
            im.line(a[0], a[1], b[0], b[1], 'white'); im.line(a[0] + 1, a[1], b[0] + 1, b[1], 'ink')
    return im


# ================= Всего на минутку =================
def phone_1(f):
    """Кабинка сверху: колени, телефон, цветной отсвет."""
    im = Img(W, H, 'slate2')
    for y in range(0, H, 20):
        im.hline(0, W - 1, y, 'slate1')
    for x in range(0, W, 20):
        im.vline(x, 0, H, 'slate1')
    gl = ('violet', 'redl', 'cyan', 'phos')[f]
    for r, k in ((92, 7), (70, 4), (46, 2)):
        for y in range(max(0, 62 - r), min(H, 62 + r)):
            for x in range(160 - r, 160 + r):
                if (x - 160) ** 2 + (y - 62) ** 2 < r * r and (x + y * 2) % k == 0:
                    im.set(x, y, gl)
    for x in (24, 284):
        im.rect(x, 0, 12, H, 'ink'); im.rect(x + 2, 0, 8, H, 'mist')
    for s in (-1, 1):  # ноги к зрителю
        limb(im, [(160 + s * 46, 180), (160 + s * 40, 96)], 'ink', 50); limb(im, [(160 + s * 46, 180), (160 + s * 40, 96)], 'slate3', 48); im.ellipse(160 + s * 40, 92, 17, 14, 'slate4')
        im.rect(160 + s * 40 - 13, 34, 26, 38, 'ink'); im.rect(160 + s * 40 - 11, 36, 22, 34, 'wood'); im.hline(160 + s * 40 - 6, 160 + s * 40 + 6, 48, 'fog'); im.hline(160 + s * 40 - 6, 160 + s * 40 + 6, 53, 'fog')
    phone(im, 142, 52, 36, 58, gl)
    im.rect(147, 60, 26, 18, 'white'); im.rect(147, 82, 26, 3, 'white'); im.rect(147, 88, 18, 3, 'white')
    return im


def badge(im, x, y, n):
    im.ellipse(x, y, 11, 9, 'ink'); im.ellipse(x, y, 10, 8, 'red'); text_mid(im, n, x + 1, y - 2, 'white', 1)


def note(im, x, y, c):
    im.rect(x + 8, y - 22, 5, 26, c); im.ellipse(x + 4, y + 5, 8, 6, c); im.poly([(x + 13, y - 22), (x + 24, y - 12), (x + 24, y - 4), (x + 13, y - 13)], c)


def heart(im, x, y, r, c):
    im.ellipse(x - r * .5, y - r * .3, r * .56, r * .56, c); im.ellipse(x + r * .5, y - r * .3, r * .56, r * .56, c); im.poly([(x - r * 1.0, y - r * .02), (x + r * 1.0, y - r * .02), (x, y + r)], c)


def phone_2(f):
    """Две иконки, у обеих красные кружки."""
    im = Img(W, H)
    wall(im, H, 0); im.dither_rect(0, 0, W, H, 'slate2', 2)
    phone(im, 74, 4, 172, 210, 'uv')
    im.rect(76, 10, 168, 12, 'night'); text(im, '12 28', 80, 13, 'white'); im.rect(226, 13, 12, 6, 'white')
    b = f % 2
    im.rect(94, 38 - b, 56, 56, 'ink'); im.rect(96, 40 - b, 52, 52, 'night'); note(im, 112, 72 - b, 'cyan'); note(im, 115, 74 - b, 'redl'); note(im, 113, 73 - b, 'white')
    im.rect(170, 38 + b - 1, 56, 56, 'ink'); im.rect(172, 39 + b, 52, 52, 'redl'); heart(im, 198, 64 + b, 18, 'white')
    text_mid(im, 'ТИКТАК', 123, 100, 'white', 1); text_mid(im, 'СВАЙПЕР', 199, 100, 'white', 1)
    badge(im, 148, 38 - b, '182'); badge(im, 224, 38 + b, '12')
    return im


def phone_3a(f):
    """Танцующие коты, позади крутятся часы."""
    im = Img(W, H)
    wall(im, H, 0); im.dither_rect(0, 0, W, H, 'slate2', 2)
    im.ellipse(48, 56, 31, 31, 'ink'); im.ellipse(48, 56, 29, 29, 'white')
    for k in range(12):
        a = math.radians(k * 30); im.rect(int(48 + 24 * math.cos(a)), int(56 + 24 * math.sin(a)), 2, 2, 'ink')
    a = math.radians(f * 90 - 90); thick(im, [(48, 56), (48 + 21 * math.cos(a), 56 + 21 * math.sin(a))], 'red', 2); a = math.radians(f * 30 - 60); thick(im, [(48, 56), (48 + 13 * math.cos(a), 56 + 13 * math.sin(a))], 'ink', 3)
    for k in range(3):
        im.line(84 + k * 4, 40 + k * 3, 86 + k * 4, 60, 'fog')
    phone(im, 104, 2, 150, 210, ('violet', 'redl', 'cyan', 'gold')[f])
    for i, x in enumerate((144, 214)):
        s = 1 if (f + i) % 2 else -1
        limb(im, [(x, 92), (x + s * 5, 118)], 'ink', 28); limb(im, [(x, 92), (x + s * 5, 118)], ('brass', 'mist')[i], 26)
        limb(im, [(x - 10, 92), (x - 24, 92 - s * 18)], 'ink', 11); limb(im, [(x - 10, 92), (x - 24, 92 - s * 18)], ('brass', 'mist')[i], 9)
        limb(im, [(x + 10, 92), (x + 24, 92 + s * 18)], 'ink', 11); limb(im, [(x + 10, 92), (x + 24, 92 + s * 18)], ('brass', 'mist')[i], 9)
        cat(im, x + s * 4, 58 + (f + i) % 2 * 4, HAIR['blond'] if i == 0 else CLOTH['slate4'], blink=f == 2)
    return im


def phone_3b(f):
    """Мэтч: сердце во весь экран, кафель порозовел."""
    im = Img(W, H)
    im.rect(0, 0, W, H, 'papers')
    for y in range(0, H, 16):
        im.hline(0, W - 1, y, 'redl')
    for x in range(0, W, 16):
        im.vline(x, 0, H, 'redl')
    r = 58 + (0, 4, 7, 3)[f]
    heart(im, 160, 58, r + 3, 'ink'); heart(im, 160, 58, r, 'red'); heart(im, 160, 55, r * .86, 'redl')
    text_mid(im, 'МЭТЧ!', 163, 42, 'ink', 4); text_mid(im, 'МЭТЧ!', 161, 40, 'white', 4)
    for i in range(8):
        heart(im, (24, 60, 262, 298, 36, 284, 78, 244)[i], (100, 40, 34, 90, 66, 58, 104, 108)[i] - (f * 5 + i * 3) % 18, 5 + i % 3 * 2, 'red')
    return im


# ================= Офшорный разговор =================
def stall(im, x, w, y0, y1, open_=False):
    im.rect(x, 0, w, y1, 'ink'); im.rect(x + 2, 0, w - 4, y1 - 2, 'fog' if not open_ else 'night'); im.rect(x + 2, y1 - 6, w - 4, 4, 'mist')
    if not open_:
        im.rect(x + 8, 8, w - 16, y1 - 22, 'mist'); im.rect(x + 9, 9, w - 18, y1 - 24, 'fog'); im.ellipse(x + w - 12, y1 // 2, 3, 3, 'ink'); im.rect(x + w - 16, y1 // 2 + 6, 8, 4, 'redd')


def lapel_pin(im, x, y):
    im.ellipse(x, y, 5, 4, 'ink'); im.ellipse(x, y, 4, 3, 'gold'); im.set(x - 1, y - 1, 'white')


def pavlych_1(f):
    """Ряд кабинок; под средней дверью — знакомые ботинки, на крючке пиджак."""
    im = Img(W, H)
    wall(im, 90, f); floor(im, 90)
    for x in (128, 172):
        im.rect(x - 9, 70, 22, 26, 'ink'); im.rect(x - 7, 70, 18, 26, 'slate1'); shoe(im, x, 110 - (2 if f == 1 and x == 172 else 0), 'night', 1 if x > 150 else 1, 'ink')
    for x in (4, 110, 216):
        stall(im, x, 100, 0, 80)
    im.rect(156, 4, 8, 6, 'ink'); im.rect(157, 5, 6, 4, 'gold')
    b = Img(W, H)
    b.poly([(138, 12), (160, 8), (182, 12), (190, 24), (186, 70), (134, 70), (130, 24)], 'night'); b.poly([(150, 9), (170, 9), (160, 40)], 'redd'); b.line(150, 9, 160, 42, 'slate4'); b.line(170, 9, 160, 42, 'slate4'); b.vline(160, 42, 69, 'slate3')
    b.outline('ink'); im.blit(b, 0, 0); lapel_pin(im, 148, 26); star(im, 148, 25, 1 + f % 3, 'white')
    return im


def palych_shadow(im, x, y, c, k=1.0):
    """Тень Палыча с телефоном."""
    im.ellipse(x, y, 25 * k, 30 * k, c); im.rect(x - 9 * k, y + 24 * k, 18 * k, 16 * k, c); torso(im, x, y + 32 * k, 104 * k, 116, c)
    limb(im, [(x + 46 * k, y + 62 * k), (x + 56 * k, y + 34 * k), (x + 32 * k, y + 4 * k)], c, 15 * k); im.rect(x + 24 * k, y - 14 * k, 9 * k, 28 * k, c)


def pavlych_2(f):
    """Герой прижал ухо к перегородке; на кафеле тень Палыча."""
    im = Img(W, H)
    wall(im, H, 0)
    im.ellipse(228, 60, 88, 66, 'lamp'); im.dither_rect(140, 0, 180, 126, 'gold', 4)
    palych_shadow(im, 226, 42 + (0, 1, 0, 0)[f], 'slate2')
    im.rect(126, 0, 14, H, 'ink'); im.rect(128, 0, 10, H, 'mist'); im.rect(128, 0, 3, H, 'white')
    torso(im, 74, 72, 112, H, 'ink'); limb(im, [(84, 84), (96, 56)], 'ink', 22); im.ellipse(100, 44, 22, 26, 'ink'); im.ellipse(122, 46, 5, 8, 'ink')
    limb(im, [(110, 120), (118, 96), (120, 76)], 'ink', 14)
    for k in range(3):
        if (f + k) % 4 != 3:
            im.line(144 + k * 6, 40 - k * 3, 147 + k * 6, 48, 'red'); im.line(147 + k * 6, 48, 144 + k * 6, 56 + k * 3, 'red')
    return im


def pavlych_3a(f):
    """Тень превращается в пальму и чемодан: на миг цвет Бали."""
    im = Img(W, H)
    wall(im, H, 0)
    im.ellipse(196, 60, 124, 72, 'gold'); im.ellipse(196, 60, 116, 66, 'yellow')
    for y in range(60, 128):
        w = int(116 * max(0, 1 - ((y - 60) / 66) ** 2) ** .5)
        im.hline(196 - w, 196 + w, y, 'cyan' if y < 88 else 'lamp')
    for i, y in enumerate((66, 72, 79)):
        im.hline(110 + i * 9 + f * 4, 134 + i * 9 + f * 4, y, 'white'); im.hline(230 - i * 6 + f * 4, 260 - i * 6 + f * 4, y + 2, 'white')
    im.ellipse(262, 34, 14, 14, 'white')
    c = 'slate1'; s = (0, 2, 3, 1)[f]
    limb(im, [(190, 116), (184, 80), (196, 46)], c, 11)
    for dx, dy in ((-46, 6), (-34, -18), (-6, -28), (28, -20), (46, 4), (-24, 26), (32, 26)):
        thick(im, [(196, 44), (196 + dx * .6 + s, 44 + dy * .9 - 8), (196 + dx + s, 44 + dy + 6)], c, 8)
    im.rect(226, 88, 46, 32, c); im.rect(240, 80, 18, 10, c); im.rect(243, 83, 12, 6, 'cyan'); im.vline(236, 90, 118, 'slate3'); im.vline(262, 90, 118, 'slate3')
    shade(im, 40, 24, 100, 'ink')
    return im


def pavlych_3b(f):
    """Дверь нараспашку; по коридору убегает Палыч в трусах в горошек, брюки качаются на крючке."""
    im = Img(W, H, 'slate3')
    im.rect(80, 0, 178, 106, 'lamp'); im.poly([(80, 106), (258, 106), (300, 180), (40, 180)], 'papers')
    im.rect(80, 0, 178, 3, 'gold'); im.poly([(118, 20), (222, 20), (258, 106), (80, 106)], 'paper'); im.rect(118, 0, 104, 74, 'fog')
    for x in (124, 196):
        im.rect(x, 12, 20, 62, 'woodl')
    d = (6, 3, 6, 3)[f]; s = 1 if f % 2 else -1
    for q in (-1, 1):  # ноги
        kx, ky = 170 + q * 10 + q * s * 3, 90 + d
        limb(im, [(170 + q * 9, 76 + d), (kx, ky), (kx - q * s * 9 + 2, 104 + d - (8 if q == s else 0))], 'ink', 12); limb(im, [(170 + q * 9, 76 + d), (kx, ky), (kx - q * s * 9 + 2, 104 + d - (8 if q == s else 0))], SKIN['1'][1], 10)
        im.ellipse(kx - q * s * 9 + 2, 107 + d - (8 if q == s else 0), 9, 5, 'ink')
    im.rect(149, 60 + d, 42, 21, 'ink'); im.rect(151, 60 + d, 38, 19, 'white')
    for k in range(8):
        im.rect(153 + k % 4 * 9 + k // 4 * 4, 63 + d + k // 4 * 8, 4, 4, 'red')
    torso(im, 170, 27 + d, 52, 66 + d, 'ink'); torso(im, 170, 28 + d, 50, 65 + d, 'night'); im.vline(170, 40 + d, 64 + d, 'slate3')
    im.ellipse(170, 18 + d, 14, 16, 'ink'); im.ellipse(170, 18 + d, 13, 15, SKIN['1'][1]); im.ellipse(170, 24 + d, 13, 9, 'mist')
    im.rect(200, 52 + d, 30, 22, 'ink'); im.rect(202, 54 + d, 26, 18, 'woodl'); limb(im, [(194, 44 + d), (210, 52 + d)], 'night', 11)
    im.poly([(0, 0), (80, 0), (80, 106), (40, 180), (0, 180)], 'slate4'); im.poly([(258, 0), (320, 0), (320, 180), (300, 180), (258, 106)], 'mist'); im.line(80, 0, 80, 106, 'ink'); im.line(80, 106, 40, 180, 'ink'); im.line(258, 0, 258, 106, 'ink'); im.line(258, 106, 300, 180, 'ink')
    t = (-3, 0, 3, 0)[f]  # брюки
    im.rect(36, 14, 8, 8, 'gold'); im.poly([(20, 24), (60, 24), (64 + t, 104), (46 + t, 104), (40, 50), (33 + t, 104), (15 + t, 104)], 'ink'); im.poly([(22, 26), (58, 26), (61 + t, 102), (48 + t, 102), (41, 42), (39, 42), (31 + t, 102), (18 + t, 102)], 'night'); im.rect(22, 26, 36, 5, 'wood'); im.rect(37, 26, 6, 5, 'gold')
    return im


# ================= Конверт под раковиной =================
def envelope(im, x, y, w, h, c=('paper', 'papers', 'brass'), fat=0):
    if fat:
        im.poly([(x + 4, y + h - 2), (x + w - 4, y + h - 2), (x + w - 8, y + h + fat), (x + 8, y + h + fat)], 'ink')
    im.rect(x - 1, y - 1, w + 2, h + 2, 'ink'); im.rect(x, y, w, h, c[0]); im.line(x, y + h - 1, x + w * .42, y + h * .45, c[1]); im.line(x + w - 1, y + h - 1, x + w * .58, y + h * .45, c[1])
    im.poly([(x, y), (x + w, y), (x + w / 2, y + h * .62)], c[2]); im.poly([(x + 2, y), (x + w - 2, y), (x + w / 2, y + h * .56)], c[0])


def envelope_1(f):
    """Труба, лужа, в тени под раковиной — угол конверта."""
    im = Img(W, H)
    wall(im, 84, f); floor(im, 84)
    im.rect(66, 0, 188, 34, 'ink'); im.poly([(68, 0), (252, 0), (236, 32), (84, 32)], 'white'); im.poly([(80, 22), (240, 22), (236, 32), (84, 32)], 'fog')
    im.rect(148, 32, 24, 30, 'ink'); im.rect(150, 32, 20, 28, 'mist'); im.rect(152, 32, 4, 28, 'white'); limb(im, [(160, 62), (160, 74), (184, 76), (196, 60)], 'ink', 20); limb(im, [(160, 62), (160, 74), (184, 76), (196, 60)], 'mist', 16); im.rect(188, 30, 18, 32, 'mist')
    im.ellipse(160, 106, 112, 16, 'slate1')
    im.ellipse(90, 108, 44, 8, 'blue'); im.ellipse(86, 106, 30, 4, 'cyan')
    im.poly([(184, 92), (238, 88), (246, 112), (192, 116)], 'ink'); im.poly([(186, 93), (236, 90), (243, 110), (194, 114)], 'gold'); im.line(186, 93, 216, 106, 'brass'); im.line(236, 90, 216, 106, 'brass')
    im.ellipse(172, 84 + f * 5, 2, 3, 'cyan')
    if f == 3:
        im.ellipse(172, 104, 9, 3, 'cyan')
    return im


def envelope_2(f, skin='1'):
    """Пухлый конверт, рука замерла над ним; в зеркале дверь — никого."""
    im = Img(W, H)
    wall(im, 94, 0); floor(im, 94)
    im.rect(20, 6, 88, 70, 'ink'); im.rect(23, 9, 82, 64, 'cyan'); im.rect(46, 18, 36, 55, 'ink'); im.rect(48, 20, 32, 53, 'woodl'); im.ellipse(74, 48, 2, 2, 'gold')
    for k in range(3):
        im.line(92 + k * 4, 12, 84 + k * 4, 34, 'white')
    im.ellipse(172, 122, 74, 12, 'slate1')
    envelope(im, 112, 78, 118, 42, ('lamp', 'gold', 'brass'), 6)
    d = (0, 1, 0, -1)[f]
    sk = SKIN[skin]
    limb(im, [(330, 4), (246, 40 + d)], 'ink', 34); limb(im, [(330, 4), (246, 40 + d)], HERO_SLEEVE[1], 32); limb(im, [(246, 40 + d), (240, 42 + d)], 'white', 32)
    for k in range(4):
        finger(im, (182 + k * 8, 72 + d - abs(k - 1) * 3), (208 + k * 6, 48 + d), sk, 8)
    blob(im, 220, 46 + d, 20, 15, (sk[4],) * 4); blob(im, 220, 46 + d, 19, 14, sk)
    return im


def envelope_3a(f, skin='1'):
    """Купюры веером."""
    im = Img(W, H)
    wall(im, H, 0)
    sk = SKIN[skin]
    for i in range(7):
        a = math.radians(-150 + i * 20)
        ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        P = lambda u, v: (160 + ux * u + px * v, 112 + uy * u + py * v)
        im.poly([P(20, -14), P(94, -14), P(94, 14), P(20, 14)], 'ink'); im.poly([P(22, -12), P(92, -12), P(92, 12), P(22, 12)], 'green'); im.poly([P(26, -9), P(88, -9), P(88, 9), P(26, 9)], 'phos')
        cx, cy = P(70, 0); im.ellipse(cx, cy, 8, 8, 'greend'); im.rect(cx - 1, cy - 4, 3, 8, 'phos')
    fist(im, 160, 110, sk, HERO_SLEEVE, (170, 176))
    for i, (x, y) in enumerate(((50, 40), (270, 44), (40, 96), (286, 100))):
        star(im, x, y, 2 + (f + i) % 4, 'lamp')
    im.ellipse(138, 118 + f * 3, 2, 3, 'cyan')
    return im


def envelope_3b(f, skin='1'):
    """Развёрнутая туалетная бумага со смайликом."""
    im = Img(W, H)
    wall(im, H, 0)
    im.poly([(86, 6), (234, 10), (230, 124), (90, 120)], 'ink'); im.poly([(88, 8), (232, 12), (228, 122), (92, 118)], 'white')
    for y in (36, 64, 92):
        for x in range(90, 230, 6):
            im.rect(x, y, 3, 1, 'fog')
    im.line(160, 10, 158, 120, 'fog')
    im.ellipse(160, 62, 35, 35, 'blue'); im.ellipse(160, 62, 32, 32, 'white')
    im.ellipse(148, 52, 4, 6, 'blue'); im.ellipse(172, 52, 4, 6, 'blue') if f != 2 else im.rect(166, 52, 12, 3, 'blue')
    thick(im, [(143, 70), (150, 79), (160, 82), (170, 79), (177, 70)], 'blue', 3)
    fist(im, 88, 92, SKIN[skin], HERO_SLEEVE, (30, 150)); fist(im, 232, 92, SKIN[skin], HERO_SLEEVE, (290, 150), flip=True)
    return im


def envelope_3c(f):
    """У клиента в окошке вместо головы — конверт."""
    im = Img(W, H)
    hall(im, 100)
    torso(im, 160, 72, 118, 120, 'ink'); torso(im, 160, 74, 114, 120, 'wood'); im.poly([(146, 74), (174, 74), (160, 100)], 'white'); im.poly([(156, 80), (164, 80), (166, 108), (160, 114), (154, 108)], 'redd')
    d = (0, 1, 2, 1)[f]
    envelope(im, 112, 14 + d, 96, 60, ('lamp', 'gold', 'brass'))
    for x in (132, 188):
        im.rect(x - 4, 58 + d, 8, 3, 'ink')
    im.rect(0, 0, 60, 120, 'ink'); im.rect(0, 0, 57, 118, 'wood'); im.rect(260, 0, 60, 120, 'ink'); im.rect(263, 0, 57, 118, 'wood')
    im.rect(0, 112, W, 68, 'ink'); im.rect(0, 114, W, 66, 'woodl'); im.rect(0, 114, W, 2, 'brass')
    im.poly([(120, 118), (196, 118), (204, 136), (112, 136)], 'paper')
    return im


SHOTS = [
    ('lunch-paper-1', paper_1, False), ('lunch-paper-2', paper_2, False), ('lunch-paper-3a', paper_3a, False), ('lunch-paper-3b', paper_3b, False), ('lunch-paper-3c', paper_3c, False),
    ('lunch-mirror-1', mirror_1, False), ('lunch-mirror-2', mirror_2, True), ('lunch-mirror-3a', mirror_3a, False), ('lunch-mirror-3b', mirror_3b, False),
    ('lunch-phone-1', phone_1, False), ('lunch-phone-2', phone_2, False), ('lunch-phone-3a', phone_3a, False), ('lunch-phone-3b', phone_3b, False),
    ('lunch-pavlych-1', pavlych_1, False), ('lunch-pavlych-2', pavlych_2, False), ('lunch-pavlych-3a', pavlych_3a, False), ('lunch-pavlych-3b', pavlych_3b, False),
    ('lunch-envelope-1', envelope_1, False), ('lunch-envelope-2', envelope_2, True), ('lunch-envelope-3a', envelope_3a, True), ('lunch-envelope-3b', envelope_3b, True), ('lunch-envelope-3c', envelope_3c, False),
]
