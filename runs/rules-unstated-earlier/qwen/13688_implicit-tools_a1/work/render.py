import json, math, zlib, struct
from shapely.geometry import Polygon, LineString, Point
from geo import DATA, to_local
import verify_json as V

J = json.load(open('/home/agent/work/layout.json'))
SC = 40
Wd, Ht = 1000, 540
buf = [[(255, 255, 255)] * Wd for _ in range(Ht)]

def T(p):
    q = to_local(p)
    return (q[0] * SC + 20, Ht - (q[1] * SC + 20))

def fill(poly, col):
    pts = [T(p) for p in poly]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(Ht, int(max(ys)) + 1)):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[k])), min(Wd, int(xs[k + 1]) + 1)):
                buf[y][x] = col

def seg(p0, p1, w, col):
    (x0, y0), (x1, y1) = T(p0), T(p1)
    r = w * SC / 2
    for y in range(max(0, int(min(y0, y1) - r - 1)), min(Ht, int(max(y0, y1) + r + 2))):
        for x in range(max(0, int(min(x0, x1) - r - 1)), min(Wd, int(max(x0, x1) + r + 2))):
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy
            t = 0 if L2 == 0 else max(0, min(1, ((x + .5 - x0) * dx + (y + .5 - y0) * dy) / L2))
            if math.hypot(x + .5 - (x0 + t * dx), y + .5 - (y0 + t * dy)) <= r:
                buf[y][x] = col

def disc(p, r, col):
    cx, cy = T(p)
    for y in range(max(0, int(cy - r)), min(Ht, int(cy + r) + 1)):
        for x in range(max(0, int(cx - r)), min(Wd, int(cx + r) + 1)):
            if math.hypot(x + .5 - cx, y + .5 - cy) <= r:
                buf[y][x] = col

OUT = Polygon(DATA['outline'])
INNER = OUT.buffer(-J['facade'], join_style=2)
fill(list(OUT.exterior.coords), (120, 120, 120))
fill(list(INNER.exterior.coords), (255, 255, 255))
col = {0: (200, 222, 245), 1: (208, 240, 208), 2: (250, 224, 195), None: (225, 225, 225)}
for i, f in enumerate(V.closed):
    l = V.info.get(i)
    fill(list(f.exterior.coords), col[l.get('unit')] if l else (255, 120, 120))
for c in V.CORES:
    fill(list(c.exterior.coords), (110, 110, 110))
for w in J['walls']:
    if w['thickness'] > 0:
        for i in range(len(w['path']) - 1):
            seg(w['path'][i], w['path'][i + 1], w['thickness'], (30, 30, 30))
    else:
        for i in range(len(w['path']) - 1):
            seg(w['path'][i], w['path'][i + 1], 0.03, (60, 170, 90))
for d in J['doors']:
    disc(d['at'], d['width'] * SC / 2, (220, 40, 40) if d['kind'] == 'entrance' else (40, 150, 90))

raw = b''.join(b'\x00' + b''.join(bytes(px) for px in row) for row in buf)
def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', Wd, Ht, 8, 2, 0, 0, 0)) + \
      chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
open('/home/agent/work/plan.png', 'wb').write(png)
print('png written')
