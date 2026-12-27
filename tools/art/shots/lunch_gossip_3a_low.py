"""«Сплетни Снежаночки», развязка «Узнать», низкая репутация: коробка с вещами и рука, которая её протягивает.

Что видит зритель: 1) её лицо; 2) большой палец через плечо; 3) тень за матовым стеклом — и табличку «РУКОВОДСТВО».
Планы: папка на столе — передний, она — средний, дверь — задний. Движется: тень и её рот.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pix import Img  # noqa: E402
from shots.snezh import H, W, office_door, whisper  # noqa: E402

def draw(f=0):
    im = Img(W, H)
    office_door(im, 'low', f)
    whisper(im, f, 'low')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'gossip.png')
