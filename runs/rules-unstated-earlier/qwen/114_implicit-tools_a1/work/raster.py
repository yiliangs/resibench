import zlib, struct, math

FONT = {
 '0': ['111','101','101','101','111'], '1': ['010','110','010','010','111'],
 '2': ['111','001','111','100','111'], '3': ['111','001','111','001','111'],
 '4': ['101','101','111','001','001'], '5': ['111','100','111','001','111'],
 '6': ['111','100','111','101','111'], '7': ['111','001','010','010','010'],
 '8': ['111','101','111','101','111'], '9': ['111','101','111','001','111'],
 'l': ['100','100','100','100','111'], 'k': ['101','101','110','101','101'],
 'b': ['110','101','110','101','110'], 'c': ['111','100','100','100','111'],
 's': ['111','100','111','001','111'], 'd': ['011','101','101','101','011'],
 'P': ['111','101','111','100','100'], 'u': ['101','101','101','101','111'],
 ' ': ['000','000','000','000','000'], '.': ['000','000','000','000','010'],
 'S': ['111','100','111','001','111'], 'E': ['111','100','111','100','111'],
}

class Canvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)
    def fill_poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(math.floor(min(ys)))), min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]
                x2, yy2 = pts[(i + 1) % n]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa, xb = int(math.ceil(xs[i])), int(math.floor(xs[i+1]))
                for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                    self.set(x, y, c)
    def line(self, pts, c, w=1):
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]; x2, y2 = pts[i+1]
            d = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(d * 2))
            for s in range(steps + 1):
                t = s / steps
                x = x1 + (x2 - x1) * t; y = y1 + (y2 - y1) * t
                for ox in range(-(w//2), w//2 + 1):
                    for oy in range(-(w//2), w//2 + 1):
                        self.set(int(x)+ox, int(y)+oy, c)
    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for ry, row in enumerate(g):
                for rx, v in enumerate(row):
                    if v == '1':
                        for sy in range(scale):
                            for sx in range(scale):
                                self.set(cx + rx*scale + sx, y + ry*scale + sy, c)
            cx += 4 * scale
    def disk(self, x, y, r, c):
        for yy in range(int(y-r), int(y+r)+1):
            for xx in range(int(x-r), int(x+r)+1):
                if (xx-x)**2 + (yy-y)**2 <= r*r:
                    self.set(xx, yy, c)
    def save(self, path):
        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        raw = b''.join(b'\x00' + bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 6))
        png += chunk(b'IEND', b'')
        open(path, 'wb').write(png)

def hx(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
