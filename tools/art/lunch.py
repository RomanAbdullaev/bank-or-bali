"""Все кадры кат-сцен обеда и вечера. Заготовки — lunch_kit.py, места — lunch_<место>.py и eve_<место>.py,
сценарии — docs/lunch-scenes.md и docs/evening-scenes.md.

Имя кадра — код из сценария через дефис: lunch-cutlet-1. Низ кадра (ниже строки ≈115) закрывает окно диалога.
Кадры, где видны руки героя, рисуются для каждого тона кожи: lunch-cutlet-2-s1 … -s4.
"""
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


def full(im, name):
    """Кадр непрозрачен целиком: дырку игра показала бы пустым фоном."""
    assert None not in im.px, 'прозрачные точки в кадре ' + name
    return im


def all_lunch(only=None, shots=None):
    """(имя, номер кадра 0–3, картинка). only — часть имени, чтобы рисовать не всё."""
    for name, fn, skinned in shots or SHOTS:
        if only and only not in name:
            continue
        for f in range(4):
            if skinned:
                for s in SKINS:
                    yield name + '-s' + s, f, full(fn(f, s), name)
            else:
                yield name, f, full(fn(f), name)
