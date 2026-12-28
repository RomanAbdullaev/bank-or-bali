"""Тихий обед: пальма вилкой на пюре; один у перил, дождь стих; бутерброд под дверью."""
from shots.food import *  # noqa: F401, F403
from shots.arms import *  # noqa: F401, F403
from shots import wc


def canteen(f=0):
    im = new(); top(im, 0); compote(im, 48, 126, 1.35, f); dish(im, 256, 124, 154, .74); o = mash(im, 214, 116, 76, 62)
    stroke(im, [(210, 164), (204, 132), (216, 100)], 'cd8d59', 7, 5, o)
    for p in ([(216, 100), (196, 80), (172, 88)], [(216, 100), (188, 100), (170, 118)], [(216, 100), (212, 74), (196, 66)], [(216, 100), (234, 74), (252, 74)], [(216, 100), (244, 94), (264, 108)], [(216, 100), (236, 112), (246, 130)]):
        stroke(im, p, 'cd8d59', 5, 3, o)
    patty(im, 326, 148, 56, 36); steam(im, 320, 110, f, 70, 'c0a6ae', 3, 5); forkv(im, 452, 30, 214, 4)
    return im


def smoke(f=0, skin=1, lady=False):
    im = porch(f, 230, 14, 70, False); sk = SKINS[int(skin)]
    part(im, oval(402, 46, 30, 30), 'fce497'); part(im, oval(396, 42, 20, 20), 'ffecdb')
    P(im, [(340, 58), (512, 50), (512, 72), (360, 76)], '415069')
    hero_back(im, 300, 40, 1.32, sk, lady, f); rail(im, 226)
    for i, x in enumerate((60, 150, 410, 470)):
        y = 242 + (f * 9 + i * 17) % 34; part(im, [(x, y - 6), (x + 3, y + 1), (x, y + 5), (x - 3, y + 1)], '81b7e2')
    for s in (-1, 1):
        k = 1.25; w = (300 + 118 * s, 222); sleeve_(im, (300 + 62 * s, 192), (300 + 90 * s, 254), w, k, HERO, CUFF); rest(im, place(*w, 2 if s > 0 else 178, k, -s), sk, k)
    return im


def toilet(f=0):
    im = new(); wc.tiles(im, 0, 180); wc.floor(im, 174)
    for x in (-46, 398):
        wc.door(im, x, 6, 160, 148)
    wc.door(im, 150, 6, 212, 148, busy=True, sign='ЗАНЯТО'); im.rect(150, 154, 212, 26, '222838')
    for x in (196, 276):
        wc.boot(im, x, 206, 1.15, 1, leg=HERO, top=48)
    im.rect(145, 148, 222, 8, STEEL[2])
    part(im, [(370, 214), (396, 196), (456, 200), (478, 218), (440, 234), (390, 232)], STEEL[1]); part(im, [(376, 214), (398, 200), (430, 202), (410, 222)], STEEL[0]); part(im, [(392, 212), (416, 196), (456, 206), (436, 222)], 'cd8d59'); stroke(im, [(394, 212), (436, 221), (456, 206)], '919445', 5); stroke(im, [(394, 216), (436, 226), (456, 211)], 'c03a5b', 4); part(im, [(394, 208), (416, 192), (456, 202), (436, 216)], 'fce497')
    i = f * 5; part(im, oval(350 - i, 226, 3, 2, 6), 'cd8d59')
    return im


SHOTS = {'canteen': canteen, 'smoke': smoke, 'wc': toilet}
