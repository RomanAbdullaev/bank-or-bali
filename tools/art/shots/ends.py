"""Общее для концовок: коробка с вещами, кабинет, бейдж, пальмовый берег, купюры в воздухе."""
from shots.cafe import *  # noqa: F401, F403
from shots.common import note
from shots.lunch_pavlych import palm
from shots.lunch_phone import clock, heart
from shots.street import bank, bench

GLYPHS.update({'L': '#..|#..|#..|#..|###', 'Z': '###|..#|.#.|#..|###', 'R': '###|#.#|##.|#.#|#.#', 'N': '#..#|##.#|#.##|#..#|#..#', 'A': '###|#.#|###|#.#|#.#', 'C': '###|#..|#..|#..|###'})


def office(im, f=0, wet=True, day=True):
    """Кабинет: стены в панелях, окно справа."""
    im.rect(0, 0, W, 220, '94432e' if day else '3a1a16')
    for x in range(0, W, 64):
        im.rect(x, 0, 3, 220, '80432e' if day else '2a191c')
    im.rect(0, 150, W, 5, 'b86640' if day else '402b2f')


def things(im, x, y, k=1.0, f=0, wet=False):
    """Коробка с вещами: (x, y) — середина низа. Внутри кружка, кактус и банка с одной монеткой."""
    mug(im, x - 48 * k, y - 66 * k, 1.25 * k); cactus(im, x + 52 * k, y - 58 * k, .82 * k); jar(im, x + 2 * k, y - 58 * k, .98 * k, .06)
    c = ('cd8d59', 'ae6942', '80432e') if not wet else ('ae6942', '94432e', '6c2418'); part(im, [(x - 88 * k, y - 76 * k, 1), (x + 88 * k, y - 76 * k, 1), (x + 80 * k, y, 1), (x - 80 * k, y, 1)], c[0]); P(im, [(x + 44 * k, y - 76 * k), (x + 88 * k, y - 76 * k), (x + 80 * k, y), (x + 48 * k, y)], c[1]); im.rect(x - 14 * k, y - 76 * k, 28 * k, 76 * k, c[1]); im.rect(x - 88 * k, y - 78 * k, 176 * k, 5 * k, c[2])


def badge_(im, x, y, k=1.0, deg=0):
    q = rot(x, y, deg, k); stroke(im, q((-20, -36), (-46, -72), (30, -84), (20, -36)), '456fa6', 5 * k); P(im, q((-52, -32), (56, -32), (56, 38), (-52, 38)), INK); P(im, q((-55, -36), (52, -36), (52, 33), (-55, 33)), 'ffffff'); P(im, q((-55, -36), (52, -36), (52, -18), (-55, -18)), '5e6c37')
    P(im, q((-47, -11), (-17, -11), (-17, 25), (-47, 25)), 'b9d9f0'); part(im, q((-40, 25, 1), (-39, 12), (-25, 12), (-24, 25, 1)), HERO[1]); part(im, q((-38, 6), (-38, -4), (-32, -8), (-26, -4), (-26, 6), (-32, 12)), '402b2f')
    for i, w in enumerate((44, 32, 38)):
        stroke(im, q((-8, -4 + i * 11), (-8 + w, -4 + i * 11)), 'c0a6ae', 4 * k, 4 * k)


def shore(im, f=0, dusk=False, y=150):
    """Берег во весь кадр."""
    if dusk:
        for i, c in enumerate(('6f55b8', 'c03a5b', 'e3775c', 'debd52')):
            im.rect(0, i * y // 4, W, y // 4 + 1, c)
        part(im, oval(256, y - 8, 54, 54), 'fce497'); im.rect(0, y, W, 74, '263b84')
        for i in range(8):
            w = 60 - i * 5 + (0, 6, 2, 8)[(f + i) % 4]; im.rect(256 - w, y + 4 + i * 8, w * 2, 3, 'e3775c' if i % 2 else 'fce497')
        P(im, [(0, y + 66), (512, y + 78), (512, 300), (0, 300)], '6a4d58'); return
    im.rect(0, 0, W, y, '81b7e2'); im.rect(0, 0, W, 50, '6ea6d8'); part(im, oval(420, 48, 30, 30), 'fce497')
    for a, b, r in ((90, 46, 15), (250, 30, 12)):
        puff(im, a + f * 2, b, r, ('ffffff', 'ffffff', 'b9d9f0'))
    im.rect(0, y, W, 76, '3d9a9a'); im.rect(0, y, W, 5, '263b84')
    for i in range(9):
        x = (i * 71 + f * 7) % 540 - 20; im.rect(max(0, x), y + 14 + i * 17 % 50, 34, 2, '8fe3a0')
    P(im, [(0, y + 62), (512, y + 76), (512, 300), (0, 300)], 'fce497'); stroke(im, [(0, y + 62), (130, y + 68 + (0, 3, 5, 3)[f]), (300, y + 68), (512, y + 76)], 'ffffff', 6, 5)


def bill(im, x, y, a, k=1.0):
    q = rot(x, y, a, k); note(im, q((-22, -11), (22, -11), (22, 11), (-22, 11)))


def kettle(im, y=214):
    """Кухня друзей: плитка, полка, лампа."""
    im.rect(0, 0, W, y, 'cd8d59')
    for v in range(96, y, 22):
        im.rect(0, v, W, 2, 'ae6942')
        for x in range(v % 44, W, 44):
            im.rect(x, v, 2, 22, 'ae6942')
    im.rect(0, 92, W, 5, '80432e')


def confetti(im, f, n=60, y1=250, seed=5):
    r = random.Random(seed); C = ('c03a5b', '81b7e2', 'debd52', '8fe3a0', '9b7bff', 'ffffff')
    for i in range(n):
        x, y = r.randrange(W), (r.randrange(y1) + f * 11) % y1; q = rot(x, y, i * 37 + f * 30); P(im, q((-4, -2), (4, -2), (4, 2), (-4, 2)), C[i % 6])
