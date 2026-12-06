"""Tiny scanline polygon rasterizer -> PNG (no deps). Renders the plan in the rotated frame."""
import zlib, struct, math
from shapely.geometry import Polygon, LineString, Point
from geo import to_st, OUT, CORES
from floor import regions, name_map, PLATE, FACADE_BAND, CORE_POLYS

COLS = {'living': (255, 233, 176), 'kitchen': (255, 208, 160), 'dining': (255, 242, 200),
        'bedroom': (207, 228, 255), 'bathroom': (214, 242, 232), 'corridor': (232, 232, 232),
        'storeroom': (230, 216, 240), 'balcony': (223, 245, 200)}


def render(spec, path='/home/agent/work/plan.png', scale=34, ss=2):
    parts, solid = regions(spec)
    nm = name_map(spec, parts)
    st = Polygon([to_st(p) for p in OUT])
    minx, miny, maxx, maxy = st.bounds
    W = int((maxx - minx) * scale + 40)
    H = int((maxy - miny) * scale + 40)
    buf = [[(255, 255, 255)] * (W * ss) for _ in range(H * ss)]

    def T(p):
        return ((p[0] - minx) * scale + 20, (maxy - p[1]) * scale + 20)

    def fill(poly, col):
        gs = poly.geoms if hasattr(poly, 'geoms') else [poly]
        for g in gs:
            if g.geom_type != 'Polygon':
                continue
            rings = [[T(p) for p in g.exterior.coords]] + [[T(p) for p in h.coords] for h in g.interiors]
            ys = [p[1] for r in rings for p in r]
            y0 = max(0, int(min(ys) * ss)); y1 = min(H * ss - 1, int(max(ys) * ss) + 1)
            for py in range(y0, y1 + 1):
                yy = (py + 0.5) / ss
                xs = []
                for r in rings:
                    for i in range(len(r) - 1):
                        (xa, ya), (xb, yb) = r[i], r[i + 1]
                        if (ya <= yy < yb) or (yb <= yy < ya):
                            xs.append(xa + (yy - ya) * (xb - xa) / (yb - ya))
                xs.sort()
                for k in range(0, len(xs) - 1, 2):
                    a = max(0, int(xs[k] * ss)); b = min(W * ss - 1, int(xs[k + 1] * ss))
                    for px in range(a, b + 1):
                        buf[py][px] = col

    def tr(g):
        if g.geom_type == 'Polygon':
            return Polygon([to_st(p) for p in g.exterior.coords], [[to_st(p) for p in h.coords] for h in g.interiors])
        from shapely.ops import unary_union
        return unary_union([tr(x) for x in g.geoms])

    fill(st, (250, 250, 250))
    fill(tr(FACADE_BAND), (120, 120, 120))
    for i, g in enumerate(parts):
        t, u = nm.get(i, ('?', None))
        c = COLS.get(t, (255, 150, 150))
        if u is None:
            c = (210, 210, 210)
        fill(tr(g), c)
    for cp in CORE_POLYS:
        fill(tr(cp), (110, 110, 110))
    for w in spec['walls']:
        if w['thickness'] <= 0:
            continue
        p = LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
        fill(tr(p), (30, 30, 30))
    for w in spec['walls']:
        if w['thickness'] > 0:
            continue
        p = LineString(w['path']).buffer(0.02, cap_style=2)
        fill(tr(p), (150, 150, 150))
    # doors: white opening across the wall
    for d in spec['doors']:
        p = Point(d['at'])
        cand = [w for w in spec['walls'] if w['thickness'] > 0 and LineString(w['path']).distance(p) < 0.02]
        if not cand:
            continue
        w = min(cand, key=lambda w: LineString(w['path']).distance(p))
        ls = LineString(w['path'])
        s = ls.project(p)
        a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
        tx, ty = b.x - a.x, b.y - a.y
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        hw = d['width'] / 2; ht = w['thickness'] / 2 + 0.02
        corners = [(p.x + sx * tx * hw + sy * nx * ht, p.y + sx * ty * hw + sy * ny * ht)
                   for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        col = (220, 40, 40) if d['kind'] == 'entrance' else (40, 110, 220)
        fill(Polygon([to_st(c) for c in corners]), col)
    # downsample
    out = bytearray()
    for y in range(H):
        out.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(ss):
                for dx in range(ss):
                    c = buf[y * ss + dy][x * ss + dx]
                    r += c[0]; g += c[1]; b += c[2]
            n = ss * ss
            out += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(out), 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)
    print('wrote', path, W, H)


if __name__ == '__main__':
    import design
    render(design.spec(design.P))
