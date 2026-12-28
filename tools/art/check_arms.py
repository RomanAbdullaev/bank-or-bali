"""Проверка плеч в кат-сценах: рукав должен начинаться в плече портрета, и рук должно быть две.

    python tools/art/check_arms.py [часть имени сцены] [доля/всего]

Для каждого человека (kit.Man) сравнивает начало каждой руки с суставом arms.joint. Печатает только брак:
ДАЛЕКО — рукав растёт из груди, край плеча торчит отдельно; НЕТ РУКИ — плечо обрезано, руки с этой стороны нет.
Масштаб мельче 0.8 не проверяется. Если рука нарочно закрыта предметом, это видно глазами на снимке.
"""
import glob
import importlib
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import shots.arms as A  # noqa: E402
import shots.kit as K  # noqa: E402

FAR = 13                                                    # пикселей портрета
men, arms = [], []
_init, _limb, _arm = K.Man.__init__, A.limb2, A.arm_


def init(self, *a, **k):
    _init(self, *a, **k); men.append(self)


def limb(im, s, *a, **k):
    arms.append(s); return _limb(im, s, *a, **k)


def arm(m, s, *a, **k):
    arms.append(A.joint(m, s)); return _arm(m, s, *a, **k)


K.Man.__init__, A.limb2, A.arm_ = init, limb, arm


def check(name, key, fn):
    men.clear(); arms.clear(); fn(0); r = []
    for m in men:
        if m.k < .8:
            continue
        n = m.char.__name__.split('.')[-1]; J = {s: A.joint(m, s) for s in (-1, 1)}
        for s in (-1, 1):
            mine = [a for a in arms if m.x - 12 * m.k < a[0] < m.x + 140 * m.k and (a[0] - m.x - 64 * m.k) * s > 0 and m.y + 95 * m.k < a[1] < m.y + 150 * m.k]
            if not mine:
                r.append((99, f'{name}:{key} {n} НЕТ РУКИ {"слева" if s < 0 else "справа"}')); continue
            d = min(math.dist(a, J[s]) / m.k for a in mine)
            if d > FAR:
                r.append((d, f'{name}:{key} {n} ДАЛЕКО {"слева" if s < 0 else "справа"} {d:.0f}'))
    return r


if __name__ == '__main__':
    part = sys.argv[1] if len(sys.argv) > 1 else ''; i, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else '0/1').split('/')); out = []
    fs = [f for f in sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots', '*.py'))) if f.startswith(('end_', 'eve_', 'lunch_')) and part in f]
    for f in fs[i::n]:
        for key, fn in getattr(importlib.import_module('shots.' + f), 'SHOTS', {}).items():
            out += check(f, key, fn)
    print('\n'.join(t for _, t in sorted(out)))
