import zlib, struct, math

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg)*w*h)
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y*self.w+x)*3
            self.px[i:i+3] = bytes(c)
    def fill_poly(self, pts, c):
        # pts in pixel coords, even-odd scanline
        ys = [p[1] for p in pts]
        y0, y1 = max(0,int(min(ys))), min(self.h-1, int(max(ys))+1)
        n = len(pts)
        for y in range(y0, y1+1):
            yc = y+0.5
            xs = []
            for i in range(n):
                x1,yy1 = pts[i]; x2,yy2 = pts[(i+1)%n]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc-yy1)*(x2-x1)/(yy2-yy1))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                a, b = int(xs[k]+0.5), int(xs[k+1]+0.5)
                for x in range(max(0,a), min(self.w, b+1)):
                    self.set(x, y, c)
    def fill_geom(self, g, c, T):
        if g.is_empty: return
        if g.geom_type == 'Polygon':
            self.fill_poly([T(p) for p in g.exterior.coords], c)
            for h in g.interiors:
                self.fill_poly([T(p) for p in h.coords], (255,255,255))
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):
            for p in g.geoms: self.fill_geom(p, c, T)
    def line(self, p1, p2, c, w=1):
        x1,y1 = p1; x2,y2 = p2
        n = int(max(abs(x2-x1), abs(y2-y1)))+1
        for i in range(n+1):
            t = i/n
            x, y = x1+(x2-x1)*t, y1+(y2-y1)*t
            for dx in range(-(w//2), w//2+1):
                for dy in range(-(w//2), w//2+1):
                    self.set(int(x)+dx, int(y)+dy, c)
    def disc(self, x, y, r, c):
        for dx in range(-r, r+1):
            for dy in range(-r, r+1):
                if dx*dx+dy*dy <= r*r: self.set(int(x)+dx, int(y)+dy, c)
    def save(self, fname):
        raw = b''.join(b'\x00'+bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        def chunk(t, d):
            return struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)&0xffffffff)
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 6))
        png += chunk(b'IEND', b'')
        open(fname,'wb').write(png)
