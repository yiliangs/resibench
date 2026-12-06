import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import geo, raster

LO = Polygon([raster.to_local(p) for p in geo.DATA['outline']])
LC = [Polygon([raster.to_local(p) for p in c['polygon']]) for c in geo.DATA['cores']]
LCU = unary_union(LC)
F = 0.4
INNER = LO.buffer(-F, join_style=2)


def edge(p, d, back=0.15):
    """march from p along unit dir d to the outline, back off `back`."""
    far = (p[0] + d[0] * 80, p[1] + d[1] * 80)
    seg = LineString([p, far])
    inter = seg.intersection(LO.boundary)
    pts = []
    if inter.is_empty:
        return p
    gs = list(inter.geoms) if hasattr(inter, 'geoms') else [inter]
    for g in gs:
        if g.geom_type == 'Point':
            pts.append((g.x, g.y))
        elif g.geom_type in ('LineString', 'MultiPoint'):
            pts.extend([(c[0], c[1]) for c in g.coords])
    best = None
    for q in pts:
        t = (q[0] - p[0]) * d[0] + (q[1] - p[1]) * d[1]
        if t > 0.02 and (best is None or t < best[0]):
            best = (t, q)
    if best is None:
        return p
    t = max(best[0] - back, 0.02)
    return (p[0] + d[0] * t, p[1] + d[1] * t)


W = []
L = []
D = []


def wall(pts, t=0.1):
    W.append({'path': [[round(x, 3), round(y, 3)] for x, y in pts], 'thickness': t})


def lab(x, y, typ, unit=None):
    d = {'at': [round(x, 3), round(y, 3)], 'type': typ}
    if unit is not None:
        d['unit'] = unit
    L.append(d)


def door(x, y, w, kind='room'):
    D.append({'at': [round(x, 3), round(y, 3)], 'width': w, 'kind': kind})


def S(p):  # south to facade
    return edge(p, (0, -1))


def N(p):
    return edge(p, (0, 1))


def E(p):
    return edge(p, (1, 0))


def Wd(p):
    return edge(p, (-1, 0))


# ---------------- group demising ----------------
wall([S((13.5, 3.0)), (13.5, 15.9)], 0.2)

# ---------------- left public corridor ----------------
wall([Wd((6.0, 10.34)), (13.5, 10.34)], 0.2)          # south side (unit 0 below)
wall([Wd((6.0, 11.84)), (9.19, 11.84)], 0.2)          # north side, west of stair
lab(6.0, 11.1, 'corridor')
lab(12.0, 13.5, 'corridor')

# ---------------- unit 0  (3.5 / 72) ----------------
wall([(8.66, 4.3), (8.66, 10.34)], 0.1)
wall([(10.06, 3.35), (10.06, 10.34)], 0.1)
wall([(8.66, 4.3), (10.06, 4.3)], 0.1)
wall([Wd((6.0, 6.4)), (8.66, 6.4)], 0.1)
wall([(10.06, 6.0), (13.5, 6.0)], 0.1)
wall([(10.06, 8.0), (13.5, 8.0)], 0.1)
wall([Wd((5.0, 4.4)), (6.5, 4.4)], 0.1)
wall([S((6.5, 3.0)), (6.5, 4.4)], 0.1)
lab(8.3, 3.0, 'living', 0)
lab(5.2, 3.0, 'kitchen', 0)
lab(6.3, 8.6, 'bedroom', 0)
lab(12.2, 4.6, 'bedroom', 0)
lab(11.8, 7.0, 'bathroom', 0)
lab(11.8, 9.2, 'storeroom', 0)
lab(9.36, 8.0, 'corridor', 0)
door(9.36, 10.34, 0.95, 'entrance')
door(8.66, 5.2, 0.85)
door(8.66, 8.5, 0.85)
door(10.06, 5.0, 0.85)
door(10.06, 7.0, 0.75)
door(10.06, 9.2, 0.75)
door(5.2, 4.4, 0.85)

# ---------------- unit 2  (3.5 / 91) ----------------
wall([Wd((3.0, 15.4)), (5.8, 15.4)], 0.1)
wall([(5.8, 11.84), (5.8, 19.2), N((5.8, 20.0))], 0.1)
wall([(7.6, 11.84), (7.6, 18.6)], 0.15)
wall([(7.6, 13.7), (9.25, 13.7)], 0.15)
wall([(9.19, 11.84), (9.19, 13.7)], 0.15)
wall([Wd((3.0, 19.2)), (5.8, 19.2)], 0.1)
wall([(5.8, 18.6), (13.5, 18.6)], 0.1)
wall([(11.6, 18.6), (11.6, 21.3)], 0.1)
wall([(11.6, 21.3), (13.5, 21.3)], 0.1)
wall([(10.4, 16.94), (13.5, 16.94)], 0.15)
wall([(13.0, 16.94), (13.0, 23.0)], 0.15)
lab(3.0, 13.5, 'bedroom', 2)
lab(3.0, 17.2, 'bedroom', 2)
lab(3.4, 21.0, 'kitchen', 2)
lab(8.0, 21.0, 'living', 2)
lab(12.5, 19.7, 'bathroom', 2)
lab(12.0, 17.7, 'storeroom', 2)
lab(8.4, 12.7, 'storeroom', 2)
lab(6.7, 15.0, 'corridor', 2)
lab(15.4, 20.0, 'balcony', 2)
door(6.6, 11.84, 0.95, 'entrance')
door(5.8, 13.5, 0.85)
door(5.8, 17.0, 0.85)
door(5.8, 21.0, 0.85)
door(7.6, 12.7, 0.75)
door(6.7, 18.6, 0.9)
door(11.6, 19.7, 0.75)
door(11.0, 18.6, 0.8)
door(13.0, 21.8, 0.9)

