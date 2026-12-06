import json, math, sys
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union, split
from shapely.affinity import rotate, translate
import shapely

DATA = json.load(open('/home/agent/work/input.json'))
ANG = 21.85
DX, DY = 2.56, -5.69

def to_rot(g):
    return translate(rotate(g, ANG, origin=(0,0)), DX, DY)

def to_orig(g):
    return rotate(translate(g, -DX, -DY), -ANG, origin=(0,0))

OUT = to_rot(Polygon(DATA['outline']))
CORES = [to_rot(Polygon(c['polygon'])) for c in DATA['cores']]
FACADE = 0.30
BAND = OUT.difference(OUT.buffer(-FACADE, join_style=2))

def wallpoly(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def spaces(walls):
    solids = [BAND] + CORES + [wallpoly(w['path'], w['thickness']) for w in walls if w['thickness'] > 0]
    solid = unary_union(solids)
    free = OUT.difference(solid)
    polys = []
    def collect(g):
        if g.is_empty: return
        if isinstance(g, Polygon):
            if g.area > 0.02: polys.append(g)
        elif hasattr(g, 'geoms'):
            for s in g.geoms: collect(s)
    collect(free)
    return polys, solid

def report(walls, labels=None):
    polys, solid = spaces(walls)
    polys.sort(key=lambda p: -p.area)
    print('n spaces', len(polys), 'total area', round(sum(p.area for p in polys),2))
    for i,p in enumerate(polys):
        lab = ''
        if labels:
            for L in labels:
                if p.contains(Point(L['at'])):
                    lab = f"{L['type']} u{L.get('unit','-')}"
        b = p.bounds
        print(f'{i:2d} area={p.area:7.2f} bounds=({b[0]:.2f},{b[1]:.2f})-({b[2]:.2f},{b[3]:.2f}) {lab} rep=({p.representative_point().x:.2f},{p.representative_point().y:.2f})')
    covered = unary_union([solid] + polys)
    print('coverage', round(covered.area/OUT.area*100,2))
    return polys
