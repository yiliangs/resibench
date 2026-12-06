import numpy as np, zlib, struct, math

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11100","10010","10001","10001","10001","10010","11100"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["11111","00100","00100","00100","00100","00100","11111"],
 'J':["00111","00010","00010","00010","00010","10010","01100"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","11011","10001"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 'Z':["11111","00001","00010","00100","01000","10000","11111"],
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["01110","10000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00001","01110"],
 '.':["00000","00000","00000","00000","00000","00100","00100"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 ':':["00000","00100","00100","00000","00100","00100","00000"],
 '/':["00001","00010","00010","00100","01000","01000","10000"],
 ' ':["00000","00000","00000","00000","00000","00000","00000"],
}

class Canvas:
    def __init__(self, W, H, bg=(255,255,255)):
        self.W, self.H = W, H
        self.a = np.zeros((H, W, 3), np.uint8); self.a[:] = bg
    def px(self, x, y, c):
        if 0 <= x < self.W and 0 <= y < self.H:
            self.a[y, x] = c
    def fill_rings(self, rings, color):
        # even-odd scanline fill; rings = list of list of (x,y) in pixel coords
        ys = [p[1] for r in rings for p in r]
        y0, y1 = max(0, int(math.floor(min(ys)))), min(self.H-1, int(math.ceil(max(ys))))
        edges = []
        for r in rings:
            for (x1,yy1),(x2,yy2) in zip(r, r[1:]+r[:1]):
                if yy1 != yy2:
                    edges.append((x1,yy1,x2,yy2))
        for y in range(y0, y1+1):
            yc = y + 0.5
            xs = []
            for x1,yy1,x2,yy2 in edges:
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc-yy1)*(x2-x1)/(yy2-yy1))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                xa = max(0, int(math.ceil(xs[i]-0.5))); xb = min(self.W-1, int(math.floor(xs[i+1]-0.5)))
                if xb >= xa:
                    self.a[y, xa:xb+1] = color
    def poly(self, coords, color):
        self.fill_rings([coords], color)
    def shapely(self, geom, color):
        from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, GeometryCollection
        if geom.is_empty: return
        if isinstance(geom, Polygon):
            rings = [list(geom.exterior.coords)] + [list(h.coords) for h in geom.interiors]
            self.fill_rings(rings, color)
        elif isinstance(geom, (MultiPolygon, GeometryCollection)):
            for g in geom.geoms: self.shapely(g, color)
        elif isinstance(geom, (LineString,)):
            self.shapely(geom.buffer(0.5), color)
        elif isinstance(geom, MultiLineString):
            for g in geom.geoms: self.shapely(g, color)
    def line(self, p, q, color, w=1):
        x1,y1 = p; x2,y2 = q
        n = int(max(abs(x2-x1), abs(y2-y1)))*2+1
        for i in range(n+1):
            t = i/n
            x = x1+(x2-x1)*t; y = y1+(y2-y1)*t
            for dx in range(-(w//2), w//2+1):
                for dy in range(-(w//2), w//2+1):
                    self.px(int(round(x))+dx, int(round(y))+dy, color)
    def text(self, x, y, s, color=(0,0,0), scale=1):
        cx = int(x); y = int(y)
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for ry, row in enumerate(g):
                for rx, v in enumerate(row):
                    if v == '1':
                        for dx in range(scale):
                            for dy in range(scale):
                                self.px(cx+rx*scale+dx, y+ry*scale+dy, color)
            cx += 6*scale
    def save(self, path):
        raw = b''.join(b'\x00'+self.a[y].tobytes() for y in range(self.H))
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.W, self.H, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 6))
        png += chunk(b'IEND', b'')
        open(path, 'wb').write(png)
