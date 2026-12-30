"""Все кадры кат-сцен обеда, вечера и концовок. Заготовки — lunch_kit.py, места — lunch_<место>.py и eve_<место>.py,
сценарии — docs/lunch-scenes.md и docs/evening-scenes.md.

Имя кадра — код из сценария через дефис: lunch-cutlet-1. Низ кадра (ниже строки ≈115) закрывает окно диалога.
Кадры, где видны руки героя, рисуются для каждого тона кожи: lunch-cutlet-2-s1 … -s4.

Кадр из tools/art/shots/<место>_<код>.py (512×300) заменяет прежний с тем же именем: lunch_fil_1.py → lunch-fil-1.
Файл со словарём SHOTS рисует всю сцену: lunch_borrow.py → lunch-borrow-1, lunch-borrow-2…
"""
import functools
import importlib
import inspect
import os

import eve_cafe
import eve_cinema
import eve_home
import lunch_canteen
import lunch_single
import lunch_smoke
import lunch_street
import lunch_wc

SKINS = '1234'
SHOTS = lunch_canteen.SHOTS + lunch_smoke.SHOTS + lunch_wc.SHOTS + lunch_street.SHOTS + lunch_single.SHOTS + eve_home.SHOTS + eve_cinema.SHOTS + eve_cafe.SHOTS


def new_shots(names):
    """(имя, функция, есть ли тон кожи) для файлов shots/: один кадр — draw(f) или draw(f, skin=1…4), вся сцена — словарь SHOTS.
    Есть параметр lady — рисуем ещё и кадр с героиней: <имя>-lady."""
    for n in sorted(names):
        m = importlib.import_module('shots.' + n)
        for key, draw in m.SHOTS.items() if hasattr(m, 'SHOTS') else [('', m.draw)]:
            args = inspect.signature(draw).parameters
            skinned = 'skin' in args
            for suf, d in [('', draw)] + ([('-lady', functools.partial(draw, lady=True))] if 'lady' in args else []):
                yield (n + ('-' + key if key else '')).replace('_', '-') + suf, (lambda f, s, d=d: d(f, skin=int(s))) if skinned else d, skinned


def replace_shots(shots, new):
    new = {s[0]: s for s in new}                          # в имени сцены бывает подчёркивание (valya_mock): имя кадра — из списка
    old = {s[0].replace('_', '-') + '-lady': s[0] + '-lady' for s in shots}
    out = [(s[0],) + tuple(new.pop(s[0].replace('_', '-'), s)[1:]) for s in shots]
    return out + [(old.get(n, n),) + tuple(s[1:]) for n, s in new.items()]


SHOTS = replace_shots(SHOTS, new_shots(f[:-3] for f in os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots'))
                                       if f.startswith(('lunch_', 'eve_', 'end_', 'way_')) and f.endswith('.py')))


def full(im, name):
    """Кадр непрозрачен целиком: дырку игра показала бы пустым фоном."""
    if any(k in name for k in ('-hero-', '-car-', '-ride-', '-crowd-')):  # верхние слои дороги на работу
        return im
    assert None not in im.px, 'прозрачные точки в кадре ' + name
    return im


def all_lunch(only=None, shots=None, skins=SKINS):
    """(имя, номер кадра 0–3, картинка). only — часть имени, чтобы рисовать не всё."""
    for name, fn, skinned in shots or SHOTS:
        if only and only not in name:
            continue
        for f in range(4):
            if skinned:
                for s in skins:
                    yield name + '-s' + s, f, full(fn(f, s), name)
            else:
                yield name, f, full(fn(f), name)
