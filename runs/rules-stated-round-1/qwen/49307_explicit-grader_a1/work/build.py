import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import numpy as np

d = json.load(open('design.json'))
OUT = Polygon(d['outline'])
CORES = [Polygon(c['exterior'], c['holes']) for c in d['cores']]
THETA = d['theta']; OX=d['OX']; OY=d['OY']
T = math.radians(THETA)
# design -> original : rot(x)=R@(orig); orig = R^T @ (design+[OX,OY])
Rinv = np.array([[math.cos(T), -math.sin(T)],[math.sin(T), math.cos(T)]])
def to_orig(p):
    q = Rinv @ np.array([p[0]+OX, p[1]+OY])
    return [round(float(q[0]),2), round(float(q[1]),2)]

FACADE = 0.3

def wall_poly(path, t):
    if t == 0:
        return None
    ls = LineString(path)
    return ls.buffer(t/2, cap_style=1, join_style=1)

def build(walls, labels, doors, verbose=True):
    # walls: list of (path_design, thickness)
    inner = OUT.buffer(-FACADE)
    wp = [wall_poly(p,t) for p,t in walls if t>0]
    wu = unary_union(wp) if wp else Polygon()
    coreU = unary_union(CORES)
    # zero-thickness walls act as separators (lines) for polygonize
    zero_lines = [LineString(p) for p,t in walls if t==0]
    free = inner.difference(coreU).difference(wu)
    # polygonize free regions using boundary + zero lines
    cells = []
    geoms = free.geoms if free.geom_type=='MultiPolygon' else [free]
    for g in geoms:
        if g.area < 0.05: continue
        if zero_lines:
            # split by zero lines
            parts = [g]
            for zl in zero_lines:
                np_=[]
                for pp in parts:
                    if pp.intersects(zl):
                        try:
                            r = split(pp, zl)
                            np_.extend(r.geoms)
                        except Exception:
                            np_.append(pp)
                    else:
                        np_.append(pp)
                parts=np_
            cells.extend([p for p in parts if p.area>=0.05])
        else:
            cells.append(g)
    # assign labels
    assigned=[]
    for lab in labels:
        pt = Point(lab['at'])
        hit=None
        for c in cells:
            if c.covers(pt):
                hit=c; break
        assigned.append((lab, hit))
    if verbose:
        tot=0
        for lab,c in assigned:
            a = c.area if c else 0
            tot+=a
            print(f"  {lab.get('unit','-'):>2} {lab['type']:<10} at {lab['at']} area={a:.2f} {'OK' if c else 'NO CELL'}")
        print('labelled total', round(tot,2))
        # coverage
        claimed = unary_union([c for l,c in assigned if c])
        covered = unary_union([claimed, wu, coreU, OUT.buffer(-FACADE).difference(inner) if False else Polygon()])
        # facade band area
        facade_band = OUT.difference(inner)
        cov = unary_union([claimed, wu, coreU, facade_band])
        print('coverage frac', round(cov.intersection(OUT).area/OUT.area,4))
        unused = OUT.difference(cov)
        print('unused area', round(unused.area,2))
    return assigned, cells

def emit(walls, labels, doors, path='layout.json'):
    out = {'facade': FACADE,
           'walls': [{'path':[to_orig(p) for p in pth], 'thickness':t} for pth,t in walls],
           'labels': [{'at':to_orig(l['at']), 'type':l['type'], **({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
           'doors': [{'at':to_orig(dr['at']), 'width':dr['width'], 'kind':dr['kind']} for dr in doors]}
    json.dump(out, open(path,'w'))
    return out
