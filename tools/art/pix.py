"""Мини-растр без зависимостей: рисование пиксель-арта и запись PNG (RGBA). Только стандартная библиотека."""
import math
import struct
import zlib

# Палитра игры: 32 цвета (docs/art/palette.hex). Имена — для кода рисования.
PAL = {
    'ink': '0b0b12', 'night': '161a26', 'slate1': '222838', 'slate2': '2f3749', 'slate3': '415069', 'slate4': '5b6d89', 'mist': '8797b0', 'fog': 'b9c4d4',
    'woodd': '3a2622', 'wood': '5a3a2c', 'woodl': '7d5238', 'brass': 'b07c3c', 'gold': 'd9a84e', 'lamp': 'f4d68a', 'papers': 'c9b593', 'paper': 'ebe0c8', 'white': 'f7f3ea',
    'skin1': 'f1c9a5', 'skin2': 'd9a27a', 'skin3': 'a86b48', 'skin4': '6e432d',
    'redd': '7a2f33', 'red': 'a8433f', 'redl': 'd0675a',
    'greend': '2c5240', 'green': '3f7a55', 'phos': '8fe3a0',
    'blue': '3d5fa8', 'cyan': '5fb6d6', 'uv': '3b2d6b', 'violet': '9b7bff', 'yellow': 'f0c43a',
}
# 32 цвета строго: yellow заменяет «лишний» оттенок — проверяется в make_art.py.


def rgb(name):
    if isinstance(name, tuple):
        return name
    h = PAL.get(name, name)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Img:
    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        c = rgb(fill) if fill else None
        self.px = [c] * (w * h)

    # ---------- точки и примитивы ----------
    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y * self.w + x]
        return None

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = rgb(c) if c is not None else None

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c); self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c); self.rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c):
        for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
            self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0 and ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(math.ceil(xs[i] - 0.5)), int(math.floor(xs[i + 1] - 0.5)) + 1):
                    self.set(x, y, c)

    def blit(self, src, x, y, flip=False):
        for yy in range(src.h):
            for xx in range(src.w):
                p = src.px[yy * src.w + (src.w - 1 - xx if flip else xx)]
                if p is not None and p[3] > 0:
                    self.set(x + xx, y + yy, p)

    def outline(self, c='ink', diag=False):
        """Контур 1 px снаружи непрозрачных пикселей."""
        out = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y * self.w + x] is not None:
                    continue
                nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, -1), (1, -1), (-1, 1)] if diag else [])
                if any(self.get(x + dx, y + dy) is not None for dx, dy in nb):
                    out.append((x, y))
        for x, y in out:
            self.set(x, y, c)
        return self

    def replace(self, a, b):
        a, b = rgb(a), rgb(b)
        self.px = [b if p == a else p for p in self.px]
        return self

    def scale(self, k):
        o = Img(self.w * k, self.h * k)
        for y in range(o.h):
            for x in range(o.w):
                o.px[y * o.w + x] = self.px[(y // k) * self.w + x // k]
        return o

    def copy(self):
        o = Img(self.w, self.h)
        o.px = list(self.px)
        return o

    def dither_rect(self, x, y, w, h, c, step=2, phase=0):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if (xx + yy + phase) % step == 0:
                    self.set(xx, yy, c)

    def save(self, path):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            for x in range(self.w):
                p = self.px[y * self.w + x]
                raw.extend(p if p is not None else (0, 0, 0, 0))

        def chunk(t, d):
            return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
        data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 6, 0, 0, 0)) + \
            chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
        with open(path, 'wb') as f:
            f.write(data)
