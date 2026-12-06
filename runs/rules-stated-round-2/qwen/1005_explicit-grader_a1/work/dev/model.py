import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.loads(open('/home/agent/work/dev/input.json').read())
A = math.radians(-17.5)
C,S = math.cos(A), math.sin(A)
def xy(p):
    u,v=p; return (u*C-v*S, u*S+v*C)
def st(p):
    x,y=p; return (x*C+y*S, -x*S+y*C)
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
CORE_U = unary_union(CORES)

def R(u0,v0,u1,v1):  # rectangle in rotated frame -> xy polygon
    return Polygon([xy((u0,v0)),xy((u1,v0)),xy((u1,v1)),xy((u0,v1))])

FACADE = 0.2
def facade_band():
    return OUT.difference(OUT.buffer(-FACADE))

def simulate(rooms, walls, labels, doors, facade=0.12):
    fb = OUT.difference(OUT.buffer(-facade))
    wallpolys = []
    for w in walls:
        ls = LineString(w['path'])
        if w['thickness']>0:
            wallpolys.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    wu = unary_union(wallpolys) if wallpolys else Polygon()
    free = OUT.difference(fb).difference(wu).difference(CORE_U)
    def parts(g):
        if g.geom_type=='Polygon': return [g]
        return [p for p in g.geoms if p.geom_type=='Polygon']
    comps = parts(free)
    for w in walls:
        if w['thickness']==0:
            ln = LineString(w['path'])
            np=[]
            for p in comps:
                try: np += parts(split(p, ln))
                except Exception: np.append(p)
            comps = np
    comps = [g for g in comps if g.area>0.01]
    free = unary_union(comps)
    res=[]
    for lab in labels:
        p = Point(lab['at'])
        hit=[c for c in comps if c.covers(p)]
        if not hit:
            res.append((lab,None)); continue
        res.append((lab, max(hit,key=lambda c:c.area)))
    return res, comps, free

def report(rooms, walls, labels, doors):
    res, comps, free = simulate(rooms,walls,labels,doors)
    tot=0
    for lab,poly in res:
        a = poly.area if poly else 0
        tot+=a
        print(lab.get('unit','-'), lab['type'], round(a,2), lab['at'])
    print('labelled total', round(tot,2))
    claimed = unary_union([p for _,p in res if p])
    unused = free.difference(claimed)
    print('unused area', round(unused.area,2))
    covered = OUT.area - unused.area
    print('coverage frac', round(covered/OUT.area,4))
    return res
