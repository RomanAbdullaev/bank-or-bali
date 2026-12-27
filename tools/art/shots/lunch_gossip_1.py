"""«Сплетни Снежаночки», экран 1: отдельный столик, маникюр вместо обеда.

Что видит зритель: 1) начёс выше плаката; 2) пилка и красные ногти; 3) «СЕКРЕТНО» под чашкой и два подслушивающих сзади.
Через секунду она скажет «садись» — и сзади перестанут жевать. Планы: столик — передний, она — средний, Кирилл с Лёшей — задний.
Точка схода (150, 116) — у соседнего стола. Движется: пилка ходит, летит пыль.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from chars import npc_kirill, npc_lesha  # noqa: E402
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from shots.canteen import hall, poster, table  # noqa: E402
from shots.common import lay, layer, part  # noqa: E402
from shots.snezh import P2, cuff, cup, grip, lacquer, limb, nailfile, phone, secret, spread, woman  # noqa: E402

W, H = 512, 300


def draw(f=0):
    im = Img(W, H)
    hall(im, 150, 116, 84, 66, 222, 158)
    poster(im, 420, 20, .56)
    # подслушивают: стол накренился в её сторону вместе с ними
    lay(im, layer(npc_lesha, 88, 72, .66, tilt=9, grin=True, props=False)); lay(im, layer(npc_kirill, 18, 62, .74, tilt=7, mood='smirk'))
    table(im, -30, 184, 166, 12, 50); part(im, [(96, 160), (112, 155), (132, 156), (142, 161), (126, 165), (106, 165)], 'eee2e6')
    # она
    woman(im, 226, 2, 1.36, bottom=236, tilt=-8, blink=f != 3)
    # столик со скатертью
    part(im, [(176, 212), (230, 202), (330, 199), (430, 204), (474, 216), (486, 300, 1), (160, 300, 1)], 'eee2e6')
    c = part(im, [(176, 212), (230, 202), (330, 199), (430, 204), (474, 216), (468, 244), (400, 256), (300, 259), (210, 254), (172, 240)], 'ffecdb'); part(im, [(420, 204), (474, 216), (468, 244), (400, 256), (300, 259), (380, 246), (430, 228)], 'd6c0c7', c)
    for x in range(184, 480, 34):
        stroke(im, [(x, 258), (x - 3 + (x - 330) // 20, 300)], 'c0a6ae', 4, 2)
    # рука, которой достаётся маникюр
    part(im, [(238, 192), (264, 194), (264, 210), (238, 212)], P2); part(im, [(376, 192), (404, 194), (408, 212), (376, 212)], P2)
    limb(im, (250, 170), (226, 224), (266, 218), 1.36); spread(im, 266, 216, 1.2, 4); cuff(im, (266, 217), 4, 1.36)
    # рука с пилкой
    d = (0, 5, 0, -5)[f]
    limb(im, (378, 168), (416, 222), (372 + d, 222), 1.36)
    grip(im, 370 + d, 220, 1.2, -34, tool=lambda q: nailfile(im, (362 + d, 172), (290 + d, 148), 8)); cuff(im, (371 + d, 221), -34, 1.36)
    for i in range(5):
        x, y = 282 + (i * 11) % 24, 152 + (i * 13 + f * 9) % 36; im.rect(x, y, 2, 2, 'ffffff')
    secret(im, [(188, 226), (290, 222), (300, 248), (184, 252)], 2); cup(im, 206, 232, .85)
    lacquer(im, 328, 246, .95); phone(im, 412, 234, 1.05)
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'gossip.png')
