import zlib, struct, math

FONT = {
 '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
 '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
 '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
 '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],
 '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
 'A':["111","101","111","101","101"],'B':["110","101","110","101","110"],
 'C':["111","100","100","100","111"],'D':["110","101","101","101","110"],
 'E':["111","100","110","100","111"],'F':["111","100","110","100","100"],
 'G':["111","100","101","101","111"],'H':["101","101","111","101","101"],
 'I':["111","010","010","010","111"],'J':["001","001","001","101","111"],
 'K':["101","101","110","101","101"],'L':["100","100","100","100","111"],
 'M':["101","111","111","101","101"],'N':["110","101","101","101","101"],
 'O':["111","101","101","101","111"],'P':["111","101","111","100","100"],
 'Q':["111","101","101","111","001"],'R':["111","101","110","101","101"],
 'S':["111","100","111","001","111"],'T':["111","010","010","010","010"],
 'U':["101","101","101","101","111"],'V':["101","101","101","101","010"],
 'W':["101","101","111","111","101"],'X':["101","101","010","101","101"],
 'Y':["101","101","111","010","010"],'Z':["111","001","010","100","111"],
 '.':["000","000","000","000","010"],'-':["000","000","111","000","000"],
 ':':["000","010","000","010","000"],' ':["000","000","000","000","000"],
 '/':["001","001","010","100","100"],
}

class Canvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                i = (y * self.w + x) * 3
                self.px[i:i+3] = bytes(c)

    def poly(self, pts, c):
        # even-odd scanline fill, pts in pixel coords
        if len(pts) < 3: return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys)))); y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                ax, ay = pts[i]; bx, by = pts[(i + 1) % n]
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5)); xb = int(math.floor(xs[k+1] - 0.5))
                for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                    i = (y * self.w + x) * 3
                    self.px[i:i+3] = bytes(c)

    def ring(self, rings, c):
        # rings: list of rings (exterior + holes) -> even-odd combined
        if not rings: return
        allpts = [p for r in rings for p in r]
        ys = [p[1] for p in allpts]
        y0 = max(0, int(math.floor(min(ys)))); y1 = min(self.h - 1, int(math.ceil(max(ys))))
        edges = []
        for r in rings:
            n = len(r)
            for i in range(n):
                edges.append((r[i], r[(i + 1) % n]))
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for (ax, ay), (bx, by) in edges:
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5)); xb = int(math.floor(xs[k+1] - 0.5))
                for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                    i = (y * self.w + x) * 3
                    self.px[i:i+3] = bytes(c)

    def line(self, a, b, c, w=1):
        ax, ay = a; bx, by = b
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-9:
            self.rect(ax - w/2, ay - w/2, ax + w/2 + 1, ay + w/2 + 1, c); return
        dx = (bx - ax) / L * w / 2; dy = (by - ay) / L * w / 2
        nx, ny = -dy, dx
        self.poly([(ax+nx, ay+ny), (bx+nx, by+ny), (bx-nx, by-ny), (ax-nx, ay-ny)], c)

    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for k, v in enumerate(row):
                    if v == '1':
                        self.rect(cx + k*scale, y + r*scale, cx + (k+1)*scale, y + (r+1)*scale, c)
            cx += 4 * scale

    def save(self, path):
        raw = b''.join(b'\x00' + bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        def chunk(t, d):
            return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 6))
        png += chunk(b'IEND', b'')
        open(path, 'wb').write(png)
