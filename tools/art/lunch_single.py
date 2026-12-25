"""Обеденные сцены в один экран: неделя 1, тихий обед, обед за столом, намёк на турагентов."""
import math

from lunch_kit import *  # noqa: F401,F403
from lunch_canteen import RIMMA_SLEEVE, VC, VS, counter  # noqa: F401
from lunch_smoke import TC, TS
from lunch_wc import envelope, floor, partition, shoe, wall


def mash(im, x, y, rx, ry):
    blob(im, x, y + 1, rx + 1, ry + 1, ('cd8d59',) * 4); blob(im, x, y, rx, ry, ('ffffff', 'fce497', 'debd52', 'cd8d59'))


# ================= Неделя 1 =================
def week1_1(f):
    """Тётя Валя кладёт на тарелку вторую котлету."""
    im = Img(W, H, 'slate3')
    tiles(im, 96)
    im.blit(bust('valya', talk=f in (0, 2)), 30, -18)
    counter(im)
    plate(im, 214, 112, 62, 18); mash(im, 238, 108, 24, 10); cutlet(im, 192, 108, 22, 10, 3)
    d = (0, 3, 6, 3)[f]
    sleeve_to(im, (146, 96), (166, 108), VC)
    thick(im, [(214, 78 + d), (176, 62 + d)], 'ink', 6); thick(im, [(214, 78 + d), (176, 62 + d)], 'fog', 4); im.poly([(204, 78 + d), (246, 78 + d), (240, 86 + d), (210, 86 + d)], 'ink'); im.poly([(207, 79 + d), (243, 79 + d), (238, 84 + d), (212, 84 + d)], 'fog')
    cutlet(im, 226, 71 + d, 21, 10, 8)
    fist(im, 172, 64 + d, VS, VC, (164, 110), cuff=None)
    steam(im, 184, 98, f, 22); steam(im, 226, 58, (f + 2) % 4, 22)
    return im


def week1_2(f):
    """Толик навалился на стол; на салфетке — дом без окон."""
    im = Img(W, H, 'slate3')
    room(im, 98)
    behind(im, bust('npc_tolik', talk=f in (0, 2), eyeshape='big'), 34, -10, 98)
    sleeve_to(im, (48, 98), (60, 116), TC); fist(im, 104, 110, TS, TC, (58, 118), cuff=None)
    im.poly([(182, 78), (284, 70), (294, 126), (188, 134)], 'ink'); im.poly([(184, 80), (282, 72), (291, 124), (190, 131)], 'white')
    for a, b in (((210, 98), (262, 94)), ((210, 98), (212, 124)), ((262, 94), (264, 120)), ((212, 124), (264, 120)), ((204, 100), (234, 80)), ((234, 80), (268, 95))):
        thick(im, [a, b], 'uv', 2)
    im.rect(231, 108, 12, 14, 'uv'); im.rect(233, 110, 8, 12, 'white')
    if f % 2:
        text(im, 'ОКНА', 268, 84, 'red', 1)
    sleeve_to(im, (146, 98), (160, 116), TC); thick(im, [(204, 106), (186, 86)], 'ink', 5); thick(im, [(204, 106), (186, 86)], 'gold', 3); fist(im, 184, 104, TS, TC, (158, 120), cuff=None)
    return im


