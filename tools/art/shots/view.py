"""Голова из chars/ в кат-сцене: те же контуры в другом масштабе. Увеличиваются точки кривых, а не пиксели.

View(im, npc_fil, x, y, k).draw() рисует портрет на кадре: (0, 0) портрета попадает в (x, y), масштаб k.
Поза, чтобы кадр не повторял иконку диалога: tilt — наклон головы в градусах (плюс — вправо), плечи остаются на месте;
mirror — поворот в другую сторону. Выражение лица — mood у самого персонажа.
"""
import math

import planes


# ось шеи, подбородок, основание шеи — в координатах портрета
NECK = {'chair': (68, 90, 116), 'npc_snezh': (56, 94, 116), 'npc_lesha': (65, 92, 110), 'npc_kirill': (66, 92, 118),
        'npc_fil': (64, 95, 118), 'npc_tolik': (64, 90, 118), 'ilya': (60, 90, 112), 'npc_rimma': (65, 93, 112), 'valya': (68, 98, 118)}


class View:
    def __init__(self, im, char, x, y, k, tilt=0, mirror=False):
        self.im, self.char, self.x, self.y, self.k = im, char, x, y, k
        self.a, self.mirror = math.radians(tilt), mirror
        self.neck = NECK.get(char.__name__.split('.')[-1], (64, 92, 114))

    def turn(self, x, y):
        """Угол в точке портрета: голова целиком, к основанию шеи — ноль. Плечи по бокам шеи не едут."""
        cx, chin, base = self.neck
        w = max(0, min(1, (base - y) / (base - chin)))
        if self.char.__name__.endswith(('lesha', 'tolik')) and y > chin - 28:      # плечи у самых ушей
            w *= max(0, min(1, (54 - abs(x - cx)) / 14))
        return self.a * w * w * (3 - 2 * w)

    def pt(self, p):
        x, y = p[0], p[1]
        if self.mirror:
            x = 128 - x
        if self.a:
            a = self.turn(p[0], y); cx = 128 - self.neck[0] if self.mirror else self.neck[0]; cy = self.neck[2]
            u, v = x - cx, y - cy
            x, y = cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)
        return (self.x + x * self.k, self.y + y * self.k) + tuple(p[2:])

    def pts(self, pts):
        return [self.pt(p) for p in pts]

    def mask(self, pts):
        return planes.mask(self.im, self.pts(pts))

    # холст для портрета: мелкие детали — прямоугольниками нужного размера
    def rect(self, x, y, w, h, c):
        if self.a or self.mirror:
            return self.slab(x, y, w, h, c)
        x0, y0 = (int(math.floor(v + .5)) for v in self.pt((x, y)))
        x1, y1 = (int(math.floor(v + .5)) for v in self.pt((x + w, y + h)))
        for j in range(max(0, y0), min(self.im.h, max(y1, y0 + 1))):
            for i in range(max(0, x0), min(self.im.w, max(x1, x0 + 1))):
                self.im.set(i, j, c)

    def slab(self, x, y, w, h, c):
        """Прямоугольник в наклонённой голове: каждый пиксель кадра — через обратный поворот, без дыр."""
        a = self.turn(x + w / 2, y + h / 2); s = -1 if self.mirror else 1
        q = [self.pt((x + i * w, y + j * h)) for i in (0, 1) for j in (0, 1)]
        ox, oy = self.pt((x + w / 2, y + h / 2)); ca, sa = math.cos(a), math.sin(a); n = 0
        for j in range(max(0, int(min(p[1] for p in q)) - 1), min(self.im.h, int(max(p[1] for p in q)) + 2)):
            for i in range(max(0, int(min(p[0] for p in q)) - 1), min(self.im.w, int(max(p[0] for p in q)) + 2)):
                u, v = (i + .5 - ox) / self.k, (j + .5 - oy) / self.k
                if -w / 2 - .01 <= s * (u * ca + v * sa) <= w / 2 + .01 and -h / 2 - .01 <= v * ca - u * sa <= h / 2 + .01:
                    self.im.set(i, j, c); n += 1
        if not n and 0 <= int(ox) < self.im.w and 0 <= int(oy) < self.im.h:
            self.im.set(int(ox), int(oy), c)

    def set(self, x, y, c):
        self.rect(x, y, 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, 1, y1 - y0 + 1, c)

    def draw(self, **kw):
        mods, old = (self.char,) + tuple(getattr(self.char, 'USES', ())), []
        new = {'Img': lambda w, h: self, 'mask': lambda im, pts: self.mask(pts),
               'plane': lambda im, pts, c, clip=None: planes.plane(self.im, self.pts(pts), c, clip),
               'stroke': lambda im, pts, c, w0=1, w1=None, clip=None: planes.stroke(self.im, self.pts(pts), c, w0 * self.k, (w0 if w1 is None else w1) * self.k, clip),
               'rows': self.rows}
        for m in mods:
            for n, fn in new.items():
                if hasattr(m, n):
                    old.append((m, n, getattr(m, n)))
                    setattr(m, n, fn)
        try:
            self.char.draw(**kw)
        finally:
            for m, n, fn in old:
                setattr(m, n, fn)

    def rows(self, im, x, y, art, key):
        for j, line in enumerate(art):
            for i, ch in enumerate(line):
                if ch != '.':
                    self.set(x + i, y + j, key[ch])
