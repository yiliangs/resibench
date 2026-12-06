import json, math
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

ALPHA=34.66; OX,OY=14.176,-14.285
def to_orig(pts):
    a=math.radians(-ALPHA);c,s=math.cos(a),math.sin(a)
    out=[]
    for x,y in pts:
        x-=OX; y-=OY
        out.append([round(c*x-s*y,2), round(s*x+c*y,2)])
    return out
def to_rot(pts):
    a=math.radians(ALPHA);c,s=math.cos(a),math.sin(a)
    return [[c*x-s*y+OX, s*x+c*y+OY] for x,y in pts]

data=json.loads(open('input.json').read())
OUT=Polygon(to_rot(data['outline']))
CORES=[]
for c in data['cores']:
    p=c['polygon']; ext=p['exterior'] if isinstance(p,dict) else p
    CORES.append(Polygon(to_rot(ext)))

def wall_rect(path, t):
    if t<=0: return None
    ls=LineString(path)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build_spaces(walls, doors, facade):
    # facade band
    inner=OUT.buffer(-facade)
    band=OUT.difference(inner)
    wpolys=[band]+CORES[:]
    for w in walls:
        r=wall_rect(w['path'], w['thickness'])
        if r is not None: wpolys.append(r)
    solid=unary_union(wpolys)
    # cut doors out of solid
    for d in doors:
        # door rectangle: find wall containing point, cut width along wall
        pass
    free=inner.difference(unary_union(CORES))
    # subtract walls (interior)
    wints=[]
    for w in walls:
        r=wall_rect(w['path'], w['thickness'])
        if r is not None: wints.append(r)
    if wints:
        free=free.difference(unary_union(wints))
    # doors: remove wall segments -> add back opening
    return free, solid

def regions(free):
    if free.is_empty: return []
    gs=free.geoms if hasattr(free,'geoms') else [free]
    return [g for g in gs if g.area>0.05]
