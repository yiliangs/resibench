import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity
import geom

OUT = geom.outline
CORES = geom.cores
FAC = 0.3

def band(path, th):
    if th <= 0:
        return None
    return LineString(path).buffer(th/2.0, cap_style=2, join_style=2)

def clip_end(p, d, inside=0.15):
    """p rectified point, d unit direction; find exit from outline, pull back inside."""
    far = (p[0]+d[0]*60, p[1]+d[1]*60)
    line = LineString([p, far])
    inter = line.intersection(OUT.boundary)
    if inter.is_empty:
        return p
    pts = []
    if inter.geom_type == 'Point':
        pts = [inter]
    elif inter.geom_type == 'MultiPoint':
        pts = list(inter.geoms)
    else:
        for g in getattr(inter, 'geoms', []):
            if g.geom_type == 'Point':
                pts.append(g)
            else:
                pts += [Point(c) for c in g.coords]
    best = max(pts, key=lambda q: (q.x-p[0])*d[0]+(q.y-p[1])*d[1])
    return (best.x - d[0]*inside, best.y - d[1]*inside)

class Layout:
    def __init__(self):
        self.walls = []   # (path_ts, thickness)
        self.labels = []  # (t, s, type, unit)
        self.doors = []   # (t, s, width, kind)

    def wall(self, path, th=0.12):
        self.walls.append((path, th))

    def label(self, t, s, typ, unit=None):
        self.labels.append((t, s, typ, unit))

    def door(self, t, s, w=0.9, kind='room'):
        self.doors.append((t, s, w, kind))

    def build(self):
        bands = [band(p, th if th > 0 else 0.0004) for p, th in self.walls]
        wb = unary_union([b for b in bands if b is not None])
        fb = OUT.difference(OUT.buffer(-FAC, join_style=2))
        cb = unary_union(CORES)
        solid = unary_union([wb, fb, cb])
        spaces = OUT.difference(solid)
        comps = []
        if spaces.geom_type == 'Polygon':
            comps = [spaces]
        else:
            comps = [g for g in spaces.geoms if g.geom_type == 'Polygon']
        return comps, wb, fb, cb

    def report(self, verbose=True):
        comps, wb, fb, cb = self.build()
        rooms = []
        unlab = []
        for c in comps:
            hits = [(typ, u) for (t, s, typ, u) in self.labels if c.contains(Point(t, s))]
            if not hits:
                unlab.append(c)
            else:
                rooms.append((hits[0], c.area, c, len(hits)))
        nets = {}
        for (typ, u), a, c, n in rooms:
            if u is not None:
                nets[u] = nets.get(u, 0)+a
        if verbose:
            print('--- spaces %d, unlabeled %d (area %.3f)' % (len(comps), len(unlab), sum(c.area for c in unlab)))
            for (typ, u), a, c, n in sorted(rooms, key=lambda r: (r[0][1] is None, r[0][1], -r[1])):
                print('  unit %s %-10s %7.2f  %s%s' % (u, typ, a, tuple(round(v, 2) for v in c.bounds), '  MULTI-LABEL!' if n > 1 else ''))
            print('nets:', {u: round(a, 2) for u, a in sorted(nets.items())})
            print('total net %.2f (target 328)' % sum(nets.values()))
            print('corridor %.2f' % sum(a for (typ, u), a, c, n in rooms if u is None))
            print('coverage %.4f' % (1 - sum(c.area for c in unlab)/OUT.area))
            for c in unlab:
                if c.area > 0.01:
                    print('  unlabeled comp area %.2f bounds %s' % (c.area, tuple(round(v, 2) for v in c.bounds)))
        return nets, rooms, unlab, comps

    def to_json(self):
        walls = []
        for p, th in self.walls:
            walls.append({'path': [[round(v, 2) for v in geom.to_xy(q)] for q in p], 'thickness': th})
        labels = []
        for t, s, typ, u in self.labels:
            x, y = geom.to_xy((t, s))
            d = {'at': [round(x, 2), round(y, 2)], 'type': typ}
            if u is not None:
                d['unit'] = u
            labels.append(d)
        doors = []
        for t, s, w, kind in self.doors:
            x, y = geom.to_xy((t, s))
            doors.append({'at': [round(x, 2), round(y, 2)], 'width': w, 'kind': kind})
        return {'facade': FAC, 'walls': walls, 'labels': labels, 'doors': doors}