def week1_3(f):
    """Лёша застыл с ложкой, соседи отодвинули стулья."""
    im = Img(W, H, 'slate3')
    room(im, 98)
    behind(im, bust('npc_lesha', eyeshape='big', eyes='wide', mouth='o', talk=True), 96, -14, 98)
    for k, x in (('npc_kirill', -18), ('npc_masha', 262)):
        im.blit(mini(bust(k, eyes='wide', mouth='flat'), 78), x, 24)
        im.rect(max(0, x - 2), 98, 84, 4, 'woodl')
    for s, x in ((-1, 76), (1, 244)):
        for k in range(3):
            im.line(x, 62 + k * 10, x + s * -9, 62 + k * 10, 'fog')
    im.ellipse(160, 118, 40, 11, 'ink'); im.ellipse(160, 116, 39, 10, 'white'); im.ellipse(160, 116, 32, 7, 'redd')
    LS, LC = skin_ramp('npc_lesha'), cloth_ramp('blue')
    sleeve_to(im, (214, 98), (234, 110), LC); thick(im, [(222, 74), (186, 68)], 'ink', 5); thick(im, [(222, 74), (186, 68)], 'fog', 3); im.ellipse(184, 68, 9, 6, 'ink'); im.ellipse(184, 68, 7, 4, 'fog'); im.ellipse(184, 67, 5, 2, 'redd')
    fist(im, 224, 76, LS, LC, (238, 112), flip=True)
    im.ellipse(184, 78 + f * 9, 2, 3, 'redd')
    return im


def week1_4(f):
    """Римма щёлкает на счётах рядом с тарелкой."""
    im = Img(W, H, 'slate3')
    room(im, 94)
    behind(im, bust('npc_rimma', talk=f in (0, 2)), 30, -16, 94)
    plate(im, 62, 120, 42, 12); cutlet(im, 62, 116, 20, 8, 4)
    im.rect(148, 58, 160, 74, 'ink'); im.rect(151, 61, 154, 68, 'woodl'); im.rect(157, 67, 142, 56, 'paper')
    for r in range(4):
        y = 74 + r * 14
        im.rect(157, y, 142, 2, 'slate3')
        n = 3 + r if r != 1 else 3 + f
        for k in range(10):
            x = 160 + k * 9 if k < n else 158 + 142 - (10 - k) * 9
            im.ellipse(x + 3, y + 1, 4, 6, 'ink'); im.ellipse(x + 3, y + 1, 3, 5, 'ink' if k in (4, 5) else 'redd'); im.set(x + 2, y - 2, 'redl')
    RS = skin_ramp('npc_rimma')
    sleeve_to(im, (144, 98), (140, 118), RIMMA_SLEEVE)
    limb(im, [(140, 118), (164, 108)], RIMMA_SLEEVE[1], 24); finger(im, (188 + f * 5, 90), (176, 104), RS, 8); blob(im, 172, 106, 13, 11, (RS[4],) * 4); blob(im, 172, 106, 12, 10, RS)
    return im


def week1_5(f):
    """Илюха подмигивает, под его подносом край конверта."""
    im = Img(W, H, 'slate3')
    room(im, 94)
    a, b = bust('ilya', mouth='smirk', talk=f == 1), bust('ilya', mouth='smirk', talk=f == 1, blink=True)
    if f >= 2:  # подмигивает одним глазом
        for y in range(128):
            for x in range(66, 128):
                a.set(x, y, b.get(x, y))
    behind(im, a, 96, -16, 94)
    im.poly([(196, 112), (258, 106), (264, 124), (204, 128)], 'ink'); im.poly([(198, 113), (256, 108), (262, 122), (205, 126)], 'gold'); im.rect(228, 104, 22, 12, 'green')
    im.poly([(86, 100), (230, 100), (242, 122), (74, 122)], 'ink'); im.poly([(88, 101), (228, 101), (239, 120), (77, 120)], 'mist'); im.poly([(94, 104), (222, 104), (230, 117), (86, 117)], 'fog')
    plate(im, 134, 110, 34, 8); cutlet(im, 126, 107, 16, 6, 2); mash(im, 148, 107, 13, 5); glass(im, 194, 82, 20, 30)
    IS, IC = skin_ramp('ilya'), cloth_ramp('green')
    sleeve_to(im, (108, 96), (66, 108), IC); fist(im, 82, 112, IS, IC, (50, 128), cuff=None)
    star(im, 254, 104, 2 + f % 3, 'white')
    return im


