"""Обеденные кат-сцены: столовая (docs/lunch-scenes.md, сцены 1–7)."""
import math

from lunch_kit import *  # noqa: F401,F403


# ================= Последняя котлета =================
def cutlet_1(f):
    """Поднос на раздаче: крошки и одна котлета под лучом. За подносом — тётя Валя."""
    im = Img(W, H, 'slate3')
    tiles(im, 104, 'slate3', 'slate2')
    # вытяжка с лампой
    im.rect(104, 0, 112, 10, 'ink'); im.rect(106, 0, 108, 8, 'slate4'); im.rect(106, 0, 108, 2, 'mist')
    im.rect(140, 8, 40, 4, 'ink'); im.rect(142, 8, 36, 3, 'lamp')
    im.blit(bust('valya', blink=f == 3), 190, -14)
    # пустые кастрюли слева
    for x, h in ((14, 34), (62, 24)):
        im.rect(x - 1, 102 - h - 1, 44, h + 8, 'ink'); im.rect(x, 102 - h, 42, h + 7, 'mist'); im.rect(x, 102 - h, 6, h + 7, 'fog'); im.rect(x + 34, 102 - h, 8, h + 7, 'slate4')
        im.rect(x - 3, 99 - h, 48, 5, 'ink'); im.rect(x - 2, 100 - h, 46, 3, 'fog')
    # прилавок
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 95, W, 85, 'mist'); im.rect(0, 95, W, 3, 'white'); im.rect(0, 142, W, 38, 'slate4')
    im.rect(0, 140, W, 2, 'slate2')
    # поднос в перспективе
    im.poly([(66, 99), (254, 99), (280, 135), (40, 135)], 'ink'); im.poly([(68, 100), (252, 100), (277, 133), (43, 133)], 'fog')
    im.poly([(76, 103), (244, 103), (264, 129), (56, 129)], 'slate4'); im.poly([(78, 105), (242, 105), (261, 129), (59, 129)], 'mist')
    # луч: пятно света и конус
    im.ellipse(160, 117, 50, 11, 'papers'); im.ellipse(160, 117, 42, 9, 'lamp')
    for y in range(12, 109):
        w = 18 + (y - 12) * 28 // 97
        for x in range(160 - w, 160 + w):
            if (x + y * 2 + f % 2) % 4 == 0 and not (x > 206):
                im.set(x, y, 'lamp')
    # следы бывших котлет и крошки
    for x, y in ((92, 113), (222, 111), (234, 122), (84, 123)):
        im.ellipse(x, y, 11, 3, 'slate4'); im.ellipse(x - 1, y - 1, 9, 2, 'brass'); im.ellipse(x - 1, y - 1, 7, 1.5, 'mist')
    for i in range(26):
        x, y = 70 + (i * 53) % 184, 107 + (i * 17) % 20
        im.rect(x, y, 2, 1, 'woodl' if i % 3 else 'wood')
    cutlet(im, 160, 114, 25, 11, 7)
    steam(im, 150, 100, f, 24); steam(im, 168, 98, (f + 2) % 4, 20)
    return im


def cutlet_2(f, skin='1'):
    """Дуэль: две вилки над котлетой, над ними — прищур Риммы."""
    im = Img(W, H, 'slate2')
    tiles(im, 96, 'slate2', 'slate1')
    # «скоростные» лучи дуэли за головой
    for x0, x1 in ((0, 40), (60, 88), (232, 260), (280, 320)):
        im.dither_rect(x0, 0, x1 - x0, 94, 'slate3', 2)
    im.blit(bust('npc_rimma', eyeshape='narrow'), 182, -20)
    holder(im, 242, 57, f, -1)
    # стол
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 96, W, 84, 'woodl'); im.rect(0, 96, W, 2, 'brass')
    for y in range(108, 180, 13):
        im.hline(0, W - 1, y, 'wood')
    plate(im, 132, 118, 52, 16)
    cutlet(im, 132, 115, 24, 10, 7)
    a, b = ((0, 0), (1, -1), (0, 0), (-1, 0))[f], ((0, 0), (-1, 0), (1, -1), (0, 0))[f]
    fork(im, (116 + a[0], 107 + a[1]), (36 + a[0], 92 + a[1]))
    fist(im, 48 + a[0], 96 + a[1], SKIN[skin], HERO_SLEEVE, (-30, 128))
    sleeve_to(im, (278, 92), (252, 110), RIMMA_SLEEVE)
    fork(im, (149 + b[0], 107 + b[1]), (214 + b[0], 95 + b[1]))
    fist(im, 206 + b[0], 98 + b[1], SKIN['1'], RIMMA_SLEEVE, (250, 110), ring=True, flip=True, cuff=None)
    return im


def cutlet_3a(f):
    """Римма режет котлету на равные доли, как ведомость. Рядом счёты."""
    im = Img(W, H, 'slate3')
    tiles(im, 96, 'slate3', 'slate2')
    im.rect(20, 12, 62, 46, 'ink'); im.rect(22, 14, 58, 42, 'paper')
    for y in range(22, 52, 7):
        im.hline(28, 58 - y % 9, y, 'slate4'); im.hline(66, 73, y, 'red')
    im.blit(bust('npc_rimma', mouth='smirk', blink=f == 2), 96, -20)
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 96, W, 84, 'woodl'); im.rect(0, 96, W, 2, 'brass')
    for y in range(108, 180, 13):
        im.hline(0, W - 1, y, 'wood')
    # счёты
    im.rect(262, 104, 58, 32, 'ink'); im.rect(264, 106, 54, 28, 'woodd'); im.rect(267, 109, 48, 22, 'paper')
    for i, k in enumerate((3, 5, 2, 4)):
        y = 111 + i * 5
        im.hline(267, 314, y + 1, 'slate3')
        for j in range(7):
            im.rect(268 + j * 5 + (12 if j >= k else 0), y, 4, 3, 'ink' if j in (3,) else 'red')
    plate(im, 160, 118, 58, 17)
    # четыре равные доли
    c = Img(W, H); cutlet(c, 160, 115, 30, 11, 7)
    for i in range(4):
        x0 = 130 + i * 15
        for y in range(98, 132):
            for x in range(x0 - 2, x0 + 17):
                p = c.get(x, y)
                if p is not None and (x0 <= x < x0 + 15 or (i == 0 and x < x0) or (i == 3 and x >= x0 + 15)):
                    im.set(x + (i * 2 - 3) * 2, y, p)
    dy = (0, 1, 2, 1)[f]
    sleeve_to(im, (212, 92), (246, 108), RIMMA_SLEEVE)
    knife(im, (173, 116 + dy), (232, 86 + dy))
    fist(im, 225, 90 + dy, SKIN['1'], RIMMA_SLEEVE, (250, 108), ring=True, flip=True, cuff=None)
    sleeve_to(im, (108, 92), (74, 108), RIMMA_SLEEVE)
    fork(im, (130, 110), (88, 82))
    fist(im, 95, 88, SKIN['1'], RIMMA_SLEEVE, (70, 108), cuff=None)
    return im


