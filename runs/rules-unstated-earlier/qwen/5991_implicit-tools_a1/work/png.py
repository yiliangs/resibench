import zlib, struct
import numpy as np


def write_png(path, arr):
    arr = np.asarray(arr, dtype=np.uint8)
    h, w, c = arr.shape
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if c == 3 else 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


class Canvas:
    def __init__(self, xmin, ymin, xmax, ymax, ppm=28, bg=(255, 255, 255)):
        self.xmin, self.ymin, self.xmax, self.ymax = xmin, ymin, xmax, ymax
        self.ppm = ppm
        self.w = int(np.ceil((xmax - xmin) * ppm)) + 1
        self.h = int(np.ceil((ymax - ymin) * ppm)) + 1
        self.img = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        self.img[:, :] = bg
        xs = xmin + (np.arange(self.w) + 0.5) / ppm
        ys = ymax - (np.arange(self.h) + 0.5) / ppm
        self.X, self.Y = np.meshgrid(xs, ys)

    def px(self, x, y):
        return int(round((x - self.xmin) * self.ppm)), int(round((self.ymax - y) * self.ppm))

    def fill(self, geom, color):
        import shapely
        if geom.is_empty:
            return
        mask = shapely.contains_xy(geom, self.X.ravel(), self.Y.ravel()).reshape(self.h, self.w)
        self.img[mask] = color

    def stroke(self, geom, color, width=1):
        import shapely
        if geom.is_empty:
            return
        g = geom.buffer(width / (2 * self.ppm), cap_style='round', join_style='round')
        self.fill(g, color)

    def dot(self, x, y, color, r=3):
        import shapely
        self.fill(shapely.Point(x, y).buffer(r / self.ppm), color)

    def text(self, x, y, s, color=(0, 0, 0), size=1):
        # tiny 5x7 bitmap font
        from font import FONT
        cx, cy = self.px(x, y)
        for ch in s:
            glyph = FONT.get(ch.upper(), FONT[' '])
            for row in range(7):
                for col in range(5):
                    if glyph[row] & (1 << (4 - col)):
                        for dy in range(size):
                            for dx in range(size):
                                yy = cy + row * size + dy
                                xx = cx + col * size + dx
                                if 0 <= yy < self.h and 0 <= xx < self.w:
                                    self.img[yy, xx] = color
            cx += 6 * size

    def save(self, path):
        write_png(path, self.img)