# ================= Тихий обед =================
def quiet_canteen(f):
    """Котлета с пюре сверху; на пюре вилкой выведена пальма."""
    im = Img(W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')
    plate(im, 160, 68, 106, 62)
    mash(im, 130, 66, 56, 44); cutlet(im, 216, 76, 34, 22, 6)
    c = 'brass'
    thick(im, [(124, 98), (122, 76), (130, 54)], c, 4)
    for dx, dy in ((-28, 4), (-20, -14), (-2, -18), (20, -12), (28, 6)):
        thick(im, [(130, 53), (130 + dx * .6, 53 + dy * .9 - 5), (130 + dx, 53 + dy + 4)], c, 3)
    im.hline(104, 150, 99, c)
    fork(im, (284, 22), (274, 150))
    steam(im, 108, 40, f, 28); steam(im, 200, 56, (f + 1) % 4, 28); steam(im, 236, 60, (f + 3) % 4, 24)
    glass(im, 14, 18, 32, 46)
    return im


def quiet_smoke(f, skin='1'):
    """Герой один у перил, дождь на минуту стих."""
    im = Img(W, H, 'slate3')
    im.rect(0, 0, W, 60, 'slate4'); im.poly([(150, 0), (270, 0), (320, 60), (320, 110), (120, 110)], 'mist')
    im.dither_rect(120, 0, 200, 100, 'slate4', 3)
    for i, x in enumerate(range(0, W, 38)):
        h = 30 + (i * 23) % 36
        im.rect(x, 104 - h, 36, h + 4, 'slate2')
        for k in range(4):
            if (i + k) % 3 == 0:
                im.rect(x + 6 + k * 7, 110 - h, 4, 5, 'lamp')
    im.ellipse(236, 26, 16, 16, 'lamp'); im.rect(206, 28, 64, 8, 'slate4'); im.rect(216, 36, 44, 4, 'mist')
    back(im, 118, 22, 88, ('2a191c',) * 4, HERO_SLEEVE, bottom=H, neck=SKIN[skin][2])
    im.rect(0, 100, W, 9, 'ink'); im.rect(0, 101, W, 7, 'mist'); im.rect(0, 101, W, 2, 'fog')
    for x in range(10, W, 40):
        im.rect(x, 108, 7, 72, 'ink'); im.rect(x + 1, 108, 5, 72, 'slate4')
    for i, x in enumerate((52, 172, 214, 268, 300)):  # капли с перил
        k = (f + i) % 4
        im.ellipse(x, 110 + k * 7, 2, 3, 'cyan')
    return im


def quiet_wc(f):
    """Закрытая кабинка, под ней ботинки и бутерброд в фольге."""
    im = Img(W, H)
    wall(im, 78, f); floor(im, 78)
    for x in (130, 178):
        im.rect(x - 9, 62, 20, 36, 'ink'); im.rect(x - 7, 62, 16, 36, 'slate3'); shoe(im, x, 108 - (2 if f == 1 and x == 178 else 0), 'wood')
    im.rect(84, 0, 152, 72, 'ink'); im.rect(87, 0, 146, 69, 'fog'); im.rect(96, 6, 128, 54, 'mist'); im.rect(98, 8, 124, 50, 'fog'); im.ellipse(220, 40, 4, 4, 'ink'); im.rect(140, 22, 42, 14, 'ink'); im.rect(142, 24, 38, 10, 'red'); text_mid(im, 'ЗАНЯТО', 162, 27, 'white')
    for x in (0, 244):
        im.rect(x, 0, 76, 72, 'ink'); im.rect(x + 2, 0, 72, 69, 'slate4')
    im.poly([(214, 98), (262, 94), (270, 112), (210, 116)], 'ink'); im.poly([(216, 99), (260, 96), (267, 111), (213, 114)], 'fog'); im.poly([(222, 97), (252, 93), (254, 106), (226, 109)], 'ink'); im.poly([(224, 98), (250, 95), (252, 98), (225, 101)], 'gold'); im.rect(226, 101, 25, 3, 'redl'); im.rect(226, 104, 25, 3, 'gold')
    star(im, 262, 100, 1 + f % 3, 'white')
    return im


# ================= За рабочим столом =================
def desk(f):
    """Вид сверху: бумаги сдвинуты, сбоку выключенный терминал."""
    im = Img(W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')
    for pts in ([(4, 14), (64, 6), (74, 88), (12, 96)], [(18, 40), (78, 44), (72, 122), (10, 116)]):
        im.poly(pts, 'ink'); im.poly([(x + (1 if x < 40 else -1), y + (1 if y < 60 else -1)) for x, y in pts], 'paper')
    for k in range(8):
        im.hline(26, 64, 54 + k * 7, 'slate4')
    im.rect(262, 0, 58, 104, 'ink'); im.rect(265, 0, 55, 101, 'papers'); im.rect(272, 6, 48, 74, 'ink'); im.rect(274, 8, 46, 70, 'night'); im.line(280, 60, 306, 14, 'slate2'); im.line(284, 60, 310, 14, 'slate2')
    im.rect(246, 110, 74, 26, 'ink'); im.rect(248, 112, 72, 22, 'fog')
    for k in range(18):
        im.rect(251 + k % 8 * 9, 115 + k // 8 * 7, 7, 5, 'white')
    return im


def wrap(im, x, y, big=1.0):
    """Шаурма в лаваше и бумаге."""
    a = lambda dx, dy: (x + dx * big, y + dy * big)
    limb(im, [a(-46, 14), a(40, -14)], 'ink', 40 * big + 2); limb(im, [a(-46, 14), a(40, -14)], 'gold', 40 * big); limb(im, [a(-44, 6), a(36, -21)], 'lamp', 10 * big); limb(im, [a(-40, 24), a(40, -2)], 'brass', 8 * big)
    for dx, dy, r, c in ((52, -24, 9, 'wood'), (60, -10, 9, 'green'), (48, -8, 8, 'red'), (62, -20, 7, 'white'), (54, -14, 7, 'woodl')):
        im.ellipse(*a(dx, dy), r * big + 1, r * big + 1, 'ink'); im.ellipse(*a(dx, dy), r * big, r * big, c)
    im.poly([a(-70, 4), a(-4, -20), a(8, 22), a(-60, 44)], 'ink'); im.poly([a(-68, 6), a(-6, -17), a(5, 20), a(-59, 41)], 'white')
    for k in range(3):
        im.line(*[int(v) for v in a(-54 + k * 16, 2 - k * 6)], *[int(v) for v in a(-46 + k * 16, 34 - k * 6)], 'fog')


def desk_sandwich(f):
    im = desk(f)
    im.poly([(104, 28), (226, 22), (234, 110), (98, 116)], 'ink'); im.poly([(106, 30), (224, 24), (231, 108), (101, 113)], 'fog')
    im.rect(118, 40, 92, 62, 'ink'); im.rect(120, 42, 88, 58, 'brass'); im.rect(124, 46, 80, 50, 'gold'); im.ellipse(140, 44, 14, 8, 'gold'); im.ellipse(188, 44, 14, 8, 'gold')
    im.rect(120, 94, 88, 6, 'wood')
    for i, (x, y) in enumerate(((206, 52), (198, 62), (206, 74), (196, 48))):  # откушено
        im.ellipse(x, y, 11, 9, 'fog')
    for x, y in ((186, 56), (188, 68), (194, 82)):
        im.ellipse(x, y, 5, 4, 'woodl')
    im.ellipse(150, 108 + f, 5, 3 + f, 'woodl')
    return im


def desk_borsch(f):
    im = desk(f)
    im.ellipse(146, 70, 47, 45, 'ink'); im.ellipse(146, 70, 45, 43, 'fog'); im.ellipse(146, 70, 40, 38, 'white'); im.ellipse(146, 70, 37, 35, 'red'); im.ellipse(142, 66, 30, 27, 'redl')
    blob(im, 150, 64, 14, 11, CHINA)
    for i, (x, y, c) in enumerate(((124, 60, 'green'), (134, 86, 'green'), (166, 82, 'green'), (128, 74, 'gold'), (168, 56, 'gold'), (146, 88, 'redd'))):
        im.ellipse(x, y, 4, 2, c)
    im.ellipse(222, 86, 29, 28, 'ink'); im.ellipse(222, 86, 27, 26, 'gold')
    for i in range(4):
        a = i * math.pi / 2 + .5; x, y = 222 + 13 * math.cos(a), 86 + 13 * math.sin(a)
        for k in range(5):
            b = k * 2 * math.pi / 5; im.ellipse(x + 4 * math.cos(b), y + 4 * math.sin(b), 3, 3, ('redl', 'cyan')[i % 2])
        im.ellipse(x, y, 2, 2, 'yellow')
    steam(im, 124, 40, f, 30); steam(im, 160, 38, (f + 2) % 4, 30)
    return im


def desk_shawarma(f):
    im = desk(f)
    im.poly([(100, 16), (232, 12), (238, 124), (96, 128)], 'ink'); im.poly([(102, 18), (230, 14), (235, 122), (99, 126)], 'paper'); text(im, 'ЗАЯВЛЕНИЕ', 114, 24, 'ink', 2)
    for k in range(9):
        im.hline(112, 222, 42 + k * 9, 'slate4')
    im.ellipse(176, 96, 38, 20, 'gold'); im.ellipse(176, 96, 30, 14, 'lamp')
    wrap(im, 162, 74, .95)
    im.ellipse(212, 72 + f * 6, 3, 4, 'white')
    return im


def desk_sushi(f):
    im = desk(f)
    im.rect(98, 24, 138, 88, 'ink'); im.rect(100, 26, 134, 84, 'night'); im.rect(100, 26, 134, 3, 'slate3'); im.rect(104, 30, 126, 76, 'slate1')
    for i in range(6):
        x, y = 124 + i % 3 * 32, 50 + i // 3 * 34
        im.ellipse(x, y, 14, 13, 'ink'); im.ellipse(x, y, 13, 12, 'greend'); im.ellipse(x, y, 11, 10, 'white'); im.ellipse(x, y, 5, 5, 'redl' if i == 1 else 'green'); im.set(x - 6, y - 5, 'fog')
    star(im, 164, 42, 2 + f % 3, 'white')
    im.ellipse(220, 92, 9, 7, 'phos'); im.poly([(208, 60), (226, 56), (228, 72), (210, 76)], 'redl')
    for k in (0, 8):
        thick(im, [(92 + k, 132), (232 + k, 118)], 'ink', 5); thick(im, [(92 + k, 132), (232 + k, 118)], 'brass', 3)
    return im


def desk_noodles(f):
    im = desk(f)
    im.ellipse(152, 72, 57, 50, 'ink'); im.ellipse(152, 72, 55, 48, 'redd'); im.ellipse(152, 72, 49, 42, 'white'); im.ellipse(152, 72, 46, 39, 'red')
    for i in range(9):
        a = i * .7
        pts = [(152 + (16 + i * 2) * math.cos(a + k * .5), 72 + (12 + i * 2) * math.sin(a + k * .5)) for k in range(5)]
        thick(im, pts, 'gold' if i % 2 else 'yellow', 3)
    for x, y in ((134, 60), (168, 84), (150, 74), (172, 58)):
        thick(im, [(x, y), (x + 9, y + 4)], 'ink', 5); thick(im, [(x, y), (x + 9, y + 4)], 'redl', 3); im.set(x - 1, y - 1, 'green')
    im.ellipse(228, 52, 19, 19, 'ink'); im.ellipse(228, 52, 17, 17, 'fog'); im.ellipse(228, 52, 14, 14, 'cyan'); im.ellipse(224, 48, 5, 3, 'white')
    y = 6 + f * 7  # слеза
    im.poly([(210, y), (205, y + 9), (215, y + 9)], 'cyan'); im.ellipse(210, y + 11, 6, 6, 'cyan'); im.ellipse(208, y + 11, 2, 2, 'white')
    steam(im, 126, 40, f, 32); steam(im, 176, 38, (f + 2) % 4, 32)
    return im


def desk_zaven(f):
    im = desk(f)
    wrap(im, 160, 66, 1.35)
    d = f % 2
    im.poly([(170, 94 - d), (252, 88 - d), (256, 118 - d), (174, 124 - d)], 'ink'); im.poly([(172, 96 - d), (250, 90 - d), (254, 116 - d), (176, 121 - d)], 'lamp'); text(im, 'ЗА СЧЕТ', 184, 98 - d, 'redd', 2); text(im, 'ЗАВЕДЕНИЯ', 194, 112 - d, 'ink', 1)
    steam(im, 226, 26, f, 24)
    return im


def lunchbox(im, c):
    im.rect(96, 20, 142, 98, 'ink'); im.rect(98, 22, 138, 94, c[0]); im.rect(98, 110, 138, 6, c[1]); im.rect(106, 30, 122, 76, 'ink'); im.rect(107, 31, 120, 74, 'white')


def desk_tiramisu(f):
    im = desk(f)
    lunchbox(im, ('cyan', 'blue'))
    im.rect(120, 40, 94, 56, 'ink'); im.rect(122, 42, 90, 38, 'woodd'); im.dither_rect(122, 42, 90, 38, 'wood', 2)
    for k, c in enumerate(('lamp', 'brass', 'lamp')):
        im.rect(122, 80 + k * 5, 90, 5, c)
    star(im, 140, 52, 2 + f % 3, 'lamp'); im.ellipse(166, 60, 9, 7, 'ink'); im.ellipse(166, 60, 8, 6, 'woodl'); im.vline(166, 55, 65, 'ink')
    thick(im, [(222, 104), (250, 130)], 'ink', 6); thick(im, [(222, 104), (250, 130)], 'fog', 4)
    return im


def desk_turkey(f):
    im = desk(f)
    lunchbox(im, ('green', 'greend'))
    blob(im, 158, 68, 40, 28, ('2a191c',) * 4); blob(im, 158, 68, 39, 27, ('debd52', 'cd8d59', '99543a', '80432e'))
    limb(im, [(186, 76), (210, 88)], 'ink', 15); limb(im, [(186, 76), (210, 88)], 'brass', 13); im.ellipse(214, 88, 6, 5, 'white'); im.ellipse(212, 94, 5, 5, 'white')
    thick(im, [(134, 56), (154, 48)], 'lamp', 3)
    thick(im, [(118, 94), (150, 88)], 'greend', 2)
    for k in range(7):
        im.ellipse(120 + k * 5, 90 - k + (k % 2) * 7, 4, 2, 'green')
    steam(im, 146, 42, f, 26); steam(im, 172, 42, (f + 2) % 4, 26)
    return im


def desk_burger(f):
    im = desk(f)
    im.poly([(94, 58), (238, 52), (244, 126), (90, 130)], 'ink'); im.poly([(96, 60), (236, 54), (241, 124), (93, 128)], 'paper'); text(im, 'БЛАНК', 106, 66, 'slate4', 2)
    for k in range(4):
        im.hline(104, 230, 84 + k * 11, 'slate4')
    im.rect(120, 82, 88, 17, 'ink'); im.ellipse(164, 94, 45, 13, 'ink'); im.ellipse(164, 93, 43, 12, 'brass'); im.rect(121, 82, 86, 10, 'brass')
    im.rect(116, 72, 96, 13, 'ink'); im.rect(118, 74, 92, 10, 'woodd'); im.rect(118, 74, 92, 3, 'wood')
    im.rect(116, 66, 96, 7, 'yellow')
    for x, l in ((124, 14), (142, 22 + f * 4), (166, 10), (188, 28 + f * 3), (202, 12)):
        im.rect(x, 70, 8, l, 'yellow'); im.ellipse(x + 4, 70 + l, 4, 4, 'yellow')
    for x in range(114, 212, 9):
        im.ellipse(x + 5, 64, 6, 4, 'green')
    im.ellipse(164, 46, 49, 27, 'ink'); im.rect(114, 46, 100, 16, 'ink'); blob(im, 164, 46, 47, 25, HAIR['blond']); im.rect(117, 46, 94, 14, 'brass'); im.rect(117, 46, 94, 5, 'gold')
    for i, (x, y) in enumerate(((140, 34), (156, 28), (172, 33), (188, 38), (150, 40), (178, 26), (166, 42))):
        im.rect(x, y, 4, 2, 'lamp')
    return im


def hint_tour(f):
    """Тётя Валя протирает раздачу; под стеклом среди ценников открытка с пальмой."""
    im = Img(W, H, 'slate3')
    tiles(im, 88)
    im.blit(bust('valya', talk=f in (0, 2), eyeshape='narrow'), 40, -24)
    im.rect(0, 84, W, 96, 'ink'); im.rect(0, 85, W, 95, 'mist'); im.rect(0, 85, W, 3, 'white'); im.rect(0, 90, W, 48, 'cyan'); im.dither_rect(0, 90, W, 48, 'fog', 2)
    for x, t in ((6, '80'), (50, '120'), (262, '200')):
        im.rect(x, 100, 38, 24, 'ink'); im.rect(x + 1, 101, 36, 22, 'white'); text_mid(im, t, x + 19, 107, 'ink', 2)
    im.poly([(98, 92), (184, 88), (188, 132), (102, 136)], 'ink'); im.poly([(100, 94), (182, 90), (185, 130), (104, 134)], 'white'); im.poly([(104, 98), (178, 94), (181, 126), (107, 130)], 'gold')
    im.poly([(105, 112), (180, 108), (181, 126), (107, 130)], 'cyan'); im.poly([(106, 122), (181, 118), (181, 126), (107, 130)], 'lamp'); im.ellipse(164, 103, 5, 5, 'white')
    thick(im, [(136, 124), (132, 108)], 'woodd', 3)
    for dx, dy in ((-13, 3), (-8, -7), (4, -8), (12, 2)):
        thick(im, [(132, 107), (132 + dx, 107 + dy)], 'green', 3)
    for k in range(3):
        im.line(220 + k * 12, 92, 210 + k * 12, 136, 'white')
    d = (0, 10, 18, 8)[f]
    im.poly([(238 + d, 78), (278 + d, 76), (284 + d, 90), (240 + d, 92)], 'ink'); im.poly([(240 + d, 80), (277 + d, 78), (281 + d, 88), (242 + d, 90)], 'redl')
    sleeve_to(im, (154, 80), (204, 84), VC); fist(im, 254 + d, 74, VS, VC, (202, 86), cuff=None)
    return im


SHOTS = [('lunch-week1-%d' % (i + 1), fn, False) for i, fn in enumerate((week1_1, week1_2, week1_3, week1_4, week1_5))]
SHOTS += [('lunch-quiet-canteen', quiet_canteen, False), ('lunch-quiet-smoke', quiet_smoke, True), ('lunch-quiet-wc', quiet_wc, False), ('lunch-hint_tour', hint_tour, False)]
SHOTS += [('lunch-desk-' + k, fn, False) for k, fn in (('sandwich', desk_sandwich), ('borsch', desk_borsch), ('shawarma', desk_shawarma), ('sushi', desk_sushi), ('noodles', desk_noodles),
                                                       ('zaven', desk_zaven), ('tiramisu', desk_tiramisu), ('turkey', desk_turkey), ('burger', desk_burger))]