def cutlet_3b(f, skin='1'):
    """Котлета на вилке крупно, в глубине Римма не глядя пишет в блокнот."""
    im = Img(W, H, 'slate2')
    tiles(im, 80, 'slate2', 'slate1')
    im.rect(178, 0, 126, 6, 'slate4'); im.rect(182, 6, 118, 2, 'lamp')
    # Римма вдалеке за столиком
    r = shrink(bust('npc_rimma', eyeshape='narrow', mouth='frown'), (0, 0, 128, 128), 88, 88)
    im.blit(r, 200, 4)
    im.rect(168, 86, 152, 94, 'ink'); im.rect(168, 88, 152, 92, 'wood'); im.rect(168, 88, 152, 2, 'woodl')
    # блокнот и рука с карандашом
    im.poly([(206, 92), (262, 92), (268, 112), (200, 112)], 'ink'); im.poly([(208, 93), (260, 93), (266, 111), (203, 111)], 'paper')
    for i in range(4):
        im.hline(212 - i, 236 + (i * 11) % 18, 96 + i * 4, 'slate4')
    hx = (246, 249, 252, 249)[f]
    thick(im, [(hx - 8, 106), (hx + 6, 88)], 'ink', 4); thick(im, [(hx - 6, 104), (hx + 6, 88)], 'gold', 2)
    blob(im, hx + 6, 99, 9, 7, (SKIN['1'][4],) * 4); blob(im, hx + 6, 99, 8, 6, SKIN['1'])
    limb(im, [(hx + 18, 100), (288, 102), (282, 88)], 'ink', 16); limb(im, [(hx + 18, 100), (288, 102), (282, 86)], RIMMA_SLEEVE[2], 14); limb(im, [(hx + 18, 98), (287, 99), (281, 84)], RIMMA_SLEEVE[1], 10)
    # передний план: тарелка с пюре, вилка с котлетой
    im.rect(0, 112, 176, 68, 'ink'); im.rect(0, 114, 174, 66, 'woodl'); im.rect(0, 114, 174, 2, 'brass')
    plate(im, 58, 122, 54, 14); blob(im, 46, 113, 28, 11, ('ffffff', 'fce497', 'debd52', 'cd8d59'))
    thick(im, [(32, 110), (44, 107), (58, 110)], 'debd52', 1)
    dy = (0, -1, -1, 0)[f]
    fork(im, (92, 58 + dy), (150, 124 + dy))
    fist(im, 142, 114 + dy, SKIN[skin], HERO_SLEEVE, (186, 176), flip=True)
    cutlet(im, 84, 50 + dy, 44, 24, 7)
    for i, (x, y) in enumerate(((58, 78), (92, 82))):  # капля жира
        if (f + i * 2) % 4 < 3:
            im.rect(x, y + ((f + i * 2) % 4) * 7, 2, 3, 'gold')
    steam(im, 66, 24, f, 20); steam(im, 98, 24, (f + 2) % 4, 18)
    return im


# ================= Акт за Лёшу =================
LS, LC = skin_ramp('npc_lesha'), cloth_ramp('blue')


