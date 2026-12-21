"""Мини-растр без зависимостей: рисование пиксель-арта и запись PNG (RGBA). Только стандартная библиотека."""
import math
import struct
import zlib

# Палитра игры: 32 цвета (docs/art/palette.hex). Имена — для кода рисования.
PAL = {
    # Тёплые семейства, красные и синие — из цветов дизайнера (портреты Палыча и Зинаиды, кабинет: tools/art/hand/).
    # Холодная «ночь и сталь», фосфор терминала, UV и жёлтый — свои: у дизайнера таких ролей нет.
    'ink': '2a191c', 'night': '161a26', 'slate1': '222838', 'slate2': '2f3749', 'slate3': '415069', 'slate4': '5b6d89', 'mist': '8797b0', 'fog': 'b9c4d4',
    'woodd': '402b2f', 'wood': '80432e', 'woodl': '99543a', 'brass': 'cd8d59', 'gold': 'debd52', 'lamp': 'fce497', 'papers': 'd6c0c7', 'paper': 'ffe5ce', 'white': 'ffffff',
    'skin1': 'ffc6b5', 'skin2': 'f8a691', 'skin3': 'a26342', 'skin4': '94432e',
    'redd': '820f0f', 'red': '9e1e26', 'redl': 'c03a5b',
    'greend': '3c4a31', 'green': '5e6c37', 'phos': '8fe3a0',
    'blue': '456fa6', 'cyan': '81b7e2', 'uv': '263b84', 'violet': '9b7bff', 'yellow': 'f0c43a',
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


def load_png(path):
    """PNG 8 бит RGB/RGBA без чересстрочности (так сдаёт дизайнер) → Img. Только стандартная библиотека."""
    with open(path, 'rb') as f:
        data = f.read()
    pos, idat = 8, b''
    while pos < len(data):
        n, t = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if t == b'IHDR':
            w, h, depth, ctype, _, _, inter = struct.unpack('>IIBBBBB', body)
            assert depth == 8 and ctype in (2, 6) and inter == 0, (path, depth, ctype, inter)
        elif t == b'IDAT':
            idat += body
        pos += 12 + n
    bpp = 4 if ctype == 6 else 3
    raw, stride = zlib.decompress(idat), w * bpp
    prev, rows, i = bytearray(stride), [], 0
    for _ in range(h):
        ft, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b, c = prev[x], prev[x - bpp] if x >= bpp else 0
            if ft == 1: line[x] = (line[x] + a) & 255
            elif ft == 2: line[x] = (line[x] + b) & 255
            elif ft == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif ft == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    im = Img(w, h)
    for y, line in enumerate(rows):
        for x in range(w):
            p = tuple(line[x * bpp:x * bpp + bpp]) + ((255,) if bpp == 3 else ())
            im.px[y * w + x] = p if p[3] > 0 else None
    return im


_NEAR = {}


def shrink(src, box, w, h):
    """Уменьшить область box=(x, y, bw, bh) до w×h: среднее по площади, затем ближайший цвет из цветов самого рисунка."""
    bx, by, bw, bh = box
    colors = sorted({p[:3] for p in src.px if p is not None})
    out = Img(w, h)
    for ty in range(h):
        for tx in range(w):
            x0, x1 = bx + tx * bw / w, bx + (tx + 1) * bw / w
            y0, y1 = by + ty * bh / h, by + (ty + 1) * bh / h
            acc, cov = [0.0, 0.0, 0.0], 0.0
            for sy in range(int(y0), int(math.ceil(y1))):
                for sx in range(int(x0), int(math.ceil(x1))):
                    k = (min(sx + 1, x1) - max(sx, x0)) * (min(sy + 1, y1) - max(sy, y0))
                    p = src.get(sx, sy)
                    if p is not None and k > 0:
                        acc = [acc[j] + p[j] * k for j in range(3)]
                        cov += k
            if cov < (bw / w) * (bh / h) * 0.5:
                continue
            m = tuple(int(v / cov) >> 2 for v in acc)
            if m not in _NEAR:
                _NEAR[m] = min(colors, key=lambda q: (q[0] - m[0] * 4) ** 2 + (q[1] - m[1] * 4) ** 2 + (q[2] - m[2] * 4) ** 2)
            out.px[ty * w + tx] = _NEAR[m] + (255,)
    _NEAR.clear()
    return out
