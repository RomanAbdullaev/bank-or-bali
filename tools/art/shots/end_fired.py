"""Концовка «Увольнение»."""
from shots.ends import *  # noqa: F401, F403
from shots.smoke import cap
from chars import palych_v, npc_tolik, npc_friend, npc_friend2


def s1(f=0, skin=1):
    im = new(); office(im); win(im, 20, 22, 116, 128, f); chef(im, 408, 30, 82, 54); say(im, 'НОРМА', 449, 38, 3, '9e1e26', True); stroke(im, [(416, 60), (436, 66), (456, 62), (482, 78)], '9e1e26', 4, 3)
    m = Man(im, palych_v, 164, 4, 1.42, BLACK, tilt=-3).draw(talk=f in (1, 2), blink=f == 3); table(im, 214); m.arm(-1, (150, 262), (196, 238), 'flat', 2); d = (0, 3, 5, 2)[f]; m.arm(1, (392, 238), (338, 210 - d), 'cup', 172, -1)
    badge_(im, 428, 178, .62, -10); reach(im, (548, 300), (468, 200), 1.42, SKINS[int(skin)], 'grip', deg=206, up=-1); return im


def s2(f=0):
    im = new(); office(im); top(im, 128); part(im, oval(256, 246, 178, 24), '3a1a16'); things(im, 256, 252, 1.22, f); P(im, [(420, 190), (486, 186), (490, 238), (424, 242)], CREAM); stroke(im, [(430, 204), (476, 201)], 'c0a6ae', 3); stroke(im, [(430, 216), (470, 214)], 'c0a6ae', 3); stroke(im, [(440, 232), (456, 224), (478, 230)], '263b84', 3, 2); glint(im, 262, 142, (0, 6, 10, 5)[f], 'ffffff'); return im


def s3(f=0, skin=1):
    im = new('415069'); P(im, [(20, 0), (250, 0), (250, 230), (20, 230)], '222838'); city(im, 30, 0, 240, 220, f, True, seed=3); rain(im, f, 220, 40, 'b9c4d4', 30, 240); im.rect(131, 0, 8, 226, STEEL[2]); im.rect(0, 226, W, 74, '2f3749'); im.rect(0, 226, W, 4, '5b6d89')
    m = Man(im, npc_tolik, 286, 6, 1.4, BLACK, tilt=4).draw(talk=f in (1, 2)); cap(im, m.x, m.y, m.k, m.tilt); m.arm(-1, (268, 208), (262, 128), 'flat', -90 + (0, 12, 0, -12)[f]); m.arm(1, (486, 252), (424, 262), None)
    back(im, 116, 62, 1.24, SKINS[int(skin)]); return im


def warm(f=0, skin=1):
    im = new('222838'); P(im, [(0, 0), (190, 0), (190, 230), (0, 230)], '2f3749'); P(im, [(24, 34), (160, 34), (160, 230), (24, 230)], 'fce497'); im.rect(90, 34, 5, 196, 'cd8d59'); city(im, 190, 0, W, 180, f, True, seed=9); im.rect(0, 226, W, 74, '415069'); rain(im, f, 226, 50, '8797b0', 190)
    a = Man(im, npc_friend, 180, 26, 1.24, BLUE, tilt=5).draw(mood='laugh' if f % 2 else None); b = Man(im, npc_friend2, 356, 34, 1.2, ('81b7e2', '3d9a9a', '456fa6', '263b84'), tilt=-5).draw(mood='laugh', blink=False)
    back(im, 92, 58, 1.24, SKINS[int(skin)]); b.arm(-1, (354, 240), (318, 262), None); things(im, 330, 292, .72, f); a.arm(1, (350, 214), (386, 244), 'grip', 110, -1); a.arm(-1, (184, 214), (166, 176), 'flat', 200); return im


def sad(f=0, skin=1):
    im = new('222838'); city(im, 0, 0, W, 170, f, True, seed=12); im.rect(0, 170, W, 130, '2f3749'); im.rect(0, 170, W, 4, '5b6d89'); part(im, oval(300, 262, 190, 26), '222838')
    for x in (20, 104):
        P(im, [(x, 132), (x + 76, 132), (x + 70, 238), (x + 6, 238)], '5e6c37'); P(im, [(x + 54, 132), (x + 76, 132), (x + 70, 238), (x + 52, 238)], '3c4a31'); im.rect(x - 4, 122, 84, 12, '919445')
        for i in (16, 34):
            im.rect(x + i, 144, 4, 82, '3c4a31')
    im.rect(456, 40, 6, 220, STEEL[2]); P(im, [(430, 26), (490, 26), (490, 72), (430, 72)], '456fa6'); say(im, 'А', 460, 36, 5, 'ffffff', True); back(im, 292, 42, 1.3, SKINS[int(skin)]); things(im, 398, 272, .62, f, True); rain(im, f, 260, 150, 'b9c4d4'); return im


SHOTS = {'1': s1, '2': s2, '3': s3, 'warm': warm, 'sad': sad}
