import zlib, struct, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

def write_png(path, W, H, px):
    raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class Canvas:
    def __init__(self, bounds, scale=22, pad=20):
        self.minx, self.miny, self.maxx, self.maxy = bounds
        self.s = scale; self.pad = pad
        self.W = int((self.maxx-self.minx)*scale)+2*pad
        self.H = int((self.maxy-self.miny)*scale)+2*pad
        self.px = bytearray([255])*(self.W*self.H*3)
    def T(self, x, y):
        return ((x-self.minx)*self.s+self.pad, self.H-self.pad-(y-self.miny)*self.s)
    def set(self, x, y, col):
        if 0 <= x < self.W and 0 <= y < self.H:
            i = (y*self.W+x)*3
            self.px[i:i+3] = bytes(col)
    def poly(self, coords, col, outline=None):
        pts = [self.T(x, y) for x, y in coords]
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys))); y1 = min(self.H-1, int(max(ys))+1)
        n = len(pts)
        for yy in range(y0, y1+1):
            yc = yy+0.5
            xs = []
            for i in range(n):
                x_a, y_a = pts[i]; x_b, y_b = pts[(i+1) % n]
                if (y_a <= yc < y_b) or (y_b <= yc < y_a):
                    xs.append(x_a + (yc-y_a)*(x_b-x_a)/(y_b-y_a))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                for xx in range(max(0, int(xs[k])), min(self.W-1, int(xs[k+1])+1)+1):
                    self.set(xx, yy, col)
        if outline:
            self.line(coords+[coords[0]], outline, 1)
    def line(self, coords, col, w=1):
        for i in range(len(coords)-1):
            ax, ay = self.T(*coords[i]); bx, by = self.T(*coords[i+1])
            d = max(abs(bx-ax), abs(by-ay), 1)
            for t in range(int(d)+1):
                x = ax+(bx-ax)*t/d; y = ay+(by-ay)*t/d
                for ox in range(-w//2, w//2+1):
                    for oy in range(-w//2, w//2+1):
                        self.set(int(x)+ox, int(y)+oy, col)
    def disc(self, x, y, r, col):
        cx, cy = self.T(x, y)
        for yy in range(int(cy-r), int(cy+r)+1):
            for xx in range(int(cx-r), int(cx+r)+1):
                if (xx-cx)**2+(yy-cy)**2 <= r*r:
                    self.set(xx, yy, col)
    def save(self, path):
        write_png(path, self.W, self.H, self.px)

UNIT_COLS = [(220,60,60),(60,120,220),(60,170,80),(200,140,40),(150,80,200),(40,170,170),(200,90,160)]

def render(layout, path, rooms=None, scale=22):
    from geom import OUT, CORES, inner
    facade = layout['facade']
    c = Canvas(OUT.bounds, scale)
    c.poly(list(OUT.exterior.coords), (235,235,235))
    inn = inner(facade)
    for g in (inn.geoms if inn.geom_type=='MultiPolygon' else [inn]):
        c.poly(list(g.exterior.coords), (250,250,250))
    for gx in range(0, 40, 5):
        c.line([(gx,0),(gx,38)], (210,210,210))
    for gy in range(0, 39, 5):
        c.line([(0,gy),(39.1,gy)], (210,210,210))
    for core in CORES:
        c.poly(list(core.exterior.coords), (255,235,150), (170,130,0))
    if rooms:
        for sp, lab in rooms:
            if lab is None: continue
            u = lab.get('unit')
            col = UNIT_COLS[u % 7] if u is not None else (120,120,120)
            col = tuple(min(255, v+120) for v in col)
            for g in (sp.geoms if sp.geom_type=='MultiPolygon' else [sp]):
                c.poly(list(g.exterior.coords), col)
    for w in layout['walls']:
        t = w['thickness']
        if t > 0:
            band = LineString(w['path']).buffer(t/2, cap_style=2, join_style=2)
            for g in (band.geoms if band.geom_type=='MultiPolygon' else [band]):
                c.poly(list(g.exterior.coords), (40,40,40))
        else:
            c.line(w['path'], (0,160,0), 1)
    for d in layout.get('doors', []):
        col = (255,0,0) if d['kind']=='entrance' else (0,120,255)
        c.disc(d['at'][0], d['at'][1], d['width']*scale/2, col)
    for l in layout.get('labels', []):
        u = l.get('unit')
        col = UNIT_COLS[u % 7] if u is not None else (0,0,0)
        c.disc(l['at'][0], l['at'][1], 3, col)
    c.save(path)
