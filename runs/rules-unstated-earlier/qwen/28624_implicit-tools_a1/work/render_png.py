import json, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
J = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline']); CORES = [Polygon(c['polygon']) for c in D['cores']]
F = J['facade']; interior = OUT.buffer(-F, join_style=2)
bands = [LineString(w['path']).buffer((w['thickness'] if w['thickness'] > 0 else 1e-4) / 2, cap_style=2, join_style=2) for w in J['walls']]
free = interior.difference(unary_union(bands + CORES))
parts = [g for g in getattr(free, 'geoms', [free]) if g.geom_type == 'Polygon' and g.area > 0.02]

S = 30
minx, miny, maxx, maxy = OUT.bounds
Wd = int((maxx - minx) * S) + 20; Ht = int((maxy - miny) * S) + 20
xs = minx + (np.arange(Wd) - 10) / S
ys = maxy - (np.arange(Ht) - 10) / S
X, Y = np.meshgrid(xs, ys)
img = np.full((Ht, Wd, 3), 255, np.uint8)

def paint(geom, color):
    if geom.is_empty: return
    m = shapely.contains_xy(geom, X, Y)
    img[m] = color

paint(OUT, (245, 245, 245))
paint(OUT.difference(interior), (150, 150, 150))
col = {0: (205, 227, 255), 1: (255, 230, 204), None: (220, 220, 220)}
for r in parts:
    lb = None
    for Lb in J['labels']:
        if r.contains(Point(Lb['at'])): lb = Lb; break
    u = lb.get('unit') if lb else None
    c = col.get(u, (238, 238, 238))
    if lb and lb['type'] == 'balcony': c = (216, 245, 208)
    paint(r, c)
for c in CORES: paint(c, (90, 90, 90))
for w in J['walls']:
    if w['thickness'] > 0:
        paint(LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2), (30, 30, 30))
for dr in J['doors']:
    x, y = dr['at']
    cx = int((x - minx) * S) + 10; cy = int((maxy - y) * S) + 10
    rr = 3
    yy, xx = np.ogrid[-rr:rr + 1, -rr:rr + 1]
    mask = xx * xx + yy * yy <= rr * rr
    c = (220, 0, 0) if dr['kind'] == 'entrance' else (0, 150, 0)
    for dy in range(-rr, rr + 1):
        for dx in range(-rr, rr + 1):
            if dx * dx + dy * dy <= rr * rr and 0 <= cy + dy < Ht and 0 <= cx + dx < Wd:
                img[cy + dy, cx + dx] = c

def png(path, a):
    h, w, _ = a.shape
    raw = b''.join(b'\x00' + a[y].tobytes() for y in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    open(path, 'wb').write(sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

png('/home/agent/work/layout.png', img)
print('wrote layout.png', Wd, Ht)
