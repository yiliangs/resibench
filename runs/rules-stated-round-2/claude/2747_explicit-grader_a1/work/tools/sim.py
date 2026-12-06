import json, math, zlib, struct
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geo import *

def wall_geom(path, t):
    if t <= 0: return None
    closed = len(path) > 2 and tuple(path[0]) == tuple(path[-1])
    ls = LineString(path)
    if closed:
        p = Polygon(path)
        return p.buffer(t/2, join_style=2).difference(p.buffer(-t/2, join_style=2))
    return ls.buffer(t/2, cap_style=2, join_style=2)

def simulate(L, verbose=True):
    plate = Polygon(outline)
    f = L['facade']
    inner = plate.buffer(-f, join_style=2)
    band = plate.difference(inner)
    walls = [wall_geom(w['path'], w['thickness']) for w in L['walls']]
    wu = unary_union([w for w in walls if w is not None])
    cu = unary_union([Polygon(p) for _, p in cores])
    free = inner.difference(wu).difference(cu)
    # zero-thickness splitting
    zl = [LineString(w['path']) for w in L['walls'] if w['thickness'] <= 0]
    if zl:
        free = free.difference(unary_union(zl).buffer(0.002, cap_style=2))
    if False:
        from shapely.ops import split
        geoms = list(free.geoms) if hasattr(free, 'geoms') else [free]
        zu = unary_union(zl)
        res = []
        for g in geoms:
            try:
                s = split(g, zu)
                res += list(s.geoms)
            except Exception as e:
                res.append(g)
        geoms = res
    else:
        geoms = list(free.geoms) if hasattr(free, 'geoms') else [free]
    spaces = []
    for g in geoms:
        if g.area < 1e-4: continue
        labs = [l for l in L['labels'] if g.contains(Point(l['at']))]
        spaces.append((g, labs))
    return plate, band, wu, cu, spaces

def report(L):
    plate, band, wu, cu, spaces = simulate(L)
    units = {}
    unl = 0
    for g, labs in spaces:
        if not labs:
            unl += g.area
            if g.area > 0.3: print('UNLABELED', round(g.area,2), [round(c,2) for c in g.representative_point().coords[0]])
            continue
        if len(labs) > 1: print('MULTI', labs)
        l = labs[0]
        u = l.get('unit', 'pub')
        r = g.minimum_rotated_rectangle
        xs = r.exterior.coords
        e = [math.dist(xs[i], xs[i+1]) for i in range(2)]
        units.setdefault(u, []).append((l['type'], round(g.area,2), round(min(e),2), round(max(e),2), round(g.area/r.area,2)))
    tot = 0
    for u in sorted(units, key=str):
        rooms = units[u]
        net = sum(a for t,a,*_ in rooms if t != 'balcony')
        print('UNIT', u, 'net', round(net,2))
        for r in rooms: print('   ', r)
    print('unlabeled', round(unl,2), 'plate', plate.area)
    return spaces

def png(L, fn, scale=25):
    plate, band, wu, cu, spaces = simulate(L, False)
    minx, miny, maxx, maxy = plate.bounds
    W = int((maxx-minx)*scale)+2; H = int((maxy-miny)*scale)+2
    cols = {}
    pal = [(230,180,180),(180,230,180),(180,180,230),(230,230,160),(160,230,230),(230,160,230),(200,200,200),(240,200,150)]
    from shapely.prepared import prep
    items = []
    for g, labs in spaces:
        if labs:
            u = labs[0].get('unit')
            c = pal[u % len(pal)] if u is not None else (255,255,255)
            if labs[0]['type'] in ('bathroom','storeroom'): c = tuple(int(v*0.8) for v in c)
            if labs[0]['type'] == 'corridor' and u is not None: c = tuple(min(255,int(v*1.1)) for v in c)
        else: c = (255,0,0)
        items.append((prep(g), g.bounds, c))
    items.append((prep(wu), wu.bounds, (40,40,40)))
    items.append((prep(band), band.bounds, (90,90,90)))
    items.append((prep(cu), cu.bounds, (0,0,0)))
    doors = []
    for d in L['doors']:
        doors.append((Point(d['at']).buffer(d['width']/2), (255,128,0) if d['kind']=='room' else (0,160,0)))
    rows = []
    for j in range(H):
        y = maxy - j/scale
        row = bytearray([0])
        for i in range(W):
            x = minx + i/scale
            p = Point(x, y)
            c = (255,255,255)
            for pg, b, cc in items:
                if b[0] <= x <= b[2] and b[1] <= y <= b[3] and pg.contains(p):
                    c = cc
            for dg, dc in doors:
                if dg.contains(p) and c == (40,40,40): c = dc
            if x % 1 < 1/scale or y % 1 < 1/scale:
                c = tuple(max(0, v-30) for v in c)
            row += bytes(c)
        rows.append(bytes(row))
    raw = b''.join(rows)
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(fn, 'wb').write(data)

def export(L, fn):
    def R(p):
        q = unrot(p); return [round(q[0],2), round(q[1],2)]
    out = {'facade': L['facade'],
           'walls': [{'path': [R(p) for p in w['path']], 'thickness': w['thickness']} for w in L['walls']],
           'labels': [dict(l, at=R(l['at'])) for l in L['labels']],
           'doors': [dict(d, at=R(d['at'])) for d in L['doors']]}
    json.dump(out, open(fn, 'w'))
