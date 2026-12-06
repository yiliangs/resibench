import zlib, struct, math, json
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import check
from data import OUT, CORES

obj = check.load()
r = check.analyse(obj, verbose=False)
faces, assigned = r['faces'], r['assigned']

S = 22
minx, miny, maxx, maxy = OUT.bounds
Wd = int((maxx - minx) * S) + 20
Ht = int((maxy - miny) * S) + 20
buf = [[(255, 255, 255) for _ in range(Wd)] for _ in range(Ht)]


def px(x, y):
    return (int((x - minx) * S) + 10, Ht - 11 - int((y - miny) * S))


def fill(poly, col):
    polys = list(poly.geoms) if poly.geom_type == 'MultiPolygon' else [poly]
    for p in polys:
        rings = [p.exterior] + list(p.interiors)
        y0 = min(px(0, p.bounds[1])[1], px(0, p.bounds[3])[1])
        y1 = max(px(0, p.bounds[1])[1], px(0, p.bounds[3])[1])
        for yy in range(max(0, y0), min(Ht, y1 + 1)):
            wy = miny + (Ht - 11 - yy) / S
            xs = []
            for ring in rings:
                cs = list(ring.coords)
                for k in range(len(cs) - 1):
                    (xa, ya), (xb, yb) = cs[k], cs[k + 1]
                    if (ya <= wy < yb) or (yb <= wy < ya):
                        xs.append(xa + (wy - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x0 = int((xs[k] - minx) * S) + 10
                x1 = int((xs[k + 1] - minx) * S) + 10
                for xx in range(max(0, x0), min(Wd, x1 + 1)):
                    buf[yy][xx] = col


COL = {0: (255, 224, 178), 1: (197, 225, 165), 2: (179, 229, 252),
       3: (255, 205, 210), 4: (225, 190, 231), 5: (255, 241, 176)}
TYPE_COL = {'bathroom': (140, 190, 220), 'storeroom': (190, 190, 190),
            'corridor': (235, 235, 210), 'kitchen': (250, 200, 160)}

fill(OUT, (245, 245, 245))
fill(OUT.difference(OUT.buffer(-obj['facade'])), (120, 120, 120))
for c in CORES:
    fill(c, (60, 60, 60))
for i, p in enumerate(faces):
    if i in assigned:
        ty, un = assigned[i]
        col = TYPE_COL.get(ty, COL.get(un, (220, 220, 220)))
        if un is None:
            col = (210, 210, 240)
        fill(p, col)
    else:
        fill(p, (255, 0, 255))
bands = [LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
         for w in obj['walls'] if w['thickness'] > 0]
fill(unary_union(bands), (30, 30, 30))
for w in obj['walls']:
    if w['thickness'] == 0:
        cs = list(LineString(w['path']).coords)
        for k in range(len(cs) - 1):
            x0, y0 = px(*cs[k]); x1, y1 = px(*cs[k + 1])
            n = max(abs(x1 - x0), abs(y1 - y0))
            for t in range(n + 1):
                xx = x0 + (x1 - x0) * t // max(1, n); yy = y0 + (y1 - y0) * t // max(1, n)
                if 0 <= xx < Wd and 0 <= yy < Ht:
                    buf[yy][xx] = (120, 120, 120)

# doors as white openings
for d in obj['doors']:
    pt = Point(d['at'])
    w = min(obj['walls'], key=lambda w: LineString(w['path']).distance(pt))
    ls = LineString(w['path'])
    s = ls.project(pt)
    p0 = ls.interpolate(max(0, s - 0.05)); p1 = ls.interpolate(min(ls.length, s + 0.05))
    dx, dy = p1.x - p0.x, p1.y - p0.y
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    half = d['width'] / 2
    t = w['thickness'] / 2 + 0.02
    cx, cy = pt.x, pt.y
    corners = [(cx - dx * half - dy * t, cy - dy * half + dx * t),
               (cx + dx * half - dy * t, cy + dy * half + dx * t),
               (cx + dx * half + dy * t, cy + dy * half - dx * t),
               (cx - dx * half + dy * t, cy - dy * half - dx * t)]
    from shapely.geometry import Polygon
    fill(Polygon(corners), (255, 255, 255) if d['kind'] == 'room' else (255, 80, 80))

FONT = {'0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'],
        '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'],
        '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
        '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'],
        '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111']}


def digit(x, y, ch, col=(0, 0, 0), sc=3):
    for ry, row in enumerate(FONT[ch]):
        for rx, c in enumerate(row):
            if c == '1':
                for a in range(sc):
                    for b in range(sc):
                        xx, yy = x + rx * sc + a, y + ry * sc + b
                        if 0 <= xx < Wd and 0 <= yy < Ht:
                            buf[yy][xx] = col


for l, i in r['labels']:
    if i is None:
        continue
    un = l.get('unit')
    if un is None:
        continue
    x, y = px(*l['at'])
    digit(x - 4, y - 7, str(un))

raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in buf)


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)


png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', Wd, Ht, 8, 2, 0, 0, 0)) + \
      chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
open('/home/agent/work/plan.png', 'wb').write(png)
print('wrote plan.png', Wd, Ht)
