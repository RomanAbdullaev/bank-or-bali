"""«День рождения Гоши»: подарки и самокат в плёнке; торт; задувает; «А что подарил ты?»; лента снимков; иероглифы."""
from shots.friends import *  # noqa: F401, F403

PASTEL = ('81b7e2', 'f8a6b8', 'fce497', '8fe3a0', 'c9b4ff')


def flag(im, x, y, w):
    for i in range(int(w // 26)):
        u = x + i * 26; P(im, [(u, y), (u + 22, y), (u + 11, y + 22)], PASTEL[i % 5])


def s1(f=0):
    im = new(); room(im, 216); win(im, 376, 66, 478, 150, f); garland(im, f); part(im, [(30, 250), (120, 232), (400, 232), (490, 252), (420, 284), (90, 284)], '9e1e26'); part(im, [(60, 252), (130, 238), (390, 238), (458, 254), (402, 276), (110, 276)], '820f0f')
    gift(im, 22, 236, 74, 66, VIOL, 'fce497'); gift(im, 40, 168, 50, 34, YELL, 'c03a5b'); gift(im, 392, 240, 84, 60, BLUE, 'f8a6b8'); gift(im, 412, 178, 46, 36, PINK, 'ffffff')
    scooter(im, 172, 254, 1.55, 1, GREEN)
    # плёнка: полупрозрачный пузырчатый кокон по форме самоката
    x, y, k = 172, 254, 1.55; z = [(x + a * k, y + b * k) for a, b in ((-18, 1), (-20, -30), (6, -40), (62, -40), (70, -90), (66, -132), (110, -128), (112, -84), (122, -30), (120, 1))]; o = mask(im, z)
    for u, v in o:
        if (u + v) % 4 == 0 and v % 2 == 0:
            im.set(u, v, 'b9d9f0')
    stroke(im, z + z[:1], 'd6e4ee', 3, 3)
    for i in range(6):
        a = x + (-10 + i * 24) * k; stroke(im, [(a, y - 2), (a + 14, y - 58 if i < 4 else y - 160)], 'd6e4ee', 2, 1, o)
    d = x - 50 + f * 70; part(im, [(d, y - 220), (d + 7, y - 220), (d - 55, y + 6), (d - 62, y + 6)], 'ffffff', o)
    a, b = x + 89 * k, y - 122 * k
    for s in (-1, 1):
        part(im, [(a, b), (a + 34 * s, b - 24), (a + 42 * s, b - 4), (a + 18 * s, b + 8)], 'c03a5b'); part(im, [(a + 6 * s, b), (a + 28 * s, b - 14), (a + 34 * s, b - 4)], '9e1e26'); stroke(im, [(a, b), (a + 14 * s, b + 34)], 'c03a5b', 8, 6)
    part(im, oval(a, b, 8, 8), 'f8a6b8')
    gift(im, 108, 262, 52, 40, GREEN, 'fce497'); gift(im, 330, 268, 56, 36, RED, 'fce497'); return im


def cake(im, x, y, k=1.0, text=True):
    """Торт: (x, y) — середина верха."""
    part(im, oval(x, y + 122 * k, 206 * k, 26 * k), '3a1a16'); part(im, oval(x, y + 116 * k, 202 * k, 24 * k), 'd6c0c7'); part(im, oval(x, y + 112 * k, 196 * k, 21 * k), 'ffffff')
    o = P(im, [(x - 170 * k, y), (x + 170 * k, y), (x + 170 * k, y + 104 * k), (x - 170 * k, y + 104 * k)], 'ffecdb') | part(im, oval(x, y + 104 * k, 170 * k, 16 * k), 'ffecdb'); P(im, [(x + 120 * k, y), (x + 170 * k, y), (x + 170 * k, y + 120 * k), (x + 120 * k, y + 120 * k)], 'e0c4b8', o)
    part(im, oval(x, y, 170 * k, 22 * k), 'f8a6b8')
    for i in range(12):
        a = x + (-156 + i * 28.4) * k; h = (18, 30, 22, 34)[i % 4] * k; part(im, [(a - 15 * k, y + 8 * k), (a + 15 * k, y + 8 * k), (a + 11 * k, y + h), (a, y + h + 9 * k), (a - 11 * k, y + h)], 'f8a6b8', o); stroke(im, [(a - 6 * k, y + 14 * k), (a - 5 * k, y + h)], 'ffc6b5', 3 * k, 2 * k, o)
    for i in range(13):
        part(im, oval(x + (-160 + i * 26.6) * k, y + 114 * k, 11 * k, 9 * k, 12), 'f8a6b8'); part(im, oval(x + (-163 + i * 26.6) * k, y + 111 * k, 5 * k, 4 * k, 8), 'ffecdb')
    if text:
        say(im, 'С ДНЁМ РОЖДЕНИЯ,', x, y + 50 * k, max(1, int(3 * k)), '9e1e26', True); say(im, 'ГОША', x, y + 74 * k, max(1, int(5 * k)), '9e1e26', True)


def forest(im, x, y, w, n, f, lit=lambda i: True, lean=0, k=1.0, h=44):
    for row in range(3):
        for i in range(n):
            j = row * n + i; a = x - w / 2 + (i + .5 + (row % 2) * .4 - .2) * w / n; candle(im, a, y - 8 * k + row * 8 * k, (h + (j * 7) % 13) * k, f + j, lit(j), lean, PASTEL[(j * 2 + row) % 5], k)


def s2(f=0):
    im = new('3a1a16'); part(im, oval(256, 86, 300, 170), '5b1018'); part(im, oval(256, 80, 236, 128), '80432e'); part(im, oval(256, 76, 172, 92), '94432e'); garland(im, f, ((0, 8), (256, 24), (512, 6))); im.rect(0, 226, W, 74, '6c2418'); im.rect(0, 226, W, 3, '94432e'); cake(im, 256, 126, 1.12); forest(im, 256, 126, 330, 13, f, k=1.12); return im


def s3(f=0):
    im = new(); room(im, 230); garland(im, f); flag(im, 20, 70, 110); l = lena(im, 326, 34, 1.2, tilt=-6); l.head(mood='laugh', talk=f in (0, 1)); hat(im, l, c=('8fe3a0', '5e6c37', '3c4a31'))
    m = gosha(im, 74, 16, 1.4, tilt=7); m.head(blink=True); hat(im, m)
    # надутые щёки и губы трубочкой
    a = m.pt(64, 77); part(im, oval(a[0], a[1], 23, 12), SKINS[1][1])
    for u in (43, 86):
        c = m.pt(u, 70); part(im, oval(c[0], c[1], 17, 17), 'f8a691'); part(im, oval(c[0], c[1] + 1, 12, 11), 'e3775c'); part(im, oval(c[0] - 4, c[1] - 6, 5, 3, 8), 'ffc6b5')
    part(im, oval(a[0] + 3, a[1] + 2, 10, 10), 'c03a5b'); part(im, oval(a[0] + 4, a[1] + 2, 4, 5), INK)
    for i in range(3):
        stroke(im, [(a[0] + 18 + f * 5, a[1] + 6 + i * 8), (a[0] + 58 + f * 9, a[1] + 14 + i * 13)], 'eee2e6', 3, 1)
    im.rect(0, 256, W, 44, '94432e'); im.rect(0, 256, W, 3, 'cd8d59'); cake(im, 270, 222, .86, False); forest(im, 270, 222, 260, 11, f, lambda j: (j * 5) % 7 >= f * 1.6, 12 + f * 3, .92, 34); return im


def smoke(im, x, y, f):
    d = (0, 5, -3, -6)[f % 4]; stroke(im, [(x, y), (x + d, y - 14), (x - d, y - 28), (x + d * .6, y - 44)], 'c0a6ae', 3, 1)


def s4(f=0):
    im = new(); room(im, 230); garland(im, f); flag(im, 18, 76, 110); flag(im, 392, 76, 110); m = gosha(im, 164, 14, 1.44, tilt=(0, 3, 4, 2)[f]); m.head(talk=f in (1, 2)); hat(im, m)
    im.rect(0, 236, W, 64, '94432e'); im.rect(0, 236, W, 3, 'cd8d59'); part(im, [(100, 262), (150, 254), (190, 262), (170, 274), (116, 274)], '80432e'); cake(im, 440, 232, .5, False); forest(im, 440, 232, 150, 7, f, lambda j: False, 0, .6, 34)
    for i in range(4):
        smoke(im, 384 + i * 34, 196, f + i)
    # локти на столе, ладони вверх: «ну, а ты?»
    d = (0, -4, 0, 3)[f]; k = 1.44
    for s, e, w, g in ((-1, (146, 256), (112, 214 + d), 204), (1, (346, 256), (378, 212 - d), -26)):
        garm(m, s, e, w); open_(im, place(*w, g, k, -s), SKINS[1], k)
    return im


def mini(t, i, x0, y0, w, h, sk, lady=False):
    """Снимок в ленте: 0 — герой со спины, 1 — Лена, 2 — самокат, 3 — селфи Гоши."""
    o = P(t, [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], ('94432e', '80432e', '6c2418', 'ae6942')[i]); u = Img(W, H)
    if i == 0:
        hero_back(u, x0 + w / 2, y0 + 16, h / 130, sk, lady)
    elif i == 1:
        lena(u, x0 + w / 2 - h * .52, y0 + 4, h / 122, tilt=-5).head(mood='laugh')
    elif i == 2:
        scooter(u, x0 + w * .22, y0 + h - 8, h / 150)
        glint(u, int(x0 + w * .8), int(y0 + 16), 7)
    else:
        gosha(u, x0 + w / 2 - h * .58, y0 + 8, h / 112, tilt=-8).head()
    lay(t, u, o); return o


def s5a(f=0, skin=1, lady=False):
    im = new(); room(im, W); part(im, oval(256, 150, 250, 160), '94432e'); P(im, [(26, -14), (486, -14), (486, 262), (26, 262)], INK); P(im, [(30, -10), (482, -10), (482, 258), (30, 258)], '6a4d58'); P(im, [(36, -10), (476, -10), (476, 252), (36, 252)], 'ffffff'); im.rect(36, 0, 440, 24, 'eee2e6'); say(im, 'ГАЛЕРЕЯ: 412', 50, 7, 2, INK); say(im, '100%', 420, 7, 2, '5e6c37')
    kinds = (0, 2, 1, 2, 3, 0)
    for j, i in enumerate(kinds):
        x, y = 44 + j % 3 * 143, 32 + j // 3 * 109; mini(im, i, x, y, 138, 104, SKINS[int(skin)], lady)
    j = (0, 1, 3, 5)[f]; x, y = 44 + j % 3 * 143, 32 + j // 3 * 109; stroke(im, [(x, y, 1), (x + 138, y, 1), (x + 138, y + 104, 1), (x, y + 104, 1), (x, y, 1)], 'fce497', 5, 5); glint(im, x + 122, y + 16, (12, 8, 12, 8)[f])
    k = 1.5; w = (488, 232 + (0, 3, 0, 3)[f]); limb2(im, (600, 380), (552, 300), w, k, RED, False, 1, (RED[0], RED[1])); point2(im, place(*w, 218, k, -1), SKINS[1], k); return im


def glyphs(im, at, f):
    """Иероглифы из черт: читаются как письмо, но ничего не значат."""
    r = random.Random(5)
    for row in range(5):
        for col in range(3):
            u, v = .2 + col * .28, (.3 + row * .14); c = 'ffffff' if (row + f) % 4 else 'fce497'
            for i in range(5):
                a, b = r.uniform(-.09, .02), r.uniform(-.05, .05)
                p = [at(u - .09, v + b), at(u + .09, v + b)] if i % 2 == 0 else [at(u + a + .03, v - .05), at(u + a + .03 + r.uniform(-.05, .05), v + .055)]
                stroke(im, p, c, 2.4, 2)


def s5b(f=0):
    im = new(); room(im, 230); garland(im, f); l = lena(im, 6, 50, 1.16, tilt=9); l.head(mood='smirk'); m = gosha(im, 118, 14, 1.42, tilt=8); m.head(talk=f in (1, 2)); hat(im, m)
    im.rect(0, 244, W, 56, '94432e'); im.rect(0, 244, W, 3, 'cd8d59'); part(im, [(150, 272), (230, 262), (350, 262), (380, 272), (330, 284), (170, 284)], '80432e')
    # его левая держит телефон: пальцы за корпусом, большой на экране; правая тычет в иероглифы
    k = 1.42; w = (350, 246); garm(m, 1, (300, 270), w); v = place(*w, -34, k, -1); mass(im, v(*PALM), SKINS[1], v((2, 4), (12, 7), (22, 6), (20, 0), (6, 0)), v((-4, -4), (9, -5), (24, -6), (20, -11), (9, -10), (-4, -7)))
    at = phone(im, 402, 142, 118, 200, 6, '9e1e26'); glyphs(im, at, f); a = at(.5, .13); part(im, oval(a[0], a[1], 15, 15), 'fce497'); say(im, '?', a[0], a[1] - 7, 3, '9e1e26', True)
    digit(im, [p[:2] for p in v((4, 3), (20, 11), (35, 11))], SKINS[1], 6.2 * k, 3.5 * k)
    d = (0, 6, 0, 6)[f]; w = (264 + d, 214); garm(m, -1, (172, 262), w); point2(im, place(*w, -16, k, -1), SKINS[1], k); return im


SHOTS = {'1': s1, '2': s2, '3': s3, '4': s4, '5a': s5a, '5b': s5b}
