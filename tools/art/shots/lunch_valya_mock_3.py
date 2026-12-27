"""«Рецензия на выступление», развязка: взгляд героя упёрся в котлету. За ней вся столовая не слышала — плечи трясутся.

Что видит зритель: 1) котлета во весь экран; 2) лица не в резкости, красные от смеха; 3) компот, которого герой не брал, с красной звездой на бумажке.
Движутся плечи и пар.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pix import Img  # noqa: E402
from planes import stroke  # noqa: E402
from chars import npc_kirill, npc_lesha, npc_snezh, npc_tolik  # noqa: E402
from shots.common import cutlet, glint, lay, layer, part, star, tint  # noqa: E402
from shots.cutlets import H, W, plate  # noqa: E402

FAR = ('3a1a16', '5b1018', '6c2418', '80432e', '94432e', 'b86640', 'cd8d59')


def draw(f=0):
    f = int(f) % 4
    im = Img(W, H, '3a1a16')
    part(im, [(0, 96, 1), (512, 96, 1), (512, 180, 1), (0, 180, 1)], '2a191c'); stroke(im, [(0, 96), (512, 96)], '6c2418', 4)
    for i, (c, x, y, k, kw) in enumerate(((npc_snezh, 98, -16, 1.05, dict(props=False, mood='sweet', tilt=8)), (npc_kirill, 238, 2, 1.0, dict(props=False, mood='smirk', tilt=9)),
                                          (npc_tolik, -44, -8, 1.4, dict(talk=True, tilt=8)), (npc_lesha, 356, -6, 1.4, dict(props=False, grin=True, tilt=-8)))):
        lay(im, tint(layer(c, x, y + (0, 4, 0, 4)[(f + i) % 4], k, **kw), FAR))
    part(im, [(0, 158, 1), (512, 158, 1), (512, 300, 1), (0, 300, 1)], 'ae6942'); im.rect(0, 157, 512, 4, 'debd52')
    for a, b in ((70, -60), (190, 130), (330, 390), (440, 580)):
        stroke(im, [(a, 160), (b, 300)], '94432e', 2)
    plate(im, 214, 214, 204, '80432e'); c = [(math.cos(i * math.pi / 24), math.sin(i * math.pi / 24)) for i in range(49)]
    part(im, [(214 + 153 * a, 216 + 41 * b) for a, b in c[:-1]], 'eee2e6'); stroke(im, [(214 + 152 * a, 216 + 40 * b) for a, b in c], 'c0a6ae', 2)
    for i, x in enumerate((150, 206, 262)):
        d = (5, 8, -5, -8)[(f + i) % 4]; stroke(im, [(x, 106), (x + d, 86), (x - d, 64), (x + d, 44)], 'eee2e6', 5, 1)
    o = cutlet(im, 210, 168, 4.4, False)
    for i, (x, y, r, a) in enumerate(((150, 134, 7, 'e3775c'), (206, 122, 8, 'e3775c'), (182, 146, 4, 'cd8d59'), (244, 128, 4, 'cd8d59'), (258, 158, 8, '6c2418'), (190, 182, 7, '6c2418'), (292, 172, 7, 'b86640'), (136, 192, 7, '5b1018'), (232, 202, 8, '5b1018'),
                                      (118, 164, 4, '6c2418'), (222, 162, 4, '6c2418'), (286, 144, 4, '6c2418'), (312, 186, 5, '5b1018'), (164, 212, 5, '5b1018'), (244, 184, 4, 'b86640'), (108, 182, 3, 'b86640'))):
        part(im, [(x - r, y + 1), (x - r * .4, y - r * .5), (x + r * .7, y - r * .4), (x + r, y + r * .3), (x + r * .2, y + r * .6)], a, o)
    glint(im, 128, 122, (4, 8, 11, 7)[f], 'ffecdb')
    # чужой компот
    g = part(im, [(416, 122, 1), (488, 122, 1), (480, 236, 1), (424, 236, 1)], '9e1e26'); part(im, [(416, 122, 1), (488, 122, 1), (487, 140, 1), (417, 140, 1)], 'd6c0c7', g); part(im, [(468, 140, 1), (487, 140, 1), (480, 236, 1), (464, 236, 1)], '5b1018', g)
    stroke(im, [(426, 146), (431, 230)], 'e3775c', 4, 4, g); stroke(im, [(417, 141), (487, 141)], 'e3775c', 3, 3, g); im.rect(415, 120, 75, 4, 'ffffff')
    part(im, [(440, 214), (450, 208), (462, 212), (460, 222), (446, 224)], '2a191c', g)
    part(im, [(434, 158, 1), (474, 154, 1), (478, 196, 1), (438, 200, 1)], 'ffecdb'); star(im, 456, 178, 15, 'c03a5b')
    return im


if __name__ == '__main__':
    draw(0).save(sys.argv[1] if len(sys.argv) > 1 else 'valya_mock.png')