def favor_1(f):
    """Башня папок подходит к столу, над ней — только кудри и очки."""
    im = Img(W, H, 'slate3')
    room(im)
    poster(im, 14, 24, 62, 66)
    behind(im, bust('npc_lesha', eyeshape='big'), 104, -20)
    limb(im, [(112, 92), (120, 108)], 'ink', 28); limb(im, [(112, 92), (120, 108)], LC[1], 26)
    limb(im, [(226, 92), (218, 108)], 'ink', 28); limb(im, [(226, 92), (218, 108)], LC[1], 26)
    cs = ('red', 'green', 'yellow', 'blue', 'brass', 'uv')
    for i in range(6):  # снизу вверх, качается сильнее к вершине
        sw = round((0, 1, 0, -1)[f] * i * .9)
        folder(im, 126 + sw + (i * 5) % 7, 110 - i * 11, 84, cloth_ramp(cs[i]))
    sw = (0, 5, 0, -5)[f]
    im.poly([(206 + sw, 50), (236 + sw, 62), (228 + sw, 72), (204 + sw, 60)], 'ink'); im.poly([(207 + sw, 52), (233 + sw, 62), (227 + sw, 70), (206 + sw, 59)], 'paper')
    for x, s in ((124, 1), (214, -1)):
        blob(im, x, 114, 11, 9, (LS[4],) * 4); blob(im, x, 114, 10, 8, LS)
        for k in range(3):
            im.hline(x - 4, x + 5, 110 + k * 4, LS[3])
    im.rect(268, 40, 30, 54, 'ink'); im.rect(270, 42, 26, 52, 'redd'); im.rect(273, 46, 20, 24, 'night')
    for k in range(6):
        im.rect(275 + k % 3 * 6, 49 + k // 3 * 10, 4, 7, ('yellow', 'phos', 'cyan')[k % 3])
    return im


def favor_2(f):
    """Акт на столе; палец прикрывает одну строчку."""
    im = Img(W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')
    plate(im, 30, 66, 50, 40); blob(im, 20, 60, 20, 14, ('ffffff', 'fce497', 'debd52', 'cd8d59')); cutlet(im, 48, 76, 19, 11, 5)
    im.rect(93, 5, 134, 175, 'wood'); im.rect(89, 1, 134, 179, 'ink'); im.rect(90, 2, 132, 178, 'paper')
    text_mid(im, 'АКТ', 156, 10, 'ink', 3)
    im.rect(98, 14, 12, 5, 'green'); im.rect(202, 14, 12, 5, 'green')
    for i, y in enumerate(range(34, 118, 8)):
        im.hline(100, 212 - (i * 23) % 40, y, 'slate4'); im.hline(100, 200 - (i * 23) % 40, y + 1, 'papers')
    # подозрительная строка из-под пальца
    text(im, 'НУ ПОЧТИ', 102, 72, 'red', 2)
    for r in (15, 14):  # след стакана
        for a in range(0, 360, 4):

            im.set(int(118 + r * math.cos(math.radians(a))), int(102 + r * .9 * math.sin(math.radians(a))), 'brass')
    glass(im, 270, 18, 34, 48)
    dx = (0, -1, 0, 1)[f]
    limb(im, [(330, 128), (246, 100)], 'ink', 40); limb(im, [(330, 128), (246, 100)], LC[1], 38); limb(im, [(330, 142), (246, 112)], LC[2], 10)
    limb(im, [(240, 98), (234, 96)], 'white', 34)
    blob(im, 212 + dx, 90, 22, 17, (LS[4],) * 4); blob(im, 212 + dx, 90, 21, 16, LS)
    finger(im, (142 + dx, 77), (200 + dx, 80), LS, 12); im.rect(136 + dx, 74, 6, 5, LS[0])
    for k in range(3):
        blob(im, 196 + dx + k * 3, 90 + k * 6, 9, 5, (LS[4],) * 4); blob(im, 196 + dx + k * 3, 90 + k * 6, 8, 4, LS)
    im.line(104, 116, 150, 104, 'ink')
    thick(im, [(96, 124), (138, 112)], 'ink', 5); thick(im, [(98, 123), (134, 113)], 'blue', 3)
    return im


def favor_3a(f, skin='1'):
    """Рукопожатие над актом; в другой руке Лёши — яркий билет."""
    im = Img(W, H, 'slate2')
    room(im, 94, 'slate2', 'slate1')
    behind(im, bust('npc_lesha', mouth='smile', blink=f == 2), 150, -18)
    im.poly([(96, 106), (190, 106), (202, 128), (84, 128)], 'ink'); im.poly([(98, 107), (188, 107), (199, 127), (87, 127)], 'paper')
    for y in range(111, 126, 4):
        im.hline(100, 180, y, 'slate4')
    d = (0, -2, 0, 2)[f]
    sleeve_to(im, (166, 92), (176, 102), LC)
    fist(im, 146, 88 + d, LS, LC, (184, 104), flip=True)
    fist(im, 124, 88 + d, SKIN[skin], HERO_SLEEVE, (10, 124))
    # билет
    sleeve_to(im, (262, 92), (280, 104), LC)
    t = (0, -1, -2, -1)[f]
    im.poly([(252, 28 + t), (306, 20 + t), (312, 48 + t), (258, 56 + t)], 'ink'); im.poly([(254, 30 + t), (305, 22 + t), (310, 47 + t), (259, 54 + t)], 'yellow')
    text(im, 'КИНО', 263, 34 + t, 'redd', 2); im.vline(299, 25 + t, 47 + t, 'brass')
    fist(im, 282, 66 + t, LS, LC, (284, 108), flip=True)
    for x, y in ((246, 20), (314, 14), (250, 62)):
        star(im, x, y, 2 + f % 2, 'lamp')
    return im


def favor_3b(f):
    """Лёша уходит; на полу остался лист."""
    im = Img(W, H, 'slate3')
    tiles(im, 88, 'slate3', 'slate2')
    im.rect(0, 88, W, 92, 'slate2')
    for y in range(88, 180, 12):
        im.hline(0, W - 1, y, 'slate1')
    for x in range(-60, 380, 40):
        im.line(160 + (x - 160) // 2, 88, x, 180, 'slate1')
    poster(im, 20, 14, 58, 62)
    # соседний стол с жертвой
    im.blit(mini(bust('npc_kirill', eyes='wide'), 60), 238, 22)
    im.rect(222, 78, 98, 5, 'ink'); im.rect(222, 79, 98, 3, 'woodl'); im.rect(234, 83, 4, 26, 'woodd'); im.rect(304, 83, 4, 26, 'woodd')
    dy = (0, 1, 0, 1)[f]
    cs = ('red', 'green', 'yellow', 'blue')
    for i in range(4):
        folder(im, 176 + (i * 3) % 5, 66 - i * 10 + dy, 44, cloth_ramp(cs[i]))
    back(im, 156, 20 + dy, 72, hair_ramp('brown'), LC, curly=True, bottom=122 + dy)
    limb(im, [(186, 82 + dy), (196, 78 + dy)], 'ink', 18); limb(im, [(186, 82 + dy), (196, 78 + dy)], LC[1], 16)
    im.rect(122, 122 + dy, 68, 58, 'ink'); im.rect(124, 122 + dy, 64, 58, 'slate1'); im.vline(156, 126, 179, 'ink')
    im.poly([(66, 104), (102, 100), (110, 116), (72, 121)], 'ink'); im.poly([(68, 105), (101, 102), (108, 115), (73, 119)], 'paper')
    for k in range(3):
        im.line(74 + k, 107 + k * 4, 98 + k * 2, 105 + k * 4, 'slate4')
    return im


# ================= Слух тёти Вали =================
VS, VC = skin_ramp('valya'), cloth_ramp('slate4')


def ladle(im, x, y, tail, drop=None):
    """Половник: чаша в (x, y), ручка к tail."""
    thick(im, [(x, y), tail], 'ink', 6); thick(im, [(x, y), tail], 'fog', 4); thick(im, [(x - 1, y - 1), (tail[0] - 1, tail[1])], 'white', 1)
    blob(im, x, y, 15, 10, ('2a191c',) * 4); blob(im, x, y, 14, 9, STEEL); im.ellipse(x, y - 4, 11, 3, 'wood')
    if drop is not None:
        im.rect(x - 1, y + 10 + drop * 5, 3, 4, 'wood')


def counter(im, line=94):
    im.rect(0, line, W, H - line, 'ink'); im.rect(0, line + 1, W, H - line, 'mist'); im.rect(0, line + 1, W, 3, 'white'); im.rect(0, 140, W, 40, 'slate4')


def rumor_1(f):
    """Раздача: тётя Валя с половником, пар, силуэты очереди."""
    im = Img(W, H, 'slate3')
    tiles(im, 96)
    im.rect(20, 14, 78, 54, 'ink'); im.rect(22, 16, 74, 50, 'woodd'); text(im, 'МЕНЮ', 40, 21, 'lamp', 2)
    for k in range(4):
        im.hline(30, 66 + (k * 7) % 12, 38 + k * 7, 'papers'); im.hline(82, 88, 38 + k * 7, 'gold')
    im.blit(bust('valya', blink=f == 3, talk=f == 1), 124, -18)
    counter(im)
    for x, c in ((58, 'brass'), (150, 'gold'), (242, 'redd')):
        im.ellipse(x, 113, 43, 14, 'ink'); im.ellipse(x, 113, 42, 13, 'fog'); im.ellipse(x, 113, 36, 10, 'slate4'); im.ellipse(x, 114, 34, 8, c)
        im.ellipse(x - 10, 112, 8, 2, 'lamp')
    for i, x in enumerate((44, 70, 138, 164, 232, 256)):
        steam(im, x, 104, (f + i) % 4, 26)
    sleeve_to(im, (240, 90), (262, 92), VC)
    ladle(im, 214, 92, (242, 44), f)
    fist(im, 240, 54, VS, VC, (266, 98), flip=True, cuff=None)
    shade(im, 304, 70, 84); shade(im, 0, 82, 80)  # очередь на переднем плане
    return im


def rumor_2(kind):
    def draw(f):
        """Тётя Валя шепчет; в облаке пара — силуэт приметы."""
        im = Img(W, H, 'slate2')
        tiles(im, 96, 'slate2', 'slate1')
        for i, (x, y, r) in enumerate(((60, 78, 24), (100, 84, 24), (36, 54, 26), (120, 54, 26), (52, 28, 26), (100, 26, 26), (78, 52, 46))):
            im.ellipse(x + (0, 1, 0, -1)[(f + i) % 4], y, r + 1, r * .9 + 1, 'mist')
        for i, (x, y, r) in enumerate(((60, 78, 24), (100, 84, 24), (36, 54, 26), (120, 54, 26), (52, 28, 26), (100, 26, 26), (78, 52, 46))):
            im.ellipse(x + (0, 1, 0, -1)[(f + i) % 4], y, r, r * .9, 'fog')
        # силуэт
        im.ellipse(78, 92, 34, 20, 'slate3'); im.rect(70, 62, 16, 16, 'slate3'); im.ellipse(78, 48, 18, 22, 'slate3')
        if kind == 'beard':
            blob(im, 78, 66, 21, 21, HAIR['brown'])
            for k in range(-14, 15, 7):
                im.vline(78 + k, 64, 80 - abs(k) // 2, HAIR['brown'][2])
            im.ellipse(78, 54, 9, 3, 'slate3')
        elif kind == 'yhat':
            im.ellipse(78, 34, 38, 7, 'ink'); im.ellipse(78, 33, 37, 6, 'yellow'); blob(im, 78, 25, 20, 12, CLOTH['yellow']); im.rect(59, 28, 39, 4, 'red')
        else:
            blob(im, 78, 32, 20, 13, CLOTH['blue']); im.rect(58, 33, 40, 5, 'blue'); im.poly([(40, 36), (74, 33), (74, 40), (42, 41)], 'uv')
        for x, y in ((148, 88), (158, 98)):
            im.ellipse(x, y, 7 - (x - 148) // 4, 5, 'fog')
        im.blit(bust('valya', talk=f in (0, 2), eyeshape='narrow'), 178, -16)
        counter(im)
        sleeve_to(im, (196, 96), (182, 100), VC)
        # ладонь у рта
        limb(im, [(182, 100), (200, 76)], 'ink', 24); limb(im, [(182, 100), (200, 76)], VC[1], 22)
        for k in range(4):
            limb(im, [(206, 74), (212 + k * 3, 46 + k * 4)], VS[4], 9)
        for k in range(4):
            limb(im, [(206, 74), (212 + k * 3, 46 + k * 4)], VS[1 + k % 2], 7)
        blob(im, 205, 72, 12, 11, VS)
        return im
    return draw


def rumor_3(f):
    """Поднос; под салфеткой — адрес «Голубой устрицы»."""
    im = Img(W, H, 'woodl')
    for y in range(6, H, 14):
        im.hline(0, W - 1, y, 'wood')
    im.rect(29, 7, 262, 150, 'ink'); im.rect(30, 8, 260, 150, 'mist'); im.rect(36, 14, 248, 138, 'slate4'); im.rect(38, 16, 246, 136, 'fog')
    plate(im, 108, 72, 62, 48); blob(im, 90, 66, 28, 20, ('ffffff', 'fce497', 'debd52', 'cd8d59'))
    cutlet(im, 134, 82, 22, 13, 9); blob(im, 118, 60, 18, 7, ('cd8d59', '94432e', '80432e', '6c2418'))
    steam(im, 92, 50, f, 28); steam(im, 126, 48, (f + 2) % 4, 24)
    # открытка-адрес и салфетка поверх
    im.poly([(186, 30), (270, 22), (278, 84), (194, 94)], 'ink'); im.poly([(188, 32), (268, 24), (276, 83), (195, 91)], 'uv')
    blob(im, 232, 54, 20, 13, CLOTH['blue']); blob(im, 232, 49, 20, 10, CLOTH['cyan'])
    for k in range(-14, 15, 7):
        im.line(232, 58, 232 + k, 42, 'blue')
    im.ellipse(232, 57, 4, 3, 'white')
    star(im, 250, 40, 2 + f % 2, 'white')
    text(im, 'УСТРИЦА', 203, 68, 'lamp', 2)
    im.poly([(180, 86), (276, 78), (280, 140), (182, 144)], 'ink'); im.poly([(182, 88), (275, 80), (278, 138), (184, 142)], 'white')
    im.poly([(182, 88), (222, 85), (196, 108)], 'fog')
    for k in range(5):
        im.line(196 + k * 16, 140, 192 + k * 16, 100, 'fog')
    return im


# ================= Пиджак для Палыча =================
def boss_1(f):
    """Телефон ползёт к краю стола, в компоте рябь."""
    im = Img(W, H, 'slate2')
    tiles(im, 40, 'slate2', 'slate1')
    im.rect(0, 40, W, 90, 'woodl'); im.rect(0, 40, W, 2, 'brass')
    for y in range(52, 128, 13):
        im.hline(0, W - 1, y, 'wood')
    im.rect(0, 126, W, 4, 'wood'); im.rect(0, 130, W, 50, 'ink')
    plate(im, 52, 74, 46, 20); cutlet(im, 40, 70, 18, 9, 3); blob(im, 66, 70, 18, 9, ('ffffff', 'fce497', 'debd52', 'cd8d59'))
    glass(im, 252, 34, 34, 50, f, True)
    dx, dy = ((0, 0), (3, -1), (-1, 1), (2, 0))[f]
    phone(im, 142 + dx, 38 + dy, 62, 94, 'uv')
    im.rect(146 + dx, 44 + dy, 54, 50, 'slate3')
    im.blit(shrink(palych(), (0, 0, 128, 128), 50, 50), 148 + dx, 44 + dy)
    text_mid(im, 'ПАЛЫЧ', 174 + dx, 98 + dy, 'white', 2)
    im.ellipse(160 + dx, 118 + dy, 6, 6, 'redl'); im.ellipse(188 + dx, 118 + dy, 6, 6, 'phos')
    for s in (-1, 1):
        for k in range(2):
            x = 173 + s * (42 + k * 8 + f % 2 * 2)
            im.line(x, 66 - k * 6, x + s * 3, 74, 'lamp'); im.line(x + s * 3, 74, x, 82 + k * 6, 'lamp')
    return im


JACKETS = ('classic', 'motley', 'white')


def mannequin(im, x, y, kind, sway=0):
    im.vline(x, y + 62, y + 90, 'slate4'); im.rect(x - 12, y + 88, 25, 3, 'slate4')
    im.rect(x - 3, y - 6, 7, 12, 'brass'); im.ellipse(x, y - 8, 5, 4, 'brass')
    r = {'classic': ('456fa6', '263b84', '222838'), 'white': ('ffffff', 'ffffff', 'b9c4d4'), 'motley': ('c03a5b', 'c03a5b', '9e1e26')}[kind]
    b = Img(W, H)
    b.poly([(x - 22, y + 10), (x - 8, y + 2), (x + 8, y + 2), (x + 22, y + 10), (x + 19, y + 60), (x - 19, y + 60)], r[1])
    b.poly([(x + 10, y + 3), (x + 22, y + 10), (x + 19, y + 60), (x + 12, y + 60)], r[2])
    if kind == 'motley':
        for yy in range(y, y + 62):
            for xx in range(x - 24, x + 24):
                if b.get(xx, yy) is not None:
                    b.set(xx, yy, ('redl', 'yellow', 'blue', 'green', 'violet', 'brass')[((xx - x + 28) // 7 + (yy - y) // 7 * 2) % 6])
    b.poly([(x - 7, y + 2), (x + 7, y + 2), (x, y + 28)], 'white'); b.rect(x - 1, y + 6, 3, 18, 'redd')
    b.line(x - 8, y + 2, x, y + 30, 'ink'); b.line(x + 8, y + 2, x, y + 30, 'ink'); b.vline(x, y + 30, y + 59, 'ink')
    for k in (38, 48):
        b.rect(x + 3, y + k, 2, 2, 'gold')
    b.outline('ink'); im.blit(b, 0, 0)


def boss_2(f):
    """Экран пополам: Палыч в трещащем пиджаке и витрина с тремя манекенами."""
    im = Img(W, H, 'woodl')
    im.rect(0, 0, 150, H, 'wood')
    for x in range(8, 150, 14):
        im.vline(x, 0, H, 'woodd')
    im.blit(palych(), 6, 14)
    b = f % 2
    for x, y in ((24, 124), (112, 120)):  # швы трещат
        im.line(x, y, x + 5, y + 6, 'white'); im.line(x + 5, y + 6, x + 1, y + 12, 'white')
        star(im, x + 12 - b * 2, y - 4, 2 + b, 'lamp')
    phone(im, 114, 48, 14, 42); fist(im, 122, 78, SKIN['1'], CLOTH['night'], (134, 132), flip=True)
    # витрина
    im.poly([(158, 0), (320, 0), (320, 180), (142, 180)], 'night')
    for y in range(6, 128):
        x0 = 164 - y * 16 // 180
        im.hline(x0, 319, y, 'slate2')
    im.rect(160, 0, 160, 8, 'redd')
    for x in range(160, 320, 20):
        im.rect(x, 0, 10, 12, 'red'); im.rect(x + 10, 0, 10, 12, 'white')
    for i, (x, k) in enumerate(((190, 'classic'), (238, 'motley'), (286, 'white'))):
        for y in range(14, 100):
            w = 6 + y // 7
            for xx in range(x - w, x + w):
                if (xx + y * 2) % 5 == 0:
                    im.set(xx, y, 'slate3')
        mannequin(im, x, 38, k)
    im.rect(148, 126, 172, 54, 'slate4'); im.rect(148, 126, 172, 2, 'fog')
    im.line(300 - f * 3, 16, 280 - f * 3, 60, 'mist'); im.line(304 - f * 3, 16, 284 - f * 3, 60, 'mist')
    im.poly([(155, 0), (160, 0), (145, 180), (140, 180)], 'ink')
    return im


def boss_3a(kind):
    def draw(f):
        """Угадали: Палыч перед зеркалом, большой палец вверх."""
        im = Img(W, H, 'wood')
        for x in range(6, W, 16):
            im.vline(x, 0, H, 'woodd')
        im.rect(74, 0, 172, 180, 'ink'); im.rect(76, 0, 168, 180, 'gold'); im.rect(80, 0, 160, 180, 'brass'); im.rect(84, 0, 152, 180, 'ink'); im.rect(86, 0, 148, 180, 'cyan')
        for k in range(3):
            x = 226 - k * 12
            for y in range(0, 130):
                if 86 <= x - y // 2 < 234:
                    im.set(x - y // 2, y, 'white')
        im.blit(palych(kind), 92, 14)
        im.rect(92, 142, 128, 38, 'ink')
        d = (0, -2, -3, -2)[f]
        limb(im, [(250, 170), (238, 110 + d)], 'ink', 32)
        r = {'classic': '263b84', 'motley': 'c03a5b', 'white': 'ffffff'}[kind]
        limb(im, [(250, 170), (238, 110 + d)], r, 30)
        limb(im, [(232, 76 + d), (232, 56 + d)], '94432e', 14); limb(im, [(232, 76 + d), (232, 56 + d)], SKIN['1'][1], 12); im.rect(228, 50 + d, 6, 5, SKIN['1'][0])
        fist(im, 234, 84 + d, SKIN['1'], CLOTH['night'], (237, 104 + d), flip=True)
        limb(im, [(238, 112 + d), (240, 124 + d)], r, 30); im.rect(224, 98 + d, 28, 5, 'white')
        for i, (x, y) in enumerate(((60, 30), (268, 28), (54, 90), (286, 70))):
            star(im, x, y, 2 + (f + i) % 3, 'lamp')
        return im
    return draw


def boss_3b(kind):
    def draw(f):
        """Не угадали: рукава до локтей, телефон у уха, движутся только часы."""
        im = Img(W, H, 'wood')
        for x in range(6, W, 16):
            im.vline(x, 0, H, 'woodd')
        im.ellipse(52, 46, 27, 27, 'ink'); im.ellipse(52, 46, 25, 25, 'gold'); im.ellipse(52, 46, 22, 22, 'paper')
        for x, y in ((52, 27), (71, 46), (52, 65), (33, 46)):
            im.rect(x - 1, y - 1, 3, 3, 'ink')
        thick(im, [(52, 46), (42, 38)], 'ink', 3)
        hx, hy = ((52, 28), (70, 46), (52, 64), (34, 46))[f]
        thick(im, [(52, 46), (hx, hy)], 'red', 1); im.rect(50, 44, 4, 4, 'ink')
        im.blit(palych(kind, 'flat'), 104, 0)
        im.rect(0, 122, W, 58, 'ink'); im.rect(0, 124, W, 56, 'woodl'); im.rect(0, 124, W, 2, 'brass')
        r = {'classic': '263b84', 'motley': 'c03a5b', 'white': 'ffffff'}[kind]
        # короткий рукав и голое предплечье
        limb(im, [(224, 108), (254, 116)], 'ink', 30); limb(im, [(224, 108), (254, 116)], r, 28)
        limb(im, [(256, 114), (232, 74)], '94432e', 20); limb(im, [(256, 114), (232, 74)], SKIN['1'][1], 18)
        phone(im, 208, 40, 13, 42)
        fist(im, 218, 66, SKIN['1'], SKIN['1'], (234, 80), flip=True, cuff=None)
        text(im, '— — —', 262, 40, 'fog', 2)
        return im
    return draw


# ================= Председатель в кадре =================
def chair_1(f):
    """Двери настежь, контровой свет, силуэты председателя и фотографа; ложки замерли."""
    im = Img(W, H, 'slate2')
    tiles(im, 120, 'slate2', 'slate1')
    im.rect(76, 4, 168, 118, 'ink'); im.rect(80, 8, 160, 114, 'lamp'); im.rect(96, 16, 128, 106, 'white')
    for x, s in ((44, 1), (244, -1)):  # створки
        im.poly([(x, 0 if s > 0 else 8), (x + 34, 8 if s > 0 else 0), (x + 34, 122 if s > 0 else 132), (x, 132 if s > 0 else 122)], 'ink')
        im.poly([(x + 2, 4), (x + 32, 9), (x + 32, 120), (x + 2, 126)], 'wood'); im.rect(x + 9, 24, 16, 30, 'lamp')
    im.rect(0, 122, W, 58, 'slate1'); im.poly([(80, 122), (240, 122), (300, 180), (20, 180)], 'papers')
    s = silhouette(bust('chair')); im.blit(s, 88, 14)
    im.rect(88, 122, 128, 0, 'night')
    p = silhouette(mini(bust('npc_kirill'), 84), 'slate1'); im.blit(p, 184, 40)
    im.rect(204, 62, 30, 20, 'ink'); im.ellipse(219, 72, 8, 8, 'slate3'); im.rect(208, 56, 12, 6, 'ink')
    if f == 1:
        star(im, 214, 57, 8, 'white')
    star(im, 152, 90, 2 + f, 'white')  # улыбка блестит и в контровом
    for x, y, w, h in ((22, 86, 70, 58), (302, 84, 74, 56), (74, 104, 50, 84)):
        shade(im, x, y, w, 'ink')
        sx = x + (30 if x < 160 else -30)
        thick(im, [(x + (14 if x < 160 else -14), y + 44), (sx, y + 24)], 'ink', 8)
        thick(im, [(sx, y + 24), (sx, h)], 'fog', 2); im.ellipse(sx, h, 4, 6, 'fog')
    return im


def chair_2(f):
    """Отбелённая улыбка и плакат с точно такой же."""
    im = Img(W, H, 'slate3')
    room(im)
    poster(im, 206, 4, 92, 96)
    behind(im, bust('chair'), 40, -18)
    b = (1, 3, 5, 3)[f]
    star(im, 96, 58, b, 'white'); star(im, 252, 58, b - 1, 'white')
    plate(im, 120, 116, 44, 13)
    return im


def chair_3a(f):
    """Готовое фото: председатель, котлета и плечо героя."""
    im = Img(W, H, 'slate1')
    for k in range(16):  # лучи вспышки

        a = math.radians(k * 22.5 + f * 5)
        im.poly([(160, 66), (160 + 260 * math.cos(a), 66 + 260 * math.sin(a)), (160 + 260 * math.cos(a + .16), 66 + 260 * math.sin(a + .16))], 'slate2')
    im.rect(61, 3, 198, 136, 'ink'); im.rect(62, 4, 196, 134, 'white'); im.rect(70, 12, 180, 104, 'cyan')
    c = Img(180, 104)
    c.blit(bust('chair'), 14, -6)
    c.ellipse(166, 96, 46, 40, 'night'); c.ellipse(150, 50, 0, 0, 'night')
    c.poly([(120, 104), (134, 66), (158, 58), (180, 56), (180, 104)], 'slate4'); c.line(120, 104, 134, 66, 'ink'); c.line(134, 66, 158, 58, 'ink')
    cutlet(c, 112, 84, 22, 12, 7); thick(c, [(112, 95), (112, 104)], 'fog', 3)
    im.blit(c, 70, 12)
    text_mid(im, 'ЧЕСТНО — ЗНАЧИТ ВМЕСТЕ!', 160, 122, 'red', 1)
    star(im, 148, 84, 2 + f, 'white')
    for i, (x, y) in enumerate(((40, 24), (284, 34), (30, 96), (292, 100))):
        star(im, x, y, 2 + (f + i) % 4, 'lamp')
    return im


def chair_3b(f):
    """Мир сквозь гранёный стакан: восемь улыбок."""
    im = Img(W, H, 'red')
    im.rect(0, 0, W, 14, 'fog'); im.rect(0, 14, W, 3, 'redl')
    head = shrink(bust('chair'), (28, 6, 72, 92), 34, 44)
    for i in range(8):
        x = i * 40
        o = Img(40, 180, ('red', 'redd')[i % 2])
        o.blit(head, 3, 34 + (0, 5, 2, 7, 3, 6, 1, 4)[i], flip=i % 2 == 1)
        for y in range(180):
            for xx in range(40):
                if (xx + y) % 4 == 0:
                    o.set(xx, y, 'redl')
        im.blit(o.copy(), x, 17)
        im.rect(x, 0, 2, H, 'redl'); im.vline(x + 2, 17, H - 1, 'white' if i % 3 == 0 else 'redl')
    for i, (x, y) in enumerate(((60, 112), (178, 108), (262, 116))):
        yy = y + (0, 1, 2, 1)[(f + i) % 4]
        blob(im, x, yy, 21, 12, ('2a191c',) * 4); blob(im, x, yy, 20, 11, CLOTH['wood']); thick(im, [(x - 10, yy - 3), (x + 8, yy + 2)], 'ink', 1)
    for i in range(9):
        x, y = 16 + i * 36, 110 - (i * 31 + f * 9) % 90
        im.ellipse(x, y, 2.5, 2.5, 'papers')
    return im


# ================= Сплетни Снежаночки =================
SS, SC = SKIN['1'], CLOTH['redl']


def nails(im, x, y, s=1):
    """Лак на кончиках пальцев."""
    for k in range(4):
        im.rect(x + s * k * 5, y + k % 2, 3, 4, 'redl')


def secret(im, x, y):
    im.rect(x - 1, y - 1, 74, 24, 'ink'); im.rect(x, y, 72, 22, 'papers'); im.rect(x, y, 72, 2, 'white'); im.rect(x + 4, y + 5, 64, 13, 'ink'); im.rect(x + 5, y + 6, 62, 11, 'paper')
    text(im, 'СЕКРЕТНО', x + 6, y + 9, 'red', 1); im.rect(x + 50, y + 8, 12, 7, 'redd')


def lacquer(im, x, y):
    im.rect(x - 1, y - 13, 12, 26, 'ink'); im.rect(x + 2, y - 12, 6, 11, 'slate2'); im.rect(x, y, 10, 12, 'redl'); im.vline(x + 2, y + 2, y + 9, 'white')


def gossip_1(f):
    """Отдельный столик: пилка, лак, телефон и папка «Секретно» под чашкой."""
    im = Img(W, H, 'slate3')
    room(im)
    poster(im, 20, 14, 60, 68)
    behind(im, bust('npc_snezh', blink=f == 3), 124, -18)
    sleeve_to(im, (138, 94), (126, 106), SC); fist(im, 158, 100, SS, SC, (120, 108), cuff=None)
    sleeve_to(im, (238, 94), (250, 106), SC); fist(im, 216, 98, SS, SC, (256, 108), flip=True, cuff=None)
    dx = (0, 4, 0, -4)[f]
    thick(im, [(172 + dx, 88), (206 + dx, 94)], 'ink', 5); thick(im, [(172 + dx, 88), (206 + dx, 94)], 'fog', 3)
    nails(im, 160, 86)
    secret(im, 22, 104); im.ellipse(76, 104, 17, 6, 'ink'); im.ellipse(76, 104, 16, 5, 'white')
    im.rect(65, 84, 22, 20, 'ink'); im.rect(66, 85, 20, 18, 'white'); im.rect(67, 86, 18, 3, 'wood'); im.rect(87, 89, 5, 9, 'white')
    lacquer(im, 270, 108); phone(im, 288, 104, 24, 24, 'violet')
    return im


def gossip_2(f):
    """Пилка показывает вверх — на этажи руководства."""
    im = Img(W, H, 'night')
    # банк снаружи в разрезе: горит только верхний этаж
    im.rect(178, 0, 142, 130, 'ink'); im.rect(182, 0, 138, 130, 'slate2')
    for r in range(4):
        for c in range(4):
            x, y = 190 + c * 32, 6 + r * 30
            lit = r == 0
            im.rect(x, y, 24, 20, 'lamp' if lit else 'slate1')
            if lit and c in (1, 2):
                im.ellipse(x + 12, y + 9, 4, 5, 'ink'); im.rect(x + 6, y + 14, 12, 6, 'ink')
            im.vline(x + 12, y, y + 19, 'ink')
        im.hline(182, 319, 29 + r * 30, 'slate4')
    im.blit(bust('npc_snezh', eyeshape='narrow', talk=f in (0, 2)), 14, -16)
    im.rect(0, 94, W, 86, 'ink'); im.rect(0, 96, W, 84, 'woodl'); im.rect(0, 96, W, 2, 'brass')
    d = (0, -2, 0, 1)[f]
    sleeve_to(im, (124, 94), (152, 108), SC)
    thick(im, [(156, 70 + d), (182, 22 + d)], 'ink', 7); thick(im, [(156, 70 + d), (182, 22 + d)], 'fog', 5); thick(im, [(157, 66 + d), (180, 24 + d)], 'white', 1)
    fist(im, 154, 74 + d, SS, SC, (156, 110), cuff=None)
    for k in range(3):
        im.rect(186 + k * 5, 14 - k * 4 + d, 3, 3, 'yellow')
    secret(im, 20, 106); lacquer(im, 232, 110)
    return im


def gossip_3a(kind):
    def draw(f):
        """Матовая дверь начальства: за стеклом — тень вашего будущего."""
        im = Img(W, H, 'wood')
        for x in range(4, W, 14):
            im.vline(x, 0, H, 'woodd')
        im.rect(166, 0, 140, 180, 'ink'); im.rect(170, 0, 132, 180, 'woodl'); im.rect(180, 8, 112, 104, 'ink')
        im.rect(182, 10, 108, 100, 'lamp' if kind != 'low' else 'mist')
        im.dither_rect(182, 10, 108, 100, 'papers' if kind != 'low' else 'slate4', 3)
        im.ellipse(178, 124, 5, 5, 'gold')
        c = 'slate2'
        if kind == 'high':  # кресло начальника
            im.ellipse(236, 40, 24, 26, c); im.rect(212, 40, 48, 40, c); im.rect(200, 62, 12, 22, c); im.rect(260, 62, 12, 22, c); im.rect(206, 78, 60, 12, c); im.rect(233, 90, 6, 14, c); im.rect(216, 104, 40, 5, c)
            for i in range(2):
                star(im, 198 + i * 76, 24 + i % 2 * 8, 2 + (f + i) % 3, 'yellow')
        elif kind == 'mid':  # весы
            t = (-4, 0, 4, 0)[f]
            im.rect(234, 24, 5, 78, c); im.rect(218, 100, 38, 6, c); thick(im, [(202, 36 + t), (270, 36 - t)], c, 4); im.ellipse(236, 24, 5, 5, c)
            for x, y in ((202, 36 + t), (270, 36 - t)):
                im.line(x, y, x - 13, y + 32, c); im.line(x, y, x + 13, y + 32, c); im.ellipse(x, y + 34, 16, 5, c)
        else:  # коробка с вещами
            im.poly([(204, 62), (268, 62), (262, 106), (210, 106)], c); im.poly([(204, 62), (194, 50), (226, 54), (232, 62)], c); im.poly([(268, 62), (280, 50), (248, 54), (240, 62)], c)
            im.rect(246, 28, 5, 28, c); im.ellipse(240, 32, 7, 4, c); im.ellipse(257, 28, 7, 4, c); im.rect(216, 40, 12, 16, c)
            for i in range(10):
                x, y = 186 + (i * 37) % 100, 12 + (i * 29 + f * 24) % 94
                im.vline(x, y, y + 4, 'fog')
        im.blit(bust('npc_snezh', talk=f in (0, 2), mouth='flat' if kind == 'low' else 'smile'), 18, -10)
        im.rect(0, 116, 160, 64, 'ink'); im.rect(0, 118, 158, 62, 'woodl'); im.rect(0, 118, 158, 2, 'brass')
        return im
    return draw


def gossip_3b(f):
    """Снова ногти: крупно руки, пилка и папка, придвинутая к себе."""
    im = Img(W, H, 'redl')
    im.rect(0, 0, W, 70, 'red'); im.ellipse(160, 20, 150, 60, 'redl'); im.ellipse(160, 6, 34, 14, SS[1])
    for x in range(132, 190, 7):
        im.ellipse(x, 14 + (6 if 146 < x < 176 else 2), 3, 3, 'white')
    for x in (70, 236):
        im.poly([(x, 0), (x + 18, 0), (x + 14, 54), (x + 2, 60)], 'gold'); im.vline(x + 8, 0, 52, 'brass')
    im.rect(0, 70, W, 110, 'ink'); im.rect(0, 72, W, 108, 'woodl'); im.rect(0, 72, W, 2, 'brass')
    for y in range(86, 180, 13):
        im.hline(0, W - 1, y, 'wood')
    secret(im, 124, 104)
    limb(im, [(-10, 120), (70, 92)], 'ink', 42); limb(im, [(-10, 120), (70, 92)], SC[1], 40)
    for k in range(4):  # растопыренные пальцы
        tip = (150 + (0, 8, 6, -4)[k], 54 + k * 12)
        finger(im, tip, (96, 78 + k * 7), SS, 9); im.ellipse(tip[0] + 1, tip[1], 5, 4, 'ink'); im.ellipse(tip[0] + 1, tip[1], 4, 3, 'redl'); im.set(tip[0], tip[1] - 1, 'white')
    blob(im, 88, 88, 22, 19, (SS[4],) * 4); blob(im, 88, 88, 21, 18, SS)
    dx = (0, 5, 0, -5)[f]
    thick(im, [(150 + dx, 46), (238 + dx, 78)], 'ink', 9); thick(im, [(150 + dx, 46), (238 + dx, 78)], 'fog', 7); thick(im, [(152 + dx, 45), (230 + dx, 73)], 'white', 2)
    fist(im, 236 + dx, 78, SS, SC, (340, 124), flip=True, cuff=None)
    for i in range(5):
        im.rect(158 + i * 6, 62 + (i * 7 + f * 5) % 30, 1, 1, 'white')
    return im


# ================= Рецензия на выступление =================
def valya_mock_1(f):
    """Герой входит с подносом; вся столовая обернулась; на стене — «ЗВЕЗДА»."""
    im = Img(W, H, 'slate3')
    tiles(im, 92)
    im.rect(98, 4, 124, 32, 'ink'); im.rect(100, 6, 120, 28, 'paper'); text_mid(im, 'ЗВЕЗДА', 161, 13, 'red', 3)
    for x in (100, 214):
        im.rect(x, 5, 5, 3, 'cyan')
    for i, k in enumerate(('npc_lesha', 'npc_masha', 'npc_kirill', 'npc_tolik')):
        x = (2, 74, 178, 252)[i]
        im.blit(mini(bust(k, mouth='smile' if i % 2 else 'grin', blink=f == i), 66), x, 34)
        im.rect(x - 4, 94, 74, 6, 'ink'); im.rect(x - 4, 95, 74, 4, 'woodl'); im.rect(x - 4, 95, 74, 1, 'brass')
    im.rect(0, 100, W, 80, 'slate2')
    for x in (2, 74, 178, 252):
        im.rect(x - 4, 94, 74, 6, 'ink'); im.rect(x - 4, 95, 74, 4, 'woodl'); im.rect(x + 4, 100, 4, 30, 'woodd'); im.rect(x + 58, 100, 4, 30, 'woodd')
        im.ellipse(x + 20, 95, 9, 2, 'white')
    # герой — тёмный силуэт
    dy = f % 2
    shade(im, 160, 46 + dy, 84, 'ink')
    im.rect(104, 104 + dy, 112, 5, 'ink'); im.rect(106, 105 + dy, 108, 2, 'fog')
    im.rect(192, 90 + dy, 12, 14, 'ink'); im.rect(193, 91 + dy, 10, 13, 'red'); im.ellipse(122, 103 + dy, 12, 3, 'white')
    if f in (1, 3):  # один хлопок
        for a, b in ((290, 34), (302, 28), (314, 34)):
            im.line(a, b, a + (a - 302) // 4, b - 6, 'lamp')
    return im


def valya_mock_2(f):
    """Половник вместо микрофона."""
    im = Img(W, H, 'slate2')
    tiles(im, 96, 'slate2', 'slate1')
    for y in range(0, 96):  # луч прожектора
        w = 30 + y * 60 // 96
        for x in range(170 - w, 170 + w):
            if (x + y * 2) % 4 == 0:
                im.set(x, y, 'lamp')
    im.blit(bust('valya', talk=f in (0, 2), mouth='grin'), 110, -18)
    counter(im)
    sleeve_to(im, (128, 94), (100, 104), VC)
    d = (0, 1, 0, -1)[f]
    thick(im, [(120, 84 + d), (146, 66 + d)], 'ink', 7); thick(im, [(120, 84 + d), (146, 66 + d)], 'fog', 5)
    blob(im, 148, 62 + d, 13, 12, ('2a191c',) * 4); blob(im, 148, 62 + d, 12, 11, STEEL)
    fist(im, 116, 86 + d, VS, VC, (92, 112), cuff=None)
    for i, (x, y) in enumerate(((60, 30), (84, 60), (266, 26), (250, 64), (288, 84))):  # ноты и блёстки
        yy = y - (f + i) % 4 * 2
        im.ellipse(x, yy, 4, 3, 'yellow'); im.vline(x + 3, yy - 13, yy, 'yellow'); im.hline(x + 3, x + 8, yy - 13, 'yellow')
    for x, c in ((52, 'brass'), (258, 'gold')):
        im.ellipse(x, 116, 41, 13, 'ink'); im.ellipse(x, 116, 40, 12, 'fog'); im.ellipse(x, 117, 33, 8, c)
    return im


def valya_mock_3(f):
    """Котлета во весь экран, по краям трясутся плечи."""
    im = Img(W, H, 'slate2')
    for i, (k, x) in enumerate((('npc_tolik', -46), ('npc_lesha', 240))):
        im.blit(bust(k, blink=True, talk=True), x, -14 + (0, 2, 0, 2)[(f + i) % 4])
    for i, (k, x) in enumerate((('npc_masha', 58), ('npc_kirill', 190))):
        im.blit(mini(bust(k, blink=True, mouth='grin'), 76), x, 2 + (0, 1, 0, 1)[(f + i) % 4])
    for y in range(0, 100):  # расфокус
        for x in range(W):
            if (x + y) % 3 == 0:
                im.set(x, y, 'slate2')
    im.rect(0, 74, W, 106, 'ink'); im.rect(0, 76, W, 104, 'woodl'); im.rect(0, 76, W, 2, 'brass')
    plate(im, 160, 106, 128, 38)
    cutlet(im, 160, 86, 92, 38, 11)
    steam(im, 110, 44, f, 34); steam(im, 160, 38, (f + 1) % 4, 34); steam(im, 210, 44, (f + 2) % 4, 34)
    return im


SHOTS = [
    # имя кадра, рисунок, рисовать ли для каждого тона кожи героя
    ('lunch-cutlet-1', cutlet_1, False), ('lunch-cutlet-2', cutlet_2, True), ('lunch-cutlet-3a', cutlet_3a, False), ('lunch-cutlet-3b', cutlet_3b, True),
    ('lunch-favor-1', favor_1, False), ('lunch-favor-2', favor_2, False), ('lunch-favor-3a', favor_3a, True), ('lunch-favor-3b', favor_3b, False),
    ('lunch-rumor-1', rumor_1, False), ('lunch-rumor-3', rumor_3, False),
    ('lunch-boss-1', boss_1, False), ('lunch-boss-2', boss_2, False),
    ('lunch-chair-1', chair_1, False), ('lunch-chair-2', chair_2, False), ('lunch-chair-3a', chair_3a, False), ('lunch-chair-3b', chair_3b, False),
    ('lunch-gossip-1', gossip_1, False), ('lunch-gossip-2', gossip_2, False), ('lunch-gossip-3b', gossip_3b, False),
    ('lunch-valya_mock-1', valya_mock_1, False), ('lunch-valya_mock-2', valya_mock_2, False), ('lunch-valya_mock-3', valya_mock_3, False),
]
SHOTS += [('lunch-rumor-2-' + k, rumor_2(k), False) for k in ('beard', 'yhat', 'bcap')]
SHOTS += [('lunch-boss-3a-' + k, boss_3a(k), False) for k in JACKETS] + [('lunch-boss-3b-' + k, boss_3b(k), False) for k in JACKETS]
SHOTS += [('lunch-gossip-3a-' + k, gossip_3a(k), False) for k in ('high', 'mid', 'low')]
