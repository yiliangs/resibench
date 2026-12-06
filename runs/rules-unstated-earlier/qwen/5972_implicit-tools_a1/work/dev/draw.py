import json, math, zlib, struct
import numpy as np
from shapely.geometry import LineString, Point
from export import verify
from geom import DATA, poly

obj = json.load(open('/home/agent/work/layout.json'))
sp, owner, kind, errs = verify(obj, verbose=False)
cols = {'living': (255,224,138), 'kitchen': (255,184,119), 'bedroom': (188,216,255),
        'bathroom': (169,230,210), 'corridor': (227,227,227), 'storeroom': (217,201,239)}
S = 20
minx, miny, maxx, maxy = poly(DATA['outline']).bounds
Wd = int((maxx-minx)*S+30); Ht = int((maxy-miny)*S+30)
img = np.full((Ht, Wd, 3), 255, np.uint8)

def X(p): return ((p[0]-minx)*S+15, Ht-((p[1]-miny)*S+15))

def fill(pts, col):
    P = np.array([X(p) for p in pts])
    y0 = max(0, int(P[:,1].min())); y1 = min(Ht-1, int(P[:,1].max())+1)
    n = len(P)
    for y in range(y0, y1+1):
        yc = y+0.5
        xs = []
        for i in range(n):
            ax, ay = P[i]; bx, by = P[(i+1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc-ay)*(bx-ax)/(by-ay))
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            a = max(0, int(math.ceil(xs[k]-0.5))); b = min(Wd-1, int(math.floor(xs[k+1]-0.5)))
            if b >= a:
                img[y, a:b+1] = col

def line(p, q, col, w):
    a = np.array(X(p)); b = np.array(X(q))
    d = b-a; L = np.hypot(*d)
    if L < 1e-9: return
    d = d/L; nrm = np.array([-d[1], d[0]])
    cs = [a+d*(L/2)+nrm*t for t in (0,)]
    half = w/2
    quad = [a+nrm*half, b+nrm*half, b-nrm*half, a-nrm*half]
    P = np.array(quad)
    y0 = max(0, int(P[:,1].min())); y1 = min(Ht-1, int(P[:,1].max())+1)
    for y in range(y0, y1+1):
        yc = y+0.5; xs = []
        for i in range(4):
            ax, ay = P[i]; bx, by = P[(i+1) % 4]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax+(yc-ay)*(bx-ax)/(by-ay))
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            aa = max(0, int(math.ceil(xs[k]-0.5))); bb = min(Wd-1, int(math.floor(xs[k+1]-0.5)))
            if bb >= aa: img[y, aa:bb+1] = col

fill(list(poly(DATA['outline']).exterior.coords), (70,70,70))
for i, g in enumerate(sp):
    c = cols.get(kind.get(i), (255,60,60)) if i in owner else (255,0,0)
    if i in owner and owner[i] is None: c = (200,200,200)
    fill(list(g.exterior.coords), c)
for c in DATA['cores']:
    fill(list(poly(c['polygon']).exterior.coords), (110,110,110))
for d in obj['doors']:
    best = None
    for w in obj['walls']:
        for a, b in zip(w['path'], w['path'][1:]):
            if LineString([a, b]).distance(Point(d['at'])) < 0.02:
                dx, dy = b[0]-a[0], b[1]-a[1]; n = math.hypot(dx, dy)
                best = (dx/n, dy/n); break
        if best: break
    if not best: continue
    dx, dy = best; x, y = d['at']; h = d['width']/2
    line((x-dx*h, y-dy*h), (x+dx*h, y+dy*h),
         (200,0,0) if d['kind'] == 'entrance' else (0,90,200), 4)

def png(path, a):
    h, w, _ = a.shape
    raw = b''.join(b'\x00'+a[y].tobytes() for y in range(h))
    def chunk(t, d):
        c = struct.pack('>I', len(d))+t+d
        return c+struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                           +chunk(b'IDAT', zlib.compress(raw, 6))+chunk(b'IEND', b''))
png('/home/agent/work/dev/plan.png', img)
print('ok', Wd, Ht)
