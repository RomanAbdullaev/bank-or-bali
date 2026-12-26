"""Обеденные кат-сцены: курилка (docs/lunch-scenes.md, сцены 8–14)."""
import math

from lunch_kit import *  # noqa: F401,F403

TS, TC = skin_ramp('npc_tolik'), CLOTH['night']


# ================= Сотка до зарплаты =================
def borrow_1(f):
    """Толик выворачивает карманы: ключи, семечки, фантик."""
    im = Img(W, H)
    yard(im)
    behind(im, bust('npc_tolik', mouth='grin', blink=f == 3), 96, -18, 96)
    urn(im, 288, 70); parapet(im)
    for s, x in ((1, 78), (-1, 242)):
        sleeve_to(im, (160 - s * 54, 98), (x, 112), TC)
        im.poly([(x + s * 4, 92), (x + s * 26, 92), (x + s * 30, 120), (x + s * 8, 124)], 'ink'); im.poly([(x + s * 6, 93), (x + s * 24, 93), (x + s * 28, 118), (x + s * 9, 122)], 'white'); im.line(x + s * 15, 95, x + s * 18, 119, 'fog')
        fist(im, x + s * 14, 88, TS, TC, (x - s * 6, 118), flip=s < 0, cuff=None, wide=True)
    im.ellipse(142, 112, 7, 7, 'ink'); im.ellipse(142, 112, 6, 6, 'gold'); im.ellipse(142, 112, 3, 3, 'slate3'); thick(im, [(148, 114), (160, 120)], 'ink', 5); thick(im, [(148, 114), (160, 120)], 'gold', 3)
    im.poly([(174, 108), (190, 106), (194, 116), (178, 119)], 'ink'); im.poly([(176, 110), (189, 108), (192, 115), (179, 117)], 'redl'); im.line(180, 111, 188, 115, 'white')
    for i, (x, y) in enumerate(((124, 116), (130, 121), (118, 122), (168, 122), (200, 120))):
        im.ellipse(x, y, 3, 2, 'ink'); im.hline(x - 1, x + 1, y, 'white')
    im.ellipse(214, 60 + f * 14, 2, 3, 'ink'); im.vline(214, 59 + f * 14, 61 + f * 14, 'white')
    return im


def borrow_2(f):
    """Ладонь с единственной монетой, вторая рука на сердце."""
    im = Img(W, H)
    yard(im)
    im.blit(bust('npc_tolik', eyeshape='big', talk=f in (0, 2)), 26, -16)
    parapet(im, 104)
    sleeve_to(im, (36, 100), (34, 116), TC); fist(im, 78, 98, TS, TC, (36, 120), cuff=None)
    d = (0, -1, 0, 1)[f]
    palm(im, 226, 84 + d, TS, TC, (330, 130))
    blob(im, 226, 78 + d, 13, 9, ('2a191c',) * 4); blob(im, 226, 77 + d, 12, 8, HAIR['blond']); im.ellipse(226, 77 + d, 8, 5, 'gold'); text_mid(im, '1', 227, 75 + d, 'woodd')
    star(im, 238, 68 + d, 2 + f % 3, 'white')
    return im


def borrow_3a(f):
    """Внутренний карман Толика: купюра уезжает к чужим распискам."""
    im = Img(W, H, 'night')
    for x in range(-180, 320, 10):
        im.line(x, 0, x + 180, 180, 'slate1')
    im.poly([(0, 0), (54, 0), (20, 180), (0, 180)], 'slate2'); im.line(54, 0, 20, 180, 'ink')
    for i, (x, y, t) in enumerate(((104, 40, 'ДОЛГ'), (146, 30, '200'), (196, 38, 'ВЕРНУ'))):
        im.poly([(x - 2, y - 2), (x + 48, y - 8 + i * 5), (x + 52, 110), (x + 2, 110)], 'ink'); im.poly([(x, y), (x + 46, y - 6 + i * 5), (x + 50, 110), (x + 4, 110)], ('paper', 'papers', 'white')[i])
        text(im, t, x + 6, y + 8, 'red' if i == 1 else 'ink', 2 if i < 2 else 1)
        for k in range(4):
            im.hline(x + 8, x + 40, y + 24 + k * 6, 'slate4')
    d = (0, 8, 16, 22)[f]
    im.rect(158, 6 + d, 28, 90, 'ink'); im.rect(160, 8 + d, 24, 88, 'green'); im.rect(163, 11 + d, 18, 82, 'phos'); im.ellipse(172, 48 + d, 8, 10, 'greend'); text_mid(im, '100', 173, 18 + d, 'greend')
    im.rect(80, 84, 180, 96, 'ink'); im.rect(82, 86, 176, 94, 'slate2'); im.rect(82, 86, 176, 3, 'slate4')
    for x in range(86, 256, 8):
        im.hline(x, x + 4, 94, 'fog')
    text_mid(im, 'ОХРАНА', 170, 102, 'gold', 2)
    return im


def borrow_3b(f):
    """Двое с вывернутыми карманами, как в зеркале."""
    im = Img(W, H)
    yard(im, 140)
    drops(im, f, 'slate4', 90, 140)
    d = (0, 1, 0, 0)[f]
    stander(im, 92, 56 + d, 72, TC, 'slate1', pockets=True)
    im.blit(shrink(bust('npc_tolik', mouth='frown'), (20, 0, 88, 92), 58, 61), 63, 2 + d)
    shade(im, 228, 6, 74, 'ink', 60); stander(im, 228, 56, 72, HERO_SLEEVE, 'slate2', pockets=True)
    im.ellipse(228, 24, 16, 19, 'ink'); im.rect(221, 40, 14, 18, 'ink')
    for k in range(0, 126, 8):
        im.vline(160, k, k + 4, 'fog')
    return im


