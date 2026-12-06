import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
d = np.array([-0.4576, 0.8897]); d /= np.linalg.norm(d)
w = np.array([d[1], -d[0]])
OFF = np.array([14.35, -8.5])   # local X = u-14.35, Y = v+8.5

def to_local(p):
    p = np.array(p, float)
    return np.array([p @ w - OFF[0], p @ d - OFF[1]])

def to_xy(p):
    u, v = p[0] + OFF[0], p[1] + OFF[1]
    q = u * w + v * d
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

OUT_XY = Polygon(data['outline'])
OUT_L = Polygon([to_local(p) for p in data['outline']])
CORES_L = [Polygon([to_local(p) for p in c['polygon']]) for c in data['cores']]
CORES_XY = [Polygon(c['polygon']) for c in data['cores']]

def snap(p, direction, inset=0.12):
    """march from local point p along direction until outside outline, return point inset inside."""
    p = np.array(p, float); direction = np.array(direction, float)
    direction /= np.linalg.norm(direction)
    far = p + 60 * direction
    ray = LineString([p, far])
    inter = ray.intersection(OUT_L)
    # collect all coordinates of intersection, find farthest along direction that is boundary
    pts = []
    if inter.is_empty:
        return p
    geoms = getattr(inter, 'geoms', [inter])
    for g in geoms:
        if g.geom_type == 'LineString':
            pts.extend(list(g.coords))
        elif g.geom_type == 'Point':
            pts.append(g.coords[0])
        elif g.geom_type == 'MultiPoint':
            pts.extend([q.coords[0] for q in g.geoms])
    best = max(pts, key=lambda q: (np.array(q) - p) @ direction)
    return np.array(best) - inset * direction

def band(path_xy, t):
    if t <= 0:
        return LineString(path_xy).buffer(0.0005, cap_style=2)
    return LineString(path_xy).buffer(t / 2.0, cap_style=2, join_style=2)

class Design:
    def __init__(self, facade=0.3):
        self.facade = facade
        self.walls = []      # (local path list, thickness)
        self.labels = []     # (local point, type, unit)
        self.doors = []      # (local point, width, kind)

    def wall(self, pts, t=0.1):
        self.walls.append(([np.array(p, float) for p in pts], t))

    def label(self, p, typ, unit=None):
        self.labels.append((np.array(p, float), typ, unit))

    def door(self, p, width=0.8, kind='room'):
        self.doors.append((np.array(p, float), width, kind))

    def build(self):
        walls_xy = [([to_xy(p) for p in path], t) for path, t in self.walls]
        labels_xy = [(to_xy(p), typ, u) for p, typ, u in self.labels]
        doors_xy = [(to_xy(p), wd, k) for p, wd, k in self.doors]
        return walls_xy, labels_xy, doors_xy

    def analyse(self, verbose=True):
        walls_xy, labels_xy, doors_xy = self.build()
        interior = OUT_XY.buffer(-self.facade, join_style=2)
        bands = [band(p, t) for p, t in walls_xy]
        obstacles = unary_union(bands + CORES_XY)
        free = interior.difference(obstacles)
        comps = []
        geoms = getattr(free, 'geoms', [free])
        for g in geoms:
            if g.geom_type == 'Polygon' and g.area > 1e-9:
                comps.append(g)
        comps.sort(key=lambda g: -g.area)
        # assign labels
        assigned = {}
        unlabeled = []
        for i, c in enumerate(comps):
            hit = None
            for j, (pt, typ, u) in enumerate(labels_xy):
                if c.contains(Point(pt)):
                    hit = j; break
            if hit is None:
                unlabeled.append((i, c.area, c.representative_point()))
            else:
                if hit in assigned:
                    print('!! label', labels_xy[hit], 'matches multiple comps')
                assigned[hit] = i
        used = set(assigned.values())
        missing = [labels_xy[j] for j in range(len(labels_xy)) if j not in assigned]
        net = {}
        for j, i in assigned.items():
            pt, typ, u = labels_xy[j]
            if u is not None:
                net[u] = net.get(u, 0) + comps[i].area
        if verbose:
            print('interior area %.2f  comps %d' % (interior.area, len(comps)))
            print('unlabeled comps:')
            for i, a, rp in unlabeled:
                print('   area %.3f at local %s' % (a, np.round(to_local([rp.x, rp.y]), 2)))
            if missing:
                print('labels not matching any comp:', missing)
            for u in sorted(net):
                tgt = data['programme'][u]['net_area']
                print('unit %d net %.2f target %d  dev %+.1f%%' % (u, net[u], tgt, 100 * (net[u] / tgt - 1)))
            print('total net %.2f target %d' % (sum(net.values()), sum(p['net_area'] for p in data['programme'])))
        return comps, assigned, walls_xy, labels_xy, doors_xy, net, unlabeled
