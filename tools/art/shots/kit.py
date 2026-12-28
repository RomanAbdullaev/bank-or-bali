"""Общий набор для сцен 512×300: человек с руками, кисти, предметы, фоны. Сцена — один файл shots/lunch_<код>.py или
shots/eve_<код>.py со словарём SHOTS = {экран: функция(f) или функция(f, skin=1)}."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import mask, plane, stroke  # noqa: E402, F401
from shots import body  # noqa: E402
from shots.body import FIST, axis, grip, flat, pinch  # noqa: E402, F401
import lang  # noqa: E402
from shots.common import GLYPHS, SKINS, cutlet, finger, glint, lay, layer, letters, part, pigeon, star, tint  # noqa: E402, F401
from shots.porch import cable, dino, terminal, window, yard  # noqa: E402, F401
from shots.smoke import back, cig, puff, wisp  # noqa: E402, F401
from shots.view import View  # noqa: E402, F401

W, H = 512, 300
# ткань: свет, основной, тень, складка
HERO = ('8797b0', '5b6d89', '415069', '2f3749')
BLACK = ('6a4d58', '402b2f', '2a191c', '161a26')
NAVY = ('456fa6', '263b84', '222838', '161a26')
BLUE = ('81b7e2', '456fa6', '263b84', '222838')
SKY = ('b9d9f0', '81b7e2', '456fa6', '263b84')
RED = ('c03a5b', '9e1e26', '820f0f', '5b1018')
PINK = ('f8a6b8', 'c03a5b', '9e1e26', '5b1018')
GREEN = ('919445', '5e6c37', '3c4a31', '222838')
YELL = ('fce497', 'debd52', 'cd8d59', 'ae6942')
WHITE = ('ffffff', 'eee2e6', 'd6c0c7', 'c0a6ae')
VIOL = ('c9b4ff', '9b7bff', '6f55b8', '3f3170')
TAN = ('e0a377', 'cd8d59', 'ae6942', '80432e')
BROWN = ('b86640', '94432e', '80432e', '3a1a16')
GREY = ('d6c0c7', 'c0a6ae', '997d84', '6a4d58')
WOOD = ('b86640', '94432e', '80432e', '6c2418', '3a1a16')
STEEL = ('b9c4d4', '8797b0', '5b6d89', '415069')
INK, NIGHT, CREAM, GOLD = '2a191c', '161a26', 'ffecdb', 'debd52'

GLYPHS.update({
    'P': '###|#.#|###|#..|#..', 'E': '###|#..|##.|#..|###', 'I': '#|#|#|#|#', 'S': '###|#..|###|..#|###', '$': '.#.|###|##.|.##|###|.#.',
    'Ь': '#...|#...|###.|#..#|###.', 'Ю': '#..#.|#.#.#|###.#|#.#.#|#..#.', 'Ц': '#..#.|#..#.|#..#.|#####|....#', 'Щ': '#.#.#.|#.#.#.|#.#.#.|######|.....#', 'Э': '###.|...#|.###|...#|###.',
    'Й': '.##.|#..#|#.##|##.#|#..#', 'Ё': '#.#|...|###|##.|###', 'Ъ': '##...|.#...|.###.|.#..#|.###.', ',': '..|..|..|.#|#.', '?': '##.|..#|.#.|...|.#.', '+': '...|.#.|###|.#.|...', '%': '#..#|..#.|.#..|#..#|....',
    '9': '###|#.#|###|..#|##.', '/': '..#|..#|.#.|#..|#..', '«': '.....|.#.#.|#.#..|.#.#.|.....', '»': '.....|#.#..|.#.#.|#.#..|.....', '=': '...|###|...|###|...', '(': '.#|#.|#.|#.|.#', ')': '#.|.#|.#|.#|#.', '№': '#.#..|###..|###.#|#.#..|#.#.#'})


def new(c=NIGHT):
    im = Img(W, H); im.rect(0, 0, W, H, c)
    return im


def P(im, pts, c, clip=None):
    """Многоугольник с прямыми углами."""
    return part(im, [tuple(p[:2]) + (1,) for p in pts], c, clip)


def wide(s, k=1):
    return sum((len(GLYPHS[ch].split('|')[0]) + 1) * k for ch in lang.tr(s)) - k


def say(im, s, x, y, k, c, mid=False, tilt=0):
    """Надпись; mid — x это середина; tilt — наклон в градусах."""
    x -= wide(s, k) / 2 if mid else 0
    a = math.tan(math.radians(tilt))
    letters(im, s, lambda u, v: (x + u, y + v + u * a), k, c)


def quadmap(p):
    """Четыре угла (по часовой от левого верхнего) → at(u, v), u и v от 0 до 1."""
    a, b, c, d = p

    def at(u, v):
        return ((a[0] * (1 - u) + b[0] * u) * (1 - v) + (d[0] * (1 - u) + c[0] * u) * v, (a[1] * (1 - u) + b[1] * u) * (1 - v) + (d[1] * (1 - u) + c[1] * u) * v)
    return at


def rot(x, y, deg, k=1.0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda *p: [(x + (a * c - b * s) * k, y + (a * s + b * c) * k) + tuple(h) for a, b, *h in p]


# ---------------- кисти: x, y — запястье, deg — куда смотрит рука ----------------
def point(im, w, deg, k, sk, up=1, nail=None):
    """Указательный палец."""
    q = axis(w[0], w[1], deg, k, up)
    o = part(im, q((-3, -10), (12, -14), (27, -12), (30, 0), (26, 13), (10, 14), (-3, 10)), sk[1]); part(im, q((-3, 3), (14, 6), (29, 4), (26, 13), (10, 14), (-3, 10)), sk[2], o)
    for i in (3, 2, 1):
        finger(im, *q((20, -8 + 6 * i), (31, -8 + 6 * i), (24, -5 + 6 * i)), 8.5 * k, sk)
    finger(im, *q((22, -8), (38, -10), (54, -9)), 9 * k, sk, nail); finger(im, *q((8, 4), (20, 4), (29, 0)), 9 * k, sk)


def thumb(im, w, deg, k, sk, up=1, nail=None):
    """Большой палец вверх."""
    q = axis(w[0], w[1], deg, k, up)
    o = part(im, q((-3, -10), (10, -15), (28, -12), (33, 1), (28, 14), (10, 15), (-3, 10)), sk[1]); part(im, q((-3, 3), (14, 7), (31, 4), (28, 14), (10, 15), (-3, 10)), sk[2], o)
    for i in (3, 2, 1, 0):
        finger(im, *q((32, -7 + 6.6 * i), (30, -8 + 6.6 * i), (18, -7 + 6.6 * i)), 8.5 * k, sk)
    finger(im, *q((12, -8), (17, -20), (15, -33)), 10 * k, sk, nail)


def cup(im, w, deg, k, sk, up=1, nail=None):
    """Раскрытая ладонь вверх: на неё кладут предмет."""
    q = axis(w[0], w[1], deg, k, up)
    for i in range(3, -1, -1):
        finger(im, *q((28, -6 + 5 * i), (42, -10 + 5 * i), (53 - (0, -3, 0, 5)[i], -17 + 5 * i)), 8.5 * k, sk, nail)
    o = part(im, q((-3, -10), (14, -9), (32, -8), (37, 4), (30, 14), (12, 15), (-3, 10)), sk[1]); part(im, q((2, -5), (16, -5), (30, -3), (27, 4), (12, 5)), sk[0], o); part(im, q((-3, 5), (14, 9), (34, 8), (30, 14), (12, 15), (-3, 10)), sk[2], o)
    finger(im, *q((8, -6), (20, -16), (32, -20)), 9.5 * k, sk, nail)


HANDS = {'grip': grip, 'flat': flat, 'point': point, 'thumb': thumb, 'cup': cup, 'pinch': pinch}


def hand(im, kind, w, deg, k, sk, up=1, nail=None):
    if kind == 'grip':
        grip(im, w, deg, k, sk, up, nail)
    elif kind:
        HANDS[kind](im, w, deg, k, sk, up, nail)


def limb(im, s, e, w, k, cloth, sk, kind='flat', deg=None, up=1, nail=None, size=1.0, cuffc=None, bare=False):
    """Рука от плеча: рукав, кисть, манжета. deg по умолчанию — продолжение предплечья. bare — голая рука."""
    if deg is None:
        deg = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    c = tuple(sk) if bare else cloth
    body.arm(im, s, e, w, k, c, size, folds=not bare); hand(im, kind, w, deg, k, sk, up, nail)
    if not bare:
        body.cuff(im, w, deg, k, cuffc or cloth[0], cloth[2], size)


def reach(im, a, w, k, sk, kind='flat', cloth=HERO, deg=None, up=1, cuffc='eee2e6'):
    """Рука героя из-за края кадра: a — точка за краем, w — запястье."""
    m = ((a[0] + w[0]) / 2, (a[1] + w[1]) / 2)
    limb(im, a, m, w, k, cloth, sk, kind, deg, up, cuffc=cuffc)


_EXT = {}


def extent(char):
    """Левый и правый край плеч внизу портрета: туловище продолжает их, а не торчит коробкой."""
    if char.__name__ not in _EXT:
        g = char.draw(); xs = [x for x in range(128) if g.px[126 * 128 + x]]; _EXT[char.__name__] = (min(xs), max(xs) + 1) if xs else (2, 126)
    return _EXT[char.__name__]


class Man:
    """Человек из chars/: голова и плечи — портрет, туловище и руки — тем же масштабом k."""
    def __init__(self, im, char, x, y, k, cloth, sk=1, tilt=0, mirror=False, bottom=300, nail=None, clip=None):
        self.im, self.char, self.x, self.y, self.k, self.cloth, self.sk = im, char, x, y, k, cloth, SKINS[sk] if isinstance(sk, int) else sk
        self.tilt, self.mirror, self.bottom, self.nail, self.clip = tilt, mirror, bottom, nail, clip
        im.men = getattr(im, 'men', []) + [self]             # по этому списку рукав сам находит плечо (arms.owner)
        if getattr(char, 'raster', False) and cloth[1] == '402b2f':
            self.cloth = char.CLOTH                        # ткань — тон в тон с рисунком дизайнера

    def torso(self, l=None, r=None):
        v = 'face' in str(getattr(self.char, 'USES', '')) or getattr(self.char, 'raster', False)
        a, b = extent(self.char) if v else (6, 124)
        if self.mirror and v:
            a, b = 128 - b, 128 - a
        l, r = a if l is None else l, b if r is None else r
        if self.y + 120 * self.k < self.bottom:
            o = P(self.im, [(self.x + l * self.k, self.y + 120 * self.k), (self.x + r * self.k, self.y + 120 * self.k), (self.x + (r - 8) * self.k, self.bottom), (self.x + (l + 8) * self.k, self.bottom)], self.cloth[1], self.clip)
            P(self.im, [(self.x + (r - 14) * self.k, self.y + 120 * self.k), (self.x + r * self.k, self.y + 120 * self.k), (self.x + (r - 8) * self.k, self.bottom), (self.x + (r - 34) * self.k, self.bottom)], self.cloth[2], o)
            for a, b in ((.36, .4), (.62, .6)):
                stroke(self.im, [(self.x + 128 * self.k * a, self.y + 124 * self.k), (self.x + 128 * self.k * b, self.bottom)], self.cloth[3], 2 * self.k, 1, o)
        return self

    def head(self, **kw):
        lay(self.im, layer(self.char, self.x, self.y, self.k, tilt=self.tilt, mirror=self.mirror, **kw), self.clip)
        return self

    def draw(self, **kw):
        self.torso().head(**kw)
        if getattr(self.char, 'raster', False):
            self.char.below(self)
        return self

    def hang(self, sides='lr'):
        """Просто опущенные руки: l — левая в кадре, r — правая. Без них плечо портрета обрезано и торчит углом."""
        from shots.arms import arm_, joint
        for s in [(-1, 1)['lr'.index(c)] for c in sides]:
            x, y = joint(self, s); arm_(self, s, (x + 5 * s * self.k, y + 62 * self.k), (x + 1 * s * self.k, y + 136 * self.k))
        return self

    def sh(self, s):
        """Плечо: s = -1 — левое в кадре, 1 — правое."""
        return (self.x + (64 + 44 * s) * self.k, self.y + 119 * self.k)

    def arm(self, s, e, w, kind='flat', deg=None, up=1, **kw):
        limb(self.im, self.sh(s), e, w, self.k, self.cloth, self.sk, kind, deg, up, self.nail, **kw)
        return self

    def pt(self, x, y):
        return View(None, self.char, self.x, self.y, self.k, self.tilt, self.mirror).pt((x, y))


# ---------------- предметы ----------------
def box3(im, x, y, w, h, d, c, up=None):
    """Коробка: фасад (x, y, w, h), вправо вверх глубина d."""
    e = d * .5 if up is None else up
    P(im, [(x + w, y), (x + w + d, y - e), (x + w + d, y + h - e), (x + w, y + h)], c[2]); P(im, [(x, y), (x + d, y - e), (x + w + d, y - e), (x + w, y)], c[0])
    o = P(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c[1]); stroke(im, [(x + 1, y + 1), (x + w - 1, y + 1)], c[0], 2, 2, o)
    return o


def paper(im, x, y, w, h, deg=0, lines=5, c=CREAM, ink='c0a6ae', shade='d6c0c7'):
    """Лист с центром (x, y)."""
    q = rot(x, y, deg)
    P(im, q((-w / 2 + 3, -h / 2 + 3), (w / 2 + 3, -h / 2 + 3), (w / 2 + 3, h / 2 + 3), (-w / 2 + 3, h / 2 + 3)), INK)
    o = P(im, q((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)), c); P(im, q((w / 2 - 5, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - 4), (w / 2 - 5, h / 2 - 4)), shade, o)
    for i in range(lines):
        v = -h / 2 + h * (i + 1) / (lines + 1); stroke(im, q((-w * .38, v), (w * (.36 - (i * 7 % 5) * .06), v)), ink, 2)
    return q


def phone(im, x, y, w, h, deg=0, screen='263b84', case='2a191c'):
    """Телефон с центром (x, y); возвращает at(u, v) экрана, 0…1."""
    q = rot(x, y, deg); r = w * .1
    part(im, q((-w / 2 + r, -h / 2), (w / 2 - r, -h / 2), (w / 2, -h / 2 + r), (w / 2, h / 2 - r), (w / 2 - r, h / 2), (-w / 2 + r, h / 2), (-w / 2, h / 2 - r), (-w / 2, -h / 2 + r)), case); stroke(im, q((-w / 2 + 1, h / 2 - r), (-w / 2 + 1, -h / 2 + r), (-w / 2 + r, -h / 2 + 1)), '6a4d58', 2)
    p = q((-w * .42, -h * .42), (w * .42, -h * .42), (w * .42, h * .42), (-w * .42, h * .42)); P(im, p, screen)
    return quadmap(p)


def coin(im, x, y, r, c=('fce497', 'debd52', 'ae6942'), s='1'):
    n = 20
    def d(q, u=0, v=0):
        return [(x + u + q * math.cos(i * math.tau / n), y + v + q * math.sin(i * math.tau / n)) for i in range(n)]
    part(im, d(r, 1, r * .18), c[2]); part(im, d(r), c[1]); part(im, d(r * .78, -r * .05, -r * .05), c[0]); part(im, d(r * .7), c[1])
    if s:
        say(im, s, x + 1, y - r * .4, max(1, int(r / 5.5)), c[2], True)


def mug(im, x, y, k=1.0, c=WHITE, tea='80432e'):
    """Кружка, (x, y) — середина дна."""
    part(im, [(x + 14 * k, y - 26 * k), (x + 28 * k, y - 26 * k), (x + 28 * k, y - 8 * k), (x + 13 * k, y - 7 * k)], c[2]); part(im, [(x + 14 * k, y - 21 * k), (x + 22 * k, y - 21 * k), (x + 22 * k, y - 12 * k), (x + 13 * k, y - 12 * k)], INK)
    o = P(im, [(x - 16 * k, y - 34 * k), (x + 16 * k, y - 34 * k), (x + 14 * k, y), (x - 14 * k, y)], c[1]); P(im, [(x + 5 * k, y - 34 * k), (x + 16 * k, y - 34 * k), (x + 14 * k, y), (x + 5 * k, y)], c[2], o); stroke(im, [(x - 11 * k, y - 28 * k), (x - 10 * k, y - 6 * k)], c[0], 4 * k, 3 * k, o)
    part(im, [(x - 16 * k, y - 34 * k), (x, y - 39 * k), (x + 16 * k, y - 34 * k), (x, y - 29 * k)], c[0]); part(im, [(x - 13 * k, y - 34 * k), (x, y - 37 * k), (x + 13 * k, y - 34 * k), (x, y - 31 * k)], tea)


def steam(im, x, y, f, h=46, c='d6c0c7', n=2, w=4):
    for i in range(n):
        d = (3, 6, -3, -6)[(f + i * 2) % 4]; u = x + (i - (n - 1) / 2) * 14
        stroke(im, [(u, y), (u + d, y - h * .3), (u - d, y - h * .65), (u + d * .5, y - h)], c, w, 1)


def cactus(im, x, y, k=1.0, pot=TAN):
    """Кактус Маши: (x, y) — середина дна горшка."""
    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    G = ('8fe3a0', '5e6c37', '3c4a31')
    for p in (((-10, -50), (-26, -52), (-30, -66), (-28, -78), (-20, -78), (-19, -64), (-10, -62)), ((10, -42), (26, -44), (30, -56), (30, -70), (22, -71), (20, -57), (10, -54))):
        o = part(im, q(*p), G[1]); part(im, q(*[(a - 2, b) for a, b in p[3:]]), G[0], o)
    o = part(im, q((-12, -30, 1), (-14, -70), (-8, -92), (0, -97), (8, -92), (14, -70), (12, -30, 1)), G[1]); part(im, q((-12, -34), (-13, -70), (-6, -92), (-6, -60)), G[0], o); part(im, q((6, -92), (14, -70), (12, -30), (5, -30)), G[2], o)
    for i in range(9):
        a, b = q((-7 + i * 7 % 17, -40 - i * 6))[0]; stroke(im, [(a, b), (a + 3 * k, b - 3 * k)], CREAM, 1.5 * k, 1)
    part(im, q((-8, -92), (-10, -104), (0, -100), (10, -105), (8, -92)), 'c03a5b'); part(im, q((-4, -95), (0, -101), (4, -95)), 'fce497')
    o = P(im, q((-19, -34), (19, -34), (14, 0), (-14, 0)), pot[1]); P(im, q((7, -34), (19, -34), (14, 0), (5, 0)), pot[2], o); P(im, q((-22, -40), (22, -40), (21, -29), (-21, -29)), pot[1]); stroke(im, q((-21, -39), (21, -39)), pot[0], 3 * k)


def rubik(im, x, y, s=16, seed=2, solved=True):
    """Кубик Рубика: (x, y) — нижний угол передней грани, s — клетка."""
    r = random.Random(seed); C = ('9e1e26', 'debd52', '456fa6', '5e6c37', 'eee2e6', 'e3775c'); d = s * .5
    for i in range(3):
        for j in range(3):
            P(im, [(x + i * s, y - (j + 1) * s), (x + (i + 1) * s, y - (j + 1) * s), (x + (i + 1) * s, y - j * s), (x + i * s, y - j * s)], INK); P(im, [(x + i * s + 2, y - (j + 1) * s + 2), (x + (i + 1) * s - 1, y - (j + 1) * s + 2), (x + (i + 1) * s - 1, y - j * s - 1), (x + i * s + 2, y - j * s - 1)], 'c03a5b' if solved else r.choice(C))
            def t(u, v, i=i, j=j):
                return (x + (i + u) * s + (j + v) * d, y - 3 * s - (j + v) * d)
            P(im, [t(0, 0), t(1, 0), t(1, 1), t(0, 1)], INK); P(im, [t(.1, .1), t(.9, .1), t(.9, .9), t(.1, .9)], r.choice(C))
            def g(u, v, i=i, j=j):
                return (x + 3 * s + (i + u) * d, y - (j + v) * s - (i + u) * d)
            P(im, [g(0, 0), g(1, 0), g(1, 1), g(0, 1)], INK); P(im, [g(.12, .12), g(.88, .12), g(.88, .88), g(.12, .88)], r.choice(C))


def cat(im, x, y, k=1.0, c=('e3775c', 'b86640', '94432e'), f=0, asleep=False, mirror=1):
    """Кошка сидит: (x, y) — середина низа."""
    def q(*p):
        return [(x + a * k * mirror, y + b * k) + tuple(h) for a, b, *h in p]
    stroke(im, q((20, -6), (38, -10), (42, -26), (34, -38 + (0, 3, 6, 3)[f % 4])), c[1], 8 * k, 4 * k)
    o = part(im, q((-18, 0), (-22, -24), (-12, -46), (10, -46), (24, -22), (24, 0)), c[1]); part(im, q((8, -44), (24, -22), (24, 0), (8, 0)), c[2], o); part(im, q((-12, 0), (-12, -24), (-2, -30), (6, -20), (6, 0)), CREAM, o)
    h = part(im, q((-24, -58), (-22, -78, 1), (-12, -70), (6, -70), (16, -79, 1), (18, -58), (10, -42), (-14, -42)), c[1]); part(im, q((6, -70), (16, -79), (18, -58), (10, -42), (4, -50)), c[2], h)
    for i in (-12, -3, 5):
        stroke(im, q((i, -70), (i + 1, -62)), c[2], 3 * k, 1, h)
    part(im, q((-12, -52), (-2, -55), (6, -51), (2, -43), (-9, -43)), CREAM, h)
    for a in (-13, 5):
        if asleep:
            stroke(im, q((a - 4, -57), (a, -55), (a + 4, -57)), INK, 2 * k)
        else:
            part(im, q((a - 4, -58), (a, -62), (a + 4, -58), (a, -54)), 'debd52'); P(im, q((a - 1, -61), (a + 1, -61), (a + 1, -55), (a - 1, -55)), INK)
    part(im, q((-5, -52), (0, -52), (-2, -49)), 'c03a5b')
    for a, b in ((-8, -26), (4, 14)):
        stroke(im, q((a, -49), (b, -51)), CREAM, 1); stroke(im, q((a, -47), (b, -45)), CREAM, 1)


def bird(im, x, y, k=1.0, d=1, c=None, peck=0):
    """Голубь: (x, y) — между лапами, d — куда смотрит."""
    a0, b0, g = c or ('8797b0', '5b6d89', '2f3749')
    def q(*p):
        return [(x + a * k * d, y + b * k) + tuple(h) for a, b, *h in p]
    for a in (-3, 4):
        stroke(im, q((a, -8), (a + 1, 0), (a + 5, 0)), 'c03a5b', 2 * k, 1.5 * k)
    part(im, q((-14, -18), (-34, -8), (-32, -4), (-12, -8)), g); o = part(im, q((-18, -14), (-12, -26), (6, -30), (18, -24), (16, -12), (4, -6), (-10, -7)), a0); part(im, q((-18, -16), (-6, -24), (6, -20), (-2, -10), (-24, -8)), b0); stroke(im, q((-18, -12), (0, -14)), g, 2 * k, 1)
    if peck:
        part(im, q((10, -26), (20, -20), (24, -8), (16, -8), (8, -16)), '6f8a4c'); part(im, q((16, -12), (26, -12), (28, -4), (20, -2)), g); part(im, q((25, -5), (30, 1), (22, -2)), 'c0a6ae'); im.rect(x + (22 if d > 0 else -24) * k, y - 9 * k, 2 * k, 2 * k, GOLD)
    else:
        part(im, q((6, -28), (9, -40), (18, -40), (20, -24), (12, -20)), '6f8a4c'); part(im, q((7, -29), (20, -29), (19, -23), (10, -22)), 'c0588a'); part(im, q((8, -40), (10, -48), (18, -49), (22, -43), (18, -37)), g); part(im, q((21, -45, 1), (29, -41, 1), (20, -40, 1)), 'c0a6ae')
        im.rect(x + (15 if d > 0 else -18) * k, y - 45 * k, 3 * k, 3 * k, GOLD); im.rect(x + (16 if d > 0 else -17) * k, y - 44 * k, max(1, k), max(1, k), INK)
    return o


def rain(im, f, y1=252, n=70, c='6f82a0', x0=0, x1=W, y0=0):
    """Дождь поверх заднего плана."""
    for i in range(n):
        x, y = x0 + (i * 97 + 31) % (x1 - x0 + 20) - 3 * f, y0 + (i * 61 + 17 + 27 * f) % max(1, y1 - y0)
        for j in range(8 + i % 4):
            u, v = x - j // 3, y + j
            if x0 <= u < x1 and y0 <= v < y1:
                im.set(u, v, c)


def ha(im, x, y, k, c='fce497', tilt=0):
    say(im, 'ХА', x, y, k, c, tilt=tilt)


def notes(im, x, y, k, c, f=0):
    y += (0, -2, -4, -2)[f % 4]
    part(im, [(x - 5 * k, y), (x, y - 4 * k), (x + 3 * k, y), (x - 1 * k, y + 4 * k)], c); stroke(im, [(x + 2 * k, y), (x + 2 * k, y - 18 * k), (x + 9 * k, y - 14 * k)], c, 2 * k, 2 * k)


def lamp(im, x, y, w=60, c=RED, glow=None, bottom=254, wide=170):
    """Подвесная лампа и конус света сплошной плоскостью; glow — цвет света."""
    if glow:
        P(im, [(x - w * .42, y + 20), (x + w * .42, y + 20), (x + wide, bottom), (x - wide, bottom)], glow)
    stroke(im, [(x, 0), (x, y - 4)], INK, 3); part(im, [(x - w * .2, y - 6, 1), (x + w * .2, y - 6, 1), (x + w * .5, y + 18, 1), (x - w * .5, y + 18, 1)], c[1]); P(im, [(x + w * .06, y - 6), (x + w * .2, y - 6), (x + w * .5, y + 18), (x + w * .2, y + 18)], c[2]); stroke(im, [(x - w * .17, y - 4), (x - w * .42, y + 15)], c[0], 3, 3); part(im, [(x - w * .4, y + 18), (x, y + 14), (x + w * .4, y + 18), (x, y + 24)], 'fce497')


def table(im, y=226, c=WOOD, edge=8, x0=0, x1=W):
    """Стол спереди: столешница от y вниз."""
    P(im, [(x0, y), (x1, y), (x1, H), (x0, H)], c[1]); im.rect(x0, y, x1 - x0, 3, c[0]); im.rect(x0, y + edge, x1 - x0, H - y - edge, c[2]); im.rect(x0, y + edge, x1 - x0, 2, c[4])
    for x in range(int(x0) + 60, int(x1), 97):
        im.rect(x, y + edge + 8, 34, 1, c[3])


def top(im, y=120, c=WOOD, wall=None):
    """Стол в перспективе: дальний край на y, доски к зрителю."""
    if wall:
        im.rect(0, 0, W, y, wall)
    im.rect(0, y, W, H - y, c[1]); im.rect(0, y, W, 3, c[0])
    s, v = 14, y + 12
    while v < H:
        im.rect(0, int(v), W, 2, c[2]); v += s; s *= 1.35
    for i in range(12):
        im.rect((i * 137) % 480, y + 8 + (i * 53) % (H - y - 10), 26 + i % 3 * 12, 1, c[0] if i % 3 else c[3])


def rail(im, y=236, posts=(20, 180, 340, 500)):
    """Перила крыльца, пол за ними."""
    for px in posts:
        P(im, [(px - 4, y + 10), (px + 4, y + 10), (px + 4, H), (px - 4, H)], '415069'); stroke(im, [(px - 2, y + 10), (px - 2, H)], '8797b0', 2)
    im.rect(0, y + 2, W, 12, '2f3749'); im.rect(0, y, W, 5, 'b9c4d4')


def porch(f, x=300, a=20, b=96, wet=True):
    """Двор с крыльца под дождём."""
    im = Img(W, H); yard(im, x)
    if a is not None:
        window(im, a, b, -60, 60)
    if wet:
        rain(im, f, 230, 60, x0=x)
    return im


def shots(d):
    return d


def run(SHOTS):
    """python файл.py out.png [экран]"""
    k = sys.argv[2] if len(sys.argv) > 2 else next(iter(SHOTS)); SHOTS[k](0).save(sys.argv[1])
