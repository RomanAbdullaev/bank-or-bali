"""Персонажи, нарисованные плоскостями (docs/art-characters.md): один файл — один человек, draw(talk, blink) → Img 128×128."""
import importlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def has(name):
    return name != 'sample_hand' and os.path.exists(os.path.join(HERE, name + '.py'))


def draw(name, talk=False, blink=False, mood=None):
    """mood — 'smile' или 'scowl', только у лиц героя (m00–m23, f00–f23)."""
    extra = {'mood': mood} if mood else {}
    return importlib.import_module('chars.' + name).draw(talk=bool(talk), blink=bool(blink), **extra)


def small_eyes(name, small, top):
    """Глаза на копии 40×48: при уменьшении в 2,5 раза они пропадают, поэтому ставятся точками. top — верхняя строка выреза."""
    for x0, x1, y, pupil, c in getattr(importlib.import_module('chars.' + name), 'EYES', ()):
        a, b, p, row = (round((v - 14) / 2.5) for v in (x0, x1, pupil, y - top + 14))
        for x in range(a, b + 1):
            small.set(x, row - 1, '94432e')
            small.set(x, row, 'ffe5ce')
        small.set(p, row, c)
        small.set(p + (1 if x1 - x0 > 9 else 0), row, c)