def borrow_3c(f):
    """Спина с надписью «ОХРАНА» и дым."""
    im = Img(W, H)
    yard(im, 100)
    drops(im, f, 'slate4', 90, 100)
    back(im, 160, 2, 132, HAIR['black'], ('415069', '222838', '181b26', '181b26'), bottom=H)
    im.rect(108, 86, 104, 24, 'ink'); im.rect(110, 88, 100, 20, 'gold'); text_mid(im, 'ОХРАНА', 161, 91, 'ink', 3)
    for i, (x, y, r) in enumerate(((232, 48, 18), (262, 26, 24), (296, 8, 26))):
        puff(im, x + (0, 2, 3, 1)[f], y - (0, 1, 3, 2)[(f + i) % 4], r)
    return im


# ================= Кошка с крыльца =================
def cat_1(f):
    """Коробка из-под бумаги; в темноте два глаза."""
    im = Img(W, H, 'slate2')
    for y in range(0, 60, 9):
        im.hline(0, W - 1, y, 'slate1')
        for x in range((y // 9 % 2) * 11, W, 22):
            im.vline(x, y, y + 8, 'slate1')
    im.rect(0, 60, W, 120, 'slate3'); im.rect(0, 60, W, 2, 'ink')
    im.rect(0, 14, W, 8, 'ink'); im.rect(0, 15, W, 6, 'mist')
    for x in range(8, W, 44):
        im.rect(x, 20, 7, 44, 'ink'); im.rect(x + 1, 20, 5, 43, 'slate4')
    thick(im, [(268, 0), (250, 96)], 'ink', 7); thick(im, [(268, 0), (250, 96)], 'woodl', 5)
    for k in range(9):
        thick(im, [(246 + k, 92), (228 + k * 6, 118)], 'fog' if k % 2 else 'mist', 4)
    im.rect(84, 44, 124, 74, 'ink'); im.rect(86, 46, 120, 70, 'brass'); im.rect(86, 46, 120, 4, 'gold'); im.rect(198, 50, 8, 66, 'woodl')
    im.poly([(86, 46), (64, 30), (120, 34), (132, 46)], 'ink'); im.poly([(89, 45), (70, 32), (118, 36), (128, 45)], 'gold')
    im.rect(104, 58, 84, 40, 'ink'); im.rect(106, 60, 80, 38, 'night')
    if f != 2:
        for x in (132, 160):
            im.ellipse(x, 78, 8, 8, 'yellow'); im.rect(x - 1, 72, 3, 13, 'ink'); im.set(x + 2, 74, 'white')
    else:
        for x in (132, 160):
            im.hline(x - 6, x + 6, 78, 'gold')
    text(im, 'БУМАГА', 112, 104, 'woodd', 2)
    drops(im, f, 'mist', 80, 130)
    return im


ZS, ZC = skin_ramp('npc_zina'), cloth_ramp('blue')


def cat_2(f):
    """Зинаида Петровна держит кошку в фартуке."""
    im = Img(W, H)
    yard(im)
    behind(im, bust('npc_zina', talk=f in (0, 2)), 40, -20, 180)
    im.rect(40, 106, 128, 74, 'ink'); im.rect(42, 104, 124, 76, ZC[1])
    im.poly([(70, 96), (226, 92), (236, 180), (60, 180)], 'ink'); im.poly([(72, 98), (224, 94), (234, 180), (62, 180)], 'white')
    cat(im, 196, 74, blink=f == 3)
    blob(im, 196, 108, 33, 20, ('2a191c',) * 4); blob(im, 196, 108, 32, 19, HAIR['blond'])
    limb(im, [(180, 104), (164, 112)], 'ink', 14); limb(im, [(180, 104), (164, 112)], 'brass', 12); limb(im, [(171, 108), (163, 113)], 'white', 14); im.line(166, 104, 172, 116, 'redl'); im.line(160, 108, 167, 119, 'redl')
    sleeve_to(im, (60, 100), (92, 122), ZC); fist(im, 146, 116, ZS, ZC, (84, 122), cuff=None)
    fist(im, 238, 112, ZS, ZC, (290, 150), flip=True, cuff=None, wide=True)
    return im


def desk_window(im, line=92):
    """Стойка изнутри: стекло, стол, лампа-полоска."""
    im.rect(0, 0, W, line, 'slate2'); im.rect(22, 0, 276, line, 'ink'); im.rect(26, 0, 268, line - 4, 'slate3')
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 2, W, H - line - 2, 'woodl'); im.rect(0, line + 2, W, 2, 'brass')
    for y in range(line + 14, H, 13):
        im.hline(0, W - 1, y, 'wood')
    for k in range(3):
        for y in range(0, line - 4):
            im.set(270 - k * 9 - y // 2, y, 'slate4')


def cat_3a(f):
    """Кошка спит на заявлениях; за стеклом пустое место клиента."""
    im = Img(W, H)
    desk_window(im)
    im.rect(128, 40, 64, 48, 'ink'); im.rect(130, 42, 60, 44, 'slate4'); im.rect(136, 66, 48, 22, 'slate2')  # пустой стул
    text_mid(im, 'ОКНО 1', 160, 10, 'phos', 2)
    im.poly([(70, 104), (236, 98), (252, 134), (60, 138)], 'ink'); im.poly([(72, 105), (234, 100), (249, 132), (63, 136)], 'paper')
    for k in range(5):
        im.hline(80, 100, 110 + k * 5, 'slate4'); im.hline(214, 238, 108 + k * 5, 'slate4')
    b = (0, 1, 1, 0)[f]
    blob(im, 176, 102 - b, 47, 23 + b, ('2a191c',) * 4); blob(im, 176, 102 - b, 46, 22 + b, HAIR['blond'])
    for k in (160, 172, 184, 196):
        im.line(k, 82 - b, k + 4, 92 - b, 'woodl')
    cat(im, 128, 100, asleep=True)
    limb(im, [(140, 119), (156, 121)], 'ink', 13); limb(im, [(140, 119), (156, 121)], 'white', 11); im.line(146, 114, 150, 126, 'redl')
    limb(im, [(222, 108), (214, 122), (180, 124)], 'ink', 11); limb(im, [(222, 108), (214, 122), (180, 124)], 'brass', 9)
    text(im, 'З', 152, 66 - f * 5, 'lamp', 2); text(im, 'З', 162, 56 - f * 5, 'lamp', 1)
    return im


def cat_3b(f):
    """Вид из коробки: ботинки уходят под дождём."""
    im = Img(W, H, 'slate3')
    im.rect(0, 0, W, 52, 'slate4'); im.rect(0, 52, W, 128, 'slate3')
    for y in range(60, 130, 12):
        im.hline(0, W - 1, y, 'slate2')
    im.ellipse(96, 104, 40, 7, 'slate4'); im.ellipse(96, 104, 30, 4, 'mist')
    step = (0, 5, 0, -5)[f]
    for x, d in ((146, step), (184, -step)):
        im.rect(x - 11, 0, 24, 76 + d, 'ink'); im.rect(x - 9, 0, 20, 74 + d, 'slate2'); im.rect(x + 5, 0, 6, 74 + d, 'slate1')
        im.rect(x - 14, 72 + d, 30, 20, 'ink'); im.rect(x - 12, 73 + d, 26, 14, 'wood'); im.rect(x - 12, 73 + d, 26, 3, 'woodl'); im.rect(x - 13, 87 + d, 28, 4, 'woodd')
    drops(im, f, 'fog', 150, 130)
    for pts in ([(0, 0), (44, 0), (58, 180), (0, 180)], [(320, 0), (276, 0), (262, 180), (320, 180)], [(0, 0), (320, 0), (320, 10), (0, 14)]):
        im.poly(pts, 'woodd')
    im.poly([(50, 114), (270, 112), (290, 180), (30, 180)], 'woodd'); im.poly([(46, 0), (50, 0), (62, 116), (56, 116)], 'brass'); im.poly([(274, 0), (270, 0), (258, 116), (264, 116)], 'brass'); im.rect(56, 113, 208, 4, 'brass')
    for x in (138, 182):  # уши
        im.poly([(x - 14, 128), (x, 102), (x + 14, 128)], 'ink')
    im.ellipse(160, 144, 42, 24, 'ink')
    return im


# ================= Огонёк для бухгалтерии =================
RS = skin_ramp('npc_rimma')


def pigeon(im, x, y, f=0, flip=False, k=1):
    s = -1 if flip else 1
    b = (0, 1, 0, 0)[f % 4] * k
    im.ellipse(x, y, 13 * k, 9 * k, 'ink'); im.ellipse(x + s * 10 * k, y - 10 * k + b, 7 * k, 7 * k, 'ink'); im.poly([(x - s * 8 * k, y - 4 * k), (x - s * 22 * k, y + 3 * k), (x - s * 9 * k, y + 6 * k)], 'ink')
    im.ellipse(x, y, 12 * k, 8 * k, 'mist'); im.ellipse(x + s * 10 * k, y - 10 * k + b, 6 * k, 6 * k, 'slate4'); im.ellipse(x + s * 8 * k, y - 4 * k, 5 * k, 4 * k, 'uv')
    im.ellipse(x - s * 3 * k, y - k, 8 * k, 5 * k, 'slate4'); im.rect(x + s * 11 * k - 1, y - 12 * k + b, 2 * k, 2 * k, 'yellow')
    im.poly([(x + s * 15 * k, y - 11 * k + b), (x + s * 21 * k, y - 8 * k + b), (x + s * 15 * k, y - 7 * k + b)], 'gold')
    for q in (-3, 3):
        im.vline(x + q * k, y + 8 * k, y + 12 * k, 'redl')


def lighter_1(f):
    """Римма и голуби на перилах; над каждым — номер, как в ведомости."""
    im = Img(W, H)
    yard(im)
    drops(im, f, 'slate4', 80, 96)
    im.blit(bust('npc_rimma', blink=f == 2), 16, -18)
    holder(im, 88, 66, f)
    parapet(im)
    for i, x in enumerate((176, 228, 282)):
        pigeon(im, x, 82, f + i, i == 1)
        text_mid(im, '1' + '128'[i], x, 44 + (0, -1, 0, 1)[(f + i) % 4], 'lamp', 2)
    im.rect(20, 104, 84, 20, 'ink'); im.rect(22, 106, 80, 16, 'woodl')  # счёты
    for k in range(3):
        im.hline(24, 100, 109 + k * 5, 'slate1')
        for q in range(7):
            im.rect(28 + q * 7 + (k * 13 + q // (3 + k) * 14) % 22, 107 + k * 5, 5, 4, 'redd' if q % 3 else 'ink')
    return im


def lighter_2(f):
    """Незажжённая сигарета в мундштуке смотрит прямо в камеру."""
    im = Img(W, H)
    yard(im)
    behind(im, bust('npc_rimma', eyeshape='narrow', talk=False), 96, -14, 114)
    parapet(im, 112)
    d = (0, 1, 2, 1)[f]
    im.poly([(158, 72), (163, 72), (190 + d, 104), (170 + d, 112)], 'ink'); im.poly([(159, 73), (162, 73), (187 + d, 103), (172 + d, 109)], 'night')
    im.poly([(172 + d, 92), (182 + d, 89), (188 + d, 97), (174 + d, 101)], 'gold')
    blob(im, 184 + d, 106 + d, 19, 18, ('2a191c',) * 4); im.ellipse(184 + d, 106 + d, 18, 17, 'white'); im.ellipse(186 + d, 107 + d, 14, 13, 'fog'); im.ellipse(186 + d, 107 + d, 12, 11, 'woodl')
    for k in range(18):
        im.rect(177 + d + (k * 7) % 18, 99 + d + (k * 11) % 16, 2, 1, ('brass', 'woodd')[k % 2])
    return im


def lighter_3a(f, skin='1'):
    """Огонёк освещает лицо снизу — единственный тёплый свет."""
    im = Img(W, H, 'night')
    fl = (0, 2, 1, 3)[f]
    for r, c in ((92 + fl, 'slate1'), (66 + fl, 'woodd'), (44 + fl, 'wood')):
        im.ellipse(166, 88, r, r * .8, c)
    b = bust('npc_rimma', mouth='smirk')
    for y in range(128):  # верх лица уходит в темноту
        for x in range(128):
            if b.get(x, y) is not None:
                d = max(abs(x - 66) / 60, (74 - y) / 62, 0)
                if (x + y) % 2 == 0 and d > .55 or (x + 2 * y) % 4 == 1 and d > .35 or d > .95 or y > 100:
                    b.set(x, y, 'night')
    im.blit(b, 92, -10)
    holder(im, 160, 74, 0)
    im.ellipse(196, 80 - fl / 2, 6, 10 + fl, 'brass'); im.ellipse(196, 82 - fl / 2, 4, 7 + fl / 2, 'yellow'); im.ellipse(196, 85, 2, 4, 'white')
    im.rect(188, 92, 17, 20, 'ink'); im.rect(190, 94, 13, 16, 'redl'); im.rect(190, 92, 13, 4, 'fog')
    fist(im, 200, 114, SKIN[skin], HERO_SLEEVE, (268, 176), flip=True)
    return im


def fraction(im, x, y, a, b, c='ink', k=2):
    text_mid(im, a, x, y, c, k); im.rect(x - 9, y + 12, 18, 1, c); text_mid(im, b, x, y + 15, c, k)


def lighter_3b(f):
    """Блокнот Риммы: дроби, дроби, дроби."""
    im = Img(W, H, 'redd')
    for x in range(0, W, 9):
        im.vline(x, 0, H, 'ink' if x % 18 else 'red')
    im.rect(50, 7, 204, 173, 'ink'); im.rect(52, 9, 200, 171, 'paper')
    for x in range(62, 250, 14):
        im.ellipse(x, 10, 4, 4, 'ink'); im.vline(x, 2, 12, 'fog')
    for y in range(24, 130, 8):
        im.hline(54, 250, y, 'papers')
    for i in range(12):
        x, y = 74 + i % 6 * 31, 24 + i // 6 * 40
        if i < 9 + min(f, 2):
            fraction(im, x, y, '12821821'[i % 8], '8128'[i % 4] if i % 3 else '18', 'ink' if i % 4 else 'red')
        if i % 6 < 5:
            im.hline(x + 12, x + 18, y + 13, 'slate4'); im.vline(x + 15, y + 10, y + 16, 'slate4')
    px, py = 176 + min(f, 2) * 16, 92
    thick(im, [(px, py), (px + 34, py - 24 + 14)], 'ink', 6); thick(im, [(px + 3, py), (px + 34, py - 10)], 'gold', 4)
    fist(im, px + 32, 98, RS, RIMMA_SLEEVE, (330, 160), ring=True, flip=True)
    return im


# ================= Курилка знает всё =================
def tolik_mock_1(f):
    """Пантомима: Толик в узком окне, охранники давятся смехом."""
    im = Img(W, H)
    yard(im)
    for i, (k, x) in enumerate((('courier', -6), ('npc_kirill', 246))):
        im.blit(mini(bust(k, hat='cap', hatc='night', mouth='grin', blink=(f + i) % 2 == 0, cloth='night', glasses=None, collar='shirt'), 80), x, 24 + (f + i) % 2)
    d = (-3, 0, 3, 0)[f]
    im.blit(bust('npc_tolik', eyes='wide', mouth='o', talk=f % 2 == 0), 96 + d, -14)
    parapet(im, 104)
    for a in range(0, 90, 10):  # воображаемое окно пунктиром
        im.rect(102 + a * 116 // 90, 4, 6, 3, 'lamp'); im.rect(102 + a * 116 // 90, 100, 6, 3, 'lamp')
        im.rect(100, 6 + a, 3, 6, 'lamp'); im.rect(218, 6 + a, 3, 6, 'lamp')
    sleeve_to(im, (112, 104), (72, 116), TC); fist(im, 101, 70, TS, TC, (76, 116), cuff=None, wide=True)
    sleeve_to(im, (210, 104), (248, 116), TC); fist(im, 219, 70, TS, TC, (244, 116), flip=True, cuff=None, wide=True)
    for s, x in ((-1, 92), (1, 228)):
        for k in range(2):
            im.line(x + s * (4 + k * 5), 34 + k * 4, x + s * (9 + k * 5), 26 + k * 4 - f % 2 * 2, 'white')
    return im


def tolik_mock_2(f):
    """Толик хохочет и хлопает героя по плечу."""
    im = Img(W, H)
    yard(im)
    d = (0, -2, 0, -2)[f]
    im.blit(bust('npc_tolik', mouth='grin', talk=f % 2 == 0, blink=True), 46, -16 + d)
    parapet(im, 108)
    torso(im, 262, 66, 132, H, 'ink'); torso(im, 262, 68, 128, H, HERO_SLEEVE[1]); im.ellipse(262, 36, 26, 32, 'ink'); im.rect(250, 58, 24, 14, 'ink')
    sleeve_to(im, (150, 98), (158, 112), TC)
    fist(im, 214, 82 + (0, -8, 0, 0)[f], TS, TC, (160, 116), cuff=None, wide=True)
    if f != 1:
        for k in range(3):
            im.line(206 + k * 9, 62 - k % 2 * 3, 204 + k * 10, 54 - k % 2 * 3, 'lamp')
    im.ellipse(64, 60 + f * 3, 2, 3, 'cyan'); im.ellipse(140, 58 + f * 3, 2, 3, 'cyan')
    return im


def tolik_mock_3(f):
    """Дым на весь двор: трясущиеся плечи и силуэт героя."""
    im = Img(W, H, 'slate3')
    for i, (x, w) in enumerate(((52, 84), (268, 88), (118, 66))):
        shade(im, x + ((f + i) % 2) * 2 - 1, 34 + i * 6 + (f + i) % 2 * 2, w, 'slate1')
    shade(im, 190, 40, 80, 'ink')
    for i in range(9):
        x, y = (i * 41 + f * 3) % 340 - 10, (12, 70, 100, 26, 92, 6, 78, 104, 20)[i] - (f if i % 2 else 0)
        puff(im, x, y, 26 + i % 3 * 6, 'mist' if i % 2 else 'fog', 'slate4')
    im.ellipse(190, 58, 16, 19, 'ink')
    for i in range(5):
        text(im, 'ХА', 18 + i * 62, 10 + (i * 37) % 50 - f % 2 * 2, 'slate2', 1 + i % 2)
    return im


# ================= Новая прошивка =================
KS, KC = skin_ramp('npc_kirill'), CLOTH['night']


def dino(im, x, y, c='phos'):
    """Наклейка-динозавр 30×24."""
    im.ellipse(x + 13, y + 14, 9, 6, c); im.rect(x + 17, y + 1, 12, 7, c); im.rect(x + 17, y + 6, 5, 7, c); im.poly([(x + 6, y + 12), (x - 4, y + 18), (x + 8, y + 18)], c)
    im.rect(x + 9, y + 18, 3, 6, c); im.rect(x + 16, y + 18, 3, 6, c); im.rect(x + 21, y + 11, 4, 2, c); im.rect(x + 24, y + 3, 2, 2, 'ink')


def glow(img, c='phos', y0=40):
    """Подсветка экраном снизу: редкие точки цвета."""
    for y in range(y0, img.h):
        for x in range(img.w):
            if img.get(x, y) is not None and (x + y * 2) % (5 if y > y0 + 25 else 7) == 0:
                img.set(x, y, c)
    return img


def kirill_1(f):
    """Кирилл с ноутбуком, провод уходит в форточку банка."""
    im = Img(W, H)
    yard(im)
    im.rect(18, 8, 66, 62, 'ink'); im.rect(21, 11, 60, 56, 'lamp'); im.rect(49, 11, 4, 56, 'ink'); im.rect(21, 28, 60, 3, 'ink'); im.poly([(53, 11), (81, 11), (90, 16), (62, 16)], 'fog')
    behind(im, glow(bust('npc_kirill', blink=f == 3)), 118, -16, 112)
    im.rect(0, 104, W, 76, 'ink'); im.rect(0, 105, W, 75, 'slate4'); im.rect(0, 105, W, 2, 'fog'); im.rect(0, 140, W, 40, 'slate3')
    for i in range(80):  # провод
        x = 60 + i * 72 / 79; y = 24 + 92 * (i / 79) ** 2
        im.rect(int(x), int(y), 2, 2, 'redl')
    im.poly([(126, 76), (238, 76), (246, 124), (118, 124)], 'ink'); im.poly([(128, 78), (236, 78), (243, 122), (121, 122)], 'slate2'); im.poly([(128, 78), (236, 78), (236, 80), (128, 80)], 'phos' if f != 2 else 'green')
    dino(im, 168, 88)
    for s, x in ((1, 120), (-1, 244)):
        fist(im, x, 112, KS, KC, (x - s * 26, 140), flip=s < 0, cuff=None, wide=True)
    return im


def kirill_2(f):
    """Флешка на ладони: «ФИНАЛ_точно_2»."""
    im = Img(W, H)
    yard(im, 130)
    im.dither_rect(0, 0, W, 130, 'slate1', 3)
    d = (0, -1, 0, 1)[f]
    palm(im, 166, 86 + d, KS, KC, (330, 150))
    im.poly([(98, 52 + d), (206, 40 + d), (211, 72 + d), (103, 84 + d)], 'ink'); im.poly([(100, 54 + d), (204, 42 + d), (208, 70 + d), (105, 82 + d)], 'slate4')
    im.poly([(204, 46 + d), (228, 43 + d), (231, 65 + d), (208, 68 + d)], 'ink'); im.poly([(206, 48 + d), (226, 45 + d), (229, 63 + d), (209, 66 + d)], 'fog'); im.rect(213, 50 + d, 4, 4, 'ink'); im.rect(214, 58 + d, 4, 4, 'ink')
    im.poly([(108, 55 + d), (194, 45 + d), (198, 69 + d), (112, 79 + d)], 'paper')
    text(im, 'ФИНАЛ', 118, 54 + d, 'red', 2); text(im, 'ТОЧНО 2', 126, 67 + d, 'ink', 1)
    im.ellipse(107, 60 + d, 2, 2, 'phos' if f % 2 else 'greend')
    return im


def screen_fields(im, x, y, w, f, done, c='phos'):
    text(im, 'КЛИЕНТ', x, y, c, 2)
    for i, t in enumerate(('ИМЯ', 'ДАТА', 'СУММА')):
        yy = y + 18 + i * 17
        text(im, t, x, yy + 3, c); im.rect(x + 34, yy, w - 52, 11, c); im.rect(x + 35, yy + 1, w - 54, 9, 'night')
        n = (w - 58) if done or i < f else (w - 58) * (f + 1) // 5
        im.rect(x + 37, yy + 3, max(4, n), 5, c)
        if done or i < f:
            thick(im, [(x + w - 14, yy + 5), (x + w - 10, yy + 9), (x + w - 3, yy)], c, 2)


def kirill_3a(f):
    """Ровный зелёный: поля заполняются сами."""
    im = Img(W, H, 'slate1')
    for r, c in ((150, 'slate2'), (118, 'greend')):
        im.ellipse(160, 62, r, r * .66, c)
    terminal(im, 84, 14, 152, 84)
    screen_fields(im, 94, 22, 134, f, False)
    im.rect(0, 118, W, 62, 'ink'); im.rect(0, 120, W, 60, 'woodl'); im.rect(0, 120, W, 2, 'brass'); im.rect(130, 107, 60, 13, 'papers')
    for i, (x, y) in enumerate(((52, 26), (270, 30), (46, 84), (276, 90))):
        star(im, x, y, 2 + (f + i) % 3, 'phos')
    return im


def kirill_3b(f):
    """Терминал вверх ногами, помехи; провод уползает."""
    im = Img(W, H, 'slate1')
    scr = Img(152, 84, 'redd')
    for y in range(1, 84, 3):
        scr.hline(0, 151, y, 'ink')
    screen_fields(scr, 8, 8, 134, 2, False, 'redl')
    terminal(im, 84, 14, 152, 84, 'ink')
    for y in range(84):
        sh = (0, 0, 7, -5, 0, 3, 0, -9)[(y // 6 + f * 3) % 8]
        for x in range(152):
            q = scr.get((151 - x + sh) % 152, 83 - y)
            im.px[(14 + y) * W + 84 + x] = q
    for i in range(70):
        k = (i * 7919 + f * 3571) % 12768
        im.rect(84 + k % 148, 14 + k // 152, 4, 1, 'white' if i % 3 else 'cyan')
    im.rect(0, 118, W, 62, 'ink'); im.rect(0, 120, W, 60, 'woodl'); im.rect(0, 120, W, 2, 'brass'); im.rect(130, 107, 60, 13, 'papers')
    for i in range(110):
        x = 236 + i * .8; y = 100 + 8 * math.sin(i / 7 + f * 1.57)
        im.rect(int(x), int(y), 2, 2, 'redl')
    return im


def kirill_3c(f):
    """Ноутбук закрыт, на крышке динозавр."""
    im = Img(W, H)
    yard(im)
    behind(im, bust('npc_kirill', talk=f in (0, 2), eyeshape='narrow'), 40, -16, 110)
    parapet(im, 106)
    im.poly([(148, 66), (282, 56), (292, 112), (158, 122)], 'ink'); im.poly([(150, 68), (280, 58), (289, 110), (160, 120)], 'slate2'); im.poly([(150, 68), (280, 58), (280, 60), (150, 70)], 'slate4')
    d = Img(40, 30); dino(d, 6, 2)
    for y in range(30):
        for x in range(40):
            if d.get(x, y) is not None:
                im.rect(180 + x * 2, 60 + y * 2, 2, 2, 'phos' if d.get(x, y) != rgb('ink') else 'ink')
    fist(im, 160, 100, KS, KC, (118, 134), cuff=None, wide=True); fist(im, 288, 90, KS, KC, (330, 130), flip=True, cuff=None, wide=True)
    return im


# ================= Коробка с вещами =================
MS, MC = skin_ramp('npc_masha'), cloth_ramp('green')


def masha_1(f):
    """Маша одна у перил, в коробке кактус."""
    im = Img(W, H)
    yard(im)
    behind(im, bust('npc_masha', mouth='flat', blink=f == 2), 96, -18, 112)
    drops(im, f, 'mist', 130, 120)
    cactus(im, 214, 96, .9); im.rect(118, 80, 14, 18, 'ink'); im.rect(120, 82, 10, 16, 'white')
    box(im, 104, 94, 132, 60)
    for s, x in ((1, 98), (-1, 242)):
        fist(im, x, 112, MS, MC, (x - s * 24, 150), flip=s < 0, cuff=None, wide=True)
    return im


def masha_2(f):
    """Внутрь коробки сверху: кружка, бейдж, кактус, кубик."""
    im = Img(W, H, 'slate3')
    drops(im, f, 'slate4', 60)
    im.poly([(30, 0), (290, 0), (276, 12), (44, 12)], 'gold'); im.poly([(44, 0), (44, 180), (6, 180), (20, 0)], 'gold'); im.poly([(276, 0), (276, 180), (314, 180), (300, 0)], 'gold')
    im.rect(42, 6, 236, 174, 'ink'); im.rect(44, 8, 232, 172, 'woodl'); im.rect(44, 8, 232, 8, 'wood'); im.rect(44, 8, 8, 172, 'wood')
    im.dither_rect(52, 16, 224, 160, 'wood', 3)
    im.ellipse(92, 46, 25, 25, 'ink'); im.rect(114, 40, 14, 13, 'ink'); im.rect(114, 43, 11, 7, 'woodl'); im.ellipse(92, 46, 23, 23, 'white'); im.ellipse(92, 46, 18, 18, 'fog'); im.ellipse(92, 48, 17, 16, 'wood')
    im.rect(66, 82, 52, 36, 'ink'); im.rect(68, 84, 48, 32, 'white'); im.rect(68, 84, 48, 8, 'green'); im.blit(shrink(bust('npc_masha'), (24, 8, 80, 90), 20, 22), 71, 93); text(im, 'МАША', 94, 97, 'ink'); im.hline(94, 110, 106, 'slate4')
    im.line(92, 82, 120, 62, 'redd'); im.line(93, 82, 134, 74, 'redd')
    cactus(im, 170, 112, 1.25)
    rubik(im, 212, 58, 12)
    star(im, 254, 50, 2 + f % 3, 'white')
    return im


def masha_3(item):
    def draw(f):
        """Подарок на столе под лампой; в окне уходит фигурка с коробкой."""
        im = Img(W, H)
        desk_window(im)
        drops(im, f, 'slate4', 70, 86)
        x = 76 + f
        im.ellipse(x, 44, 6, 7, 'night'); torso(im, x, 50, 22, 72, 'night'); im.rect(x - 8, 72, 6, 16, 'night'); im.rect(x + 2, 72, 6, 14 + f % 2 * 2, 'night'); im.rect(x + 8, 56, 14, 12, 'brass'); im.rect(x + 8, 56, 14, 2, 'gold')
        for y in range(30, 140):  # конус лампы
            w = 22 + (y - 30) * 62 // 110
            for xx in range(192 - w, 192 + w):
                if (xx + y * 2) % 4 == 0:
                    im.set(xx, y, 'lamp')
        im.rect(191, 0, 3, 14, 'ink'); im.poly([(166, 32), (218, 32), (206, 12), (178, 12)], 'ink'); im.poly([(169, 30), (215, 30), (204, 14), (180, 14)], 'redd'); im.rect(172, 30, 40, 3, 'lamp')
        im.ellipse(192, 118, 54, 9, 'gold'); im.ellipse(196, 119, 30, 5, 'wood')
        if item == 'cactus':
            cactus(im, 192, 118, 1.1)
            for k in range(3):
                im.line(160 + k * 30, 112 + k % 2 * 6, 164 + k * 30, 113 + k % 2 * 6, 'phos')
        else:
            rubik(im, 166, 78, 13)
            star(im, 224, 70, 2 + f % 3, 'white')
        im.poly([(40, 108), (92, 104), (98, 128), (44, 132)], 'ink'); im.poly([(42, 109), (91, 106), (96, 127), (46, 130)], 'paper')
        for k in range(4):
            im.hline(50, 86, 112 + k * 4, 'slate4')
        return im
    return draw


# ================= Человек с дипломатом =================
def briefcase(im, x, y, w=70, h=44):
    im.rect(x + w / 2 - 12, y - 8, 24, 10, 'ink'); im.rect(x + w / 2 - 9, y - 5, 18, 7, 'slate3')
    im.rect(x - 1, y - 1, w + 2, h + 2, 'ink'); im.rect(x, y, w, h, 'woodd'); im.rect(x, y, w, 2, 'woodl'); im.rect(x, y + 14, w, 2, 'ink')
    for k in (12, w - 20):
        im.rect(x + k, y + 11, 8, 8, 'gold')


def diplo_1(f):
    """Тёмный плащ, очки в дождь; капли движутся, он — нет."""
    im = Img(W, H)
    yard(im)
    im.blit(bust('npc_diplo'), 96, -8)
    parapet(im, 106)
    drops(im, f, 'fog', 170, 126)
    briefcase(im, 214, 74, 72, 40)
    for x, k in ((100, 0), (222, 2)):  # капли с полей шляпы
        im.rect(x, 26 + (f + k) % 4 * 16, 2, 5, 'cyan')
    return im


def diplo_2(f):
    """В стёклах очков отражается вывеска банка; из дипломата торчит проводок."""
    im = Img(W, H, 'slate1')
    sk = SKIN['1']
    im.rect(20, 0, 280, 180, 'ink'); im.rect(22, 0, 276, 180, sk[1]); im.rect(262, 0, 36, 180, sk[2]); im.rect(22, 0, 10, 180, sk[0])
    im.rect(0, 0, W, 22, 'ink'); im.rect(0, 0, W, 19, 'slate2'); im.rect(0, 14, W, 2, 'slate4')
    im.poly([(150, 50), (172, 50), (180, 104), (142, 104)], sk[2]); im.ellipse(161, 104, 19, 9, sk[2]); im.ellipse(158, 100, 12, 7, sk[1])
    for x in (38, 176):
        im.rect(x - 2, 30, 110, 56, 'ink'); im.rect(x + 2, 34, 102, 48, 'night'); im.rect(x + 2, 34, 102, 3, 'slate3')
        im.rect(x + 14, 46, 78, 30, 'slate2'); im.rect(x + 18, 49, 70, 14, 'phos' if f != 2 else 'green'); text_mid(im, 'БАНК', x + 54, 51, 'night', 2)
        for k in range(5):
            im.rect(x + 20 + k * 14, 67, 8, 9, 'lamp' if (k + x) % 3 else 'slate1')
        im.line(x + 92, 36, x + 80, 56, 'white'); im.line(x + 96, 36, x + 84, 56, 'white')
    im.rect(146, 40, 32, 6, 'ink')
    im.poly([(104, 118), (161, 108), (218, 118), (226, 132), (96, 132)], 'ink')
    # дипломат в углу, проводок к воротнику
    briefcase(im, 236, 100, 90, 60)
    for i in range(46):
        im.rect(int(240 - i * .7), int(100 - 14 * math.sin(i / 14)), 2, 2, 'redl')
    im.ellipse(208, 98, 3, 3, 'redl' if f % 2 else 'redd')
    return im


def diplo_3a(f):
    """Внутри приоткрытого дипломата крутятся катушки."""
    im = Img(W, H, 'slate2')
    drops(im, f, 'slate4', 70)
    im.poly([(44, 40), (276, 40), (262, 2), (58, 2)], 'ink'); im.poly([(47, 38), (273, 38), (260, 4), (60, 4)], 'woodd'); im.poly([(60, 34), (260, 34), (251, 8), (69, 8)], 'redd')
    im.rect(40, 40, 240, 90, 'ink'); im.rect(43, 42, 234, 86, 'redd'); im.rect(43, 42, 234, 4, 'ink')
    im.rect(76, 50, 168, 72, 'ink'); im.rect(78, 52, 164, 68, 'slate4'); im.rect(78, 52, 164, 3, 'fog')
    for x in (118, 202):
        im.ellipse(x, 82, 27, 27, 'ink'); im.ellipse(x, 82, 25, 25, 'wood'); im.ellipse(x, 82, 16, 16, 'fog')
        for k in range(3):
            a = math.radians(k * 120 + f * 30)
            im.ellipse(x + 9 * math.cos(a), 82 + 9 * math.sin(a), 4, 4, 'ink')
        im.ellipse(x, 82, 3, 3, 'ink')
    im.line(118, 108, 160, 114, 'wood'); im.line(202, 108, 160, 114, 'wood'); im.rect(152, 108, 16, 10, 'ink')
    im.ellipse(160, 62, 5, 5, 'ink'); im.ellipse(160, 62, 4, 4, 'redl' if f % 2 == 0 else 'redd')
    im.rect(40, 128, 240, 52, 'ink'); im.rect(43, 130, 234, 50, 'woodd'); im.rect(43, 130, 234, 2, 'woodl')
    return im


def diplo_3b(f):
    """Пустое место у перил и сухой прямоугольник на мокром бетоне."""
    im = Img(W, H, 'slate2')
    for y in range(0, 52, 9):
        im.hline(0, W - 1, y, 'slate1')
        for x in range((y // 9 % 2) * 11, W, 22):
            im.vline(x, y, y + 8, 'slate1')
    im.rect(0, 52, W, 128, 'slate1'); im.rect(0, 52, W, 2, 'ink')
    for i in range(26):
        im.hline((i * 67) % 300, (i * 67) % 300 + 14 + i % 4 * 5, 58 + (i * 29) % 100, 'slate3')
    im.rect(0, 10, W, 8, 'ink'); im.rect(0, 11, W, 6, 'mist')
    for x in range(8, W, 44):
        im.rect(x, 17, 7, 44, 'ink'); im.rect(x + 1, 17, 5, 43, 'slate4')
    im.poly([(116, 78), (204, 78), (214, 112), (108, 112)], 'papers'); im.poly([(118, 80), (202, 80), (211, 110), (111, 110)], 'fog')
    for x in (140, 176):  # следы ботинок
        im.ellipse(x, 68, 9, 4, 'mist')
    drops(im, f, 'mist', 170, 150)
    for i in range(7):
        x, y = (i * 53 + f * 31) % 300 + 8, 122 + (i * 17) % 20
        im.ellipse(x, y, 2 + f % 3 * 2, 1 + f % 3, 'slate4')
    return im


SHOTS = [
    ('lunch-borrow-1', borrow_1, False), ('lunch-borrow-2', borrow_2, False), ('lunch-borrow-3a', borrow_3a, False), ('lunch-borrow-3b', borrow_3b, False), ('lunch-borrow-3c', borrow_3c, False),
    ('lunch-cat-1', cat_1, False), ('lunch-cat-2', cat_2, False), ('lunch-cat-3a', cat_3a, False), ('lunch-cat-3b', cat_3b, False),
    ('lunch-lighter-1', lighter_1, False), ('lunch-lighter-2', lighter_2, False), ('lunch-lighter-3a', lighter_3a, True), ('lunch-lighter-3b', lighter_3b, False),
    ('lunch-tolik_mock-1', tolik_mock_1, False), ('lunch-tolik_mock-2', tolik_mock_2, False), ('lunch-tolik_mock-3', tolik_mock_3, False),
    ('lunch-kirill-1', kirill_1, False), ('lunch-kirill-2', kirill_2, False), ('lunch-kirill-3a', kirill_3a, False), ('lunch-kirill-3b', kirill_3b, False), ('lunch-kirill-3c', kirill_3c, False),
    ('lunch-masha-1', masha_1, False), ('lunch-masha-2', masha_2, False), ('lunch-masha-3a', masha_3('cactus'), False), ('lunch-masha-3b', masha_3('rubik'), False),
    ('lunch-diplo-1', diplo_1, False), ('lunch-diplo-2', diplo_2, False), ('lunch-diplo-3a', diplo_3a, False), ('lunch-diplo-3b', diplo_3b, False),
]
