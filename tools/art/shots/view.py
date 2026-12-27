"""Голова из chars/ в кат-сцене: те же контуры в другом масштабе. Увеличиваются точки кривых, а не пиксели.

View(im, npc_fil, x, y, k).draw() рисует портрет на кадре: (0, 0) портрета попадает в (x, y), масштаб k.
"""
import math

import planes


class View:
    def __init__(self, im, char, x, y, k):
        self.im, self.char, self.x, self.y, self.k = im, char, x, y, k

    def pt(self, p):
        return (self.x + p[0] * self.k, self.y + p[1] * self.k) + tuple(p[2:])

    def pts(self, pts):
        return [self.pt(p) for p in pts]

    def mask(self, pts):
        return planes.mask(self.im, self.pts(pts))

    # холст для портрета: мелкие детали — прямоугольниками нужного размера
    def rect(self, x, y, w, h, c):
        x0, y0 = (int(math.floor(v + .5)) for v in self.pt((x, y)))
        x1, y1 = (int(math.floor(v + .5)) for v in self.pt((x + w, y + h)))
        for j in range(max(0, y0), min(self.im.h, max(y1, y0 + 1))):
            for i in range(max(0, x0), min(self.im.w, max(x1, x0 + 1))):
                self.im.set(i, j, c)

    def set(self, x, y, c):
        self.rect(x, y, 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, 1, y1 - y0 + 1, c)

    def draw(self, **kw):
        m, old = self.char, {}
        new = {'Img': lambda w, h: self, 'mask': lambda im, pts: self.mask(pts),
               'plane': lambda im, pts, c, clip=None: planes.plane(self.im, self.pts(pts), c, clip),
               'stroke': lambda im, pts, c, w0=1, w1=None, clip=None: planes.stroke(self.im, self.pts(pts), c, w0 * self.k, (w0 if w1 is None else w1) * self.k, clip),
               'rows': self.rows}
        for n, fn in new.items():
            if hasattr(m, n):
                old[n] = getattr(m, n)
                setattr(m, n, fn)
        try:
            m.draw(**kw)
        finally:
            for n, fn in old.items():
                setattr(m, n, fn)

    def rows(self, im, x, y, art, key):
        for j, line in enumerate(art):
            for i, ch in enumerate(line):
                if ch != '.':
                    self.set(x + i, y + j, key[ch])