# ---------------- unit 1 (2.5 / 61) ----------------
wall([(13.5, 7.8), (23.5, 7.8)], 0.2)
wall([S((17.8, 3.0)), (17.8, 6.0)], 0.1)
wall([S((21.2, 3.0)), (21.2, 6.0)], 0.1)
wall([(13.5, 6.0), (23.5, 6.0)], 0.1)
wall([(16.4, 6.0), (16.4, 7.8)], 0.1)
lab(15.5, 3.2, 'living', 1)
lab(19.5, 3.2, 'bedroom', 1)
lab(22.4, 3.2, 'kitchen', 1)
lab(14.9, 6.9, 'bathroom', 1)
lab(20.0, 6.9, 'corridor', 1)
door(23.5, 6.9, 0.95, 'entrance')
door(17.1, 6.0, 0.85)
door(19.5, 6.0, 0.85)
door(22.4, 6.0, 0.85)
door(16.4, 6.9, 0.75)

# ---------------- unit 3 (2.5 / 63) ----------------
wall([(13.5, 9.1), (23.5, 9.1)], 0.1)
wall([(16.4, 7.8), (16.4, 9.1)], 0.1)
wall([(17.6, 9.1), N((17.6, 12.0))], 0.1)
wall([(20.8, 9.1), N((20.8, 12.0))], 0.1)
lab(15.5, 12.0, 'living', 3)
lab(19.2, 11.0, 'kitchen', 3)
lab(22.2, 11.5, 'bedroom', 3)
lab(14.9, 8.2, 'bathroom', 3)
lab(20.0, 8.2, 'corridor', 3)
door(23.5, 8.2, 0.95, 'entrance')
door(17.0, 9.1, 0.85)
door(19.2, 9.1, 0.85)
door(22.2, 9.1, 0.85)
door(16.4, 8.2, 0.75)

# ---------------- right public corridor ----------------
wall([S((23.5, 3.0)), N((23.5, 12.0))], 0.2)
wall([S((25.0, 3.0)), (25.0, 5.52)], 0.2)
lab(24.25, 3.0, 'corridor')
lab(26.2, 10.5, 'corridor')

# ---------------- unit 4 (3.5 / 72) ----------------
wall([(25.0, 4.0), (31.8, 4.0)], 0.1)
wall([(28.4, 0.3), (28.4, 4.0)], 0.1)
wall([S((31.8, 3.0)), (31.8, 5.52)], 0.1)
wall([(29.87, 5.52), (31.8, 5.52)], 0.1)
wall([(25.0, 5.58), (29.80, 5.58), (29.80, 7.3)], 0.16)
wall([(28.29, 5.6), (28.29, 7.3)], 0.12)
wall([(28.3, 7.16), (29.8, 7.16)], 0.14)
wall([(29.7, 9.4), E((32.0, 9.4))], 0.1)
wall([(31.4, 9.4), (31.4, 12.66)], 0.1)
wall([(30.2, 12.66), (34.4, 12.66)], 0.15)
lab(26.7, 2.2, 'bedroom', 4)
lab(30.1, 2.2, 'bedroom', 4)
lab(28.5, 4.75, 'corridor', 4)
lab(32.6, 7.0, 'living', 4)
lab(32.8, 11.0, 'kitchen', 4)
lab(30.6, 11.0, 'bathroom', 4)
lab(32.3, 13.6, 'balcony', 4)
door(25.0, 4.76, 0.95, 'entrance')
door(26.7, 4.0, 0.85)
door(30.1, 4.0, 0.85)
door(30.8, 5.52, 0.85)
door(32.6, 9.4, 0.85)
door(30.6, 9.4, 0.75)
door(32.3, 12.66, 0.9)


def emit(path='/home/agent/work/layout.json'):
    out = {'facade': F,
           'walls': [{'path': [[round(c, 2) for c in raster.to_global(p)] for p in w['path']],
                      'thickness': w['thickness']} for w in W],
           'labels': [{'at': [round(c, 2) for c in raster.to_global(l['at'])], 'type': l['type'],
                       **({'unit': l['unit']} if 'unit' in l else {})} for l in L],
           'doors': [{'at': [round(c, 2) for c in raster.to_global(d['at'])], 'width': d['width'],
                      'kind': d['kind']} for d in D]}
    json.dump(out, open(path, 'w'))
    return out


if __name__ == '__main__':
    emit()
    geo.report(json.load(open('/home/agent/work/layout.json')))
