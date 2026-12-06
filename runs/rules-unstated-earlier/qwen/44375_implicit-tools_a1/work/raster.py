import zlib, struct, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union

class Canvas:
    def __init__(self, bounds, ppm=24, bg=(255,255,255)):
        minx, miny, maxx, maxy = bounds
        self.minx, self.miny = minx-0.5, miny-0.5
        self.W = int((maxx-minx+1)*ppm)
        self.H = int((maxy-miny+1)*ppm)
        self.ppm = ppm
        self.px = bytearray(bg[i] for i in range(3) for _ in range(0)) if False else bytearray()
        self.px = bytearray(list(bg)* (self.W*self.H))
    def set(self, x, y, c):
        if 0 <= x < self.W and 0 <= y < self.H:
            i = (y*self.W + x)*3
            self.px[i:i+3] = bytes(c)
    def to_pixel(self, x, y):
        return (x-self.minx)*self.ppm, (self.H-1 - (y-self.miny)*self.ppm)
    def fill_poly(self, p, c):
        if p.is_empty: return
        geoms = p.geoms if isinstance(p, MultiPolygon) else [p]
        for g in geoms:
            rings = [list(g.exterior.coords)] + [list(h.coords) for h in g.interiors]
            # scanline over pixel rows
            ys = [self.to_pixel(0, yy)[1] for yy in [g.bounds[1], g.bounds[3]]]
            y0 = max(0, int(min(ys))); y1 = min(self.H-1, int(max(ys)))
            for py in range(y0, y1+1):
                wy = self.miny + (self.H-1-py)/self.ppm
                xs = []
                for r in rings:
                    for i in range(len(r)-1):
                        x1,y1_ = r[i]; x2,y2_ = r[i+1]
                        if (y1_ <= wy < y2_) or (y2_ <= wy < y1_):
                            t = (wy-y1_)/(y2_-y1_)
                            xs.append(x1 + t*(x2-x1))
                xs.sort()
                for k in range(0, len(xs)-1, 2):
                    a = int((xs[k]-self.minx)*self.ppm)
                    b = int((xs[k+1]-self.minx)*self.ppm)
                    for px in range(max(0,a), min(self.W-1,b)+1):
                        self.set(px, py, c)
    def stroke(self, line, width, c):
        buf = LineString(line).buffer(width/2, cap_style=1, join_style=1)
        self.fill_poly(buf, c)
    def circle(self, x, y, r, c, fill=False):
        p = Point(x,y).buffer(r, resolution=16)
        if fill:
            self.fill_poly(p, c)
        else:
            ring = p.exterior
            self.stroke(list(ring.coords), 0.06, c)
    def text(self, x, y, s, c):
        # tiny 3x5 font
        F = {
        '0':[7,5,5,5,7],'1':[2,6,2,2,7],'2':[7,1,7,4,7],'3':[7,1,7,1,7],'4':[5,5,7,1,1],
        '5':[7,4,7,1,7],'6':[7,4,7,5,7],'7':[7,1,1,1,1],'8':[7,5,7,5,7],'9':[7,5,7,1,7],
        'L':[4,4,4,4,7],'K':[5,5,6,5,5],'B':[6,5,6,5,6],'D':[6,5,5,5,6],'C':[7,4,4,4,7],
        'S':[7,4,7,1,7],'T':[7,2,2,2,2],'U':[5,5,5,5,7],'E':[7,4,6,4,7],'O':[7,5,5,5,7],
        'R':[6,5,6,5,5],' ': [0,0,0,0,0],'-':[0,0,7,0,0],'.':[0,0,0,0,2],
        }
        px, py = self.to_pixel(x, y)
        px = int(px); py = int(py)
        cx = px
        for ch in s.upper():
            g = F.get(ch, F[' '])
            for ry in range(5):
                for rx in range(3):
                    if g[ry] & (4>>rx):
                        for dy in range(2):
                            for dx in range(2):
                                self.set(cx+rx*2+dx, py+ry*2+dy, c)
            cx += 8
    def save(self, fname):
        def chunk(typ, data):
            return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ+data)&0xffffffff)
        raw = b''.join(b'\x00' + bytes(self.px[y*self.W*3:(y+1)*self.W*3]) for y in range(self.H))
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.W, self.H, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 9))
        png += chunk(b'IEND', b'')
        open(fname, 'wb').write(png)
