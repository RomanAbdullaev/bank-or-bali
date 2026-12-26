"""Персонажи, нарисованные плоскостями (docs/art-characters.md): один файл — один человек, draw(talk, blink) → Img 128×128."""
import importlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def has(name):
    return name != 'sample_hand' and os.path.exists(os.path.join(HERE, name + '.py'))


def draw(name, talk=False, blink=False):
    return importlib.import_module('chars.' + name).draw(talk=bool(talk), blink=bool(blink))
