"""«Приложение упало»: телефон как блюдце; «Ошибка 8»; две головы над экраном; бабушка первая в очереди."""
from shots.street import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots.common import note
from shots.lunch_paper import bank as hall
from chars import granny, npc_bum, npc_zaven


def s1(f=0):
    im = new(); bank(im, f, 170, False); P(im, [(330, 14), (496, 14), (496, 160), (330, 160)], INK); P(im, [(334, 18), (492, 18), (492, 156), (334, 156)], '5e6c37'); say(im, 'БАНК', 413, 28, 5, 'ffffff', True); say(im, 'В КАРМАНЕ!', 413, 60, 3, 'fce497', True); phone(im, 413, 116, 38, 66, 0, '8fe3a0'); shake(im, 413, 114, .5); rain(im, f, 200, 40)
    m = Man(im, granny, 96, 4, 1.42, RED, tilt=5).draw(props=False, talk=f in (1, 2)); 
    k = 1.35; Q = []
    for s in (-1, 1):                                      # телефон на двух ладонях, как блюдце
        w = (195 + 92 * s, 224); sleeve_(im, (187 + 56 * s, 182), (195 + 112 * s, 268), w, k, RED); q = place(*w, 192 if s > 0 else -12, k, s); edge_back(im, q, m.sk, k); Q.append(q)
    part(im, [(134, 214), (156, 202), (234, 202), (256, 214), (234, 226), (156, 226)], INK); part(im, [(142, 213), (160, 205), (230, 205), (248, 213), (230, 221), (160, 221)], '81b7e2')
    for q in Q:
        edge_thumb(im, q, m.sk, k)
    return im


def s2(f=0):
    im = new('2f3749'); k = 1.5; Q = []
    for s in (-1, 1):
        w = (256 + 196 * s, 196); sleeve_(im, (256 + 330 * s, 400), (256 + 262 * s, 292), w, k, RED); q = place(*w, 208 if s > 0 else -28, k, s); edge_back(im, q, SKINS[1], k); Q.append(q)
    P(im, [(92, 0), (420, 0), (420, 300), (92, 300)], INK); im.rect(95, 0, 4, 300, '6a4d58'); P(im, [(106, 0), (406, 0), (406, 300), (106, 300)], 'ffffff'); im.rect(106, 0, 300, 84, '3c4a31'); d = (0, 2, 0, 0)[f]; shake(im, 256, 42 + d, 2.1, True)
    for a, b in (((250, 16), (246, 4)), ((258, 14), (260, 2)), ((266, 18), (274, 6))):
        stroke(im, [a, b], 'fce497', 4, 2)
    say(im, 'ОШИБКА', 256, 104, 9, '9e1e26', True); say(im, '8', 256, 164, 13, '9e1e26' if f != 3 else 'c03a5b', True)
    for q in Q:
        edge_thumb(im, q, SKINS[1], k)
    return im


def s3a(f=0, skin=1, lady=False):
    im = new('161a26'); sk = SKINS[int(skin)]
    for r, c in ((230, '222838'), (164, '2f3749'), (110, '3c4a31')):
        part(im, oval(270, 170, r * 1.15, r * .8), c)
    m = Man(im, granny, 8, 4, 1.44, RED, tilt=9).draw(props=False, talk=f in (1, 2)).hang('l'); hero_back(im, 430, 44, 1.3, sk, lady, f)
    k = 1.3; h = (356, 218); sleeve_(im, (376, 192), (392, 268), h, k, HERO, CUFF); edge_back(im, place(*h, 196, k, 1), sk, k)
    d = (0, 3, 6, 3)[f]; g = (174 + d, 134); sleeve_(im, (156, 188), (208, 254), g, 1.36, RED)
    at = phone(im, 282, 176, 88, 136, 0, 'ffffff'); P(im, [at(0, 0), at(1, 0), at(1, .36), at(0, .36)], '3c4a31'); a = at(.5, .18); shake(im, a[0], a[1], 1.0); glint(im, 304, 134, (0, 6, 10, 5)[f])
    for v, u in ((.5, .8), (.62, .9), (.74, .6)):
        P(im, [at(.1, v), at(u, v), at(u, v + .05), at(.1, v + .05)], 'c0a6ae')
    a = at(.5, .88); P(im, [(a[0] - 22, a[1] - 6), (a[0] + 22, a[1] - 6), (a[0] + 22, a[1] + 6), (a[0] - 22, a[1] + 6)], '919445')
    edge_thumb(im, place(*h, 196, k, 1), sk, k); edge_(im, place(*g, -58, 1.3, -1), m.sk, 1.3, lambda: note(im, [(176 + d, 66), (250 + d, 56), (255 + d, 94), (181 + d, 104)]))
    return im


def s3b(f=0):
    im = new(); hall(im)
    for c, x, y, k, cl, sk, kw in ((npc_bum, 410, 64, .9, BROWN, 1, {'mood': 'side'}), (npc_zaven, 300, 52, 1.0, WHITE, 2, {'blink': f == 2})):
        Man(im, c, x, y, k, cl, sk, tilt=5).draw(**kw).hang('lr')
    P(im, [(0, 0), (52, 0), (52, 300), (0, 300)], '80432e'); im.rect(48, 0, 5, 300, 'b86640')
    m = Man(im, granny, 82, 6, 1.46, RED, tilt=(-4, -4, -6, -4)[f]).draw(props=False, mood='angry', talk=f in (1, 2))
    # руки скрещены: правая поверх левой
    k = 1.36; w = (192, 236); sleeve_(im, (118, 190), (90, 246), w, k, RED); w = (176, 218); sleeve_(im, (232, 190), (268, 240), w, k, RED); rest(im, place(*w, 172, k, 1), m.sk, k); im.rect(0, 244, W, 4, 'b86640'); im.rect(0, 248, W, 52, '80432e'); return im


SHOTS = {'1': s1, '2': s2, '3a': s3a, '3b': s3b}
