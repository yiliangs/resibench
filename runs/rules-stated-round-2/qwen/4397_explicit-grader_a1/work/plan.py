import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import outline_r, cores_r, rot, unrot, DATA

FAC = 0.25
inner = outline_r.buffer(-FAC, join_style=2)
cores_u = unary_union(cores_r)
avail = inner.difference(cores_u)

def U(*boxes):
    return unary_union([box(*b) for b in boxes])

# scheme Z unit regions (wall-centreline bounds), rotated frame
REG = {
 'U0_south':   U((-0.43,2.7,16.35,9.0)),
 'U1_eastbig': U((5.8,9.0,16.35,11.48),(11.64,11.48,16.35,14.54),(5.8,14.6,14.7,22.8)),
 'U6_westbar': U((-0.43,9.0,4.3,14.49),(1.29,14.49,4.3,22.8),(0.17,22.8,4.3,36.32)),
 'U2_en_s':    U((5.8,22.8,12.95,32.5)),
 'U4_en_n':    U((5.8,32.5,12.95,44.1)),
 'U3_nw':      U((0.17,44.1,5.95,52.75),(0.17,38.83,4.3,44.1)),
 'U5_ne':      U((6.05,44.1,12.95,52.75)),
}
# corridor regions (clear-ish, centreline bounds)
COR = {
 'C1': U((4.35,9.0,5.75,11.48)),
 'C3': U((4.35,14.2,5.75,36.32)),
 'C4': U((6.05,36.2,7.35,38.9),(4.35,38.9,7.35,40.2)),
 'C5': U((4.35,38.9,5.75,44.1)),
 'C6': U((5.75,40.5,9.15,41.8),(7.85,41.8,9.15,44.1)),
}

def report(name, poly):
    p = poly.intersection(avail)
    g = p.area
    hull = poly.convex_hull.area
    print(f"{name:12s} net~{g:7.2f} hullfill={g/hull:5.3f} bounds={tuple(round(v,2) for v in poly.bounds)}")
    return g

if __name__ == '__main__':
    print('avail', avail.area)
    cor_u = unary_union(list(COR.values()))
    tot = 0
    for k,p in REG.items():
        tot += report(k, p.difference(cor_u))
    print('unit gross sum', tot)
    ctot = 0
    for k,p in COR.items():
        ctot += report(k, p)
    print('corridor sum', ctot, 'share', ctot/690.55)
    covered = unary_union(list(REG.values())+list(COR.values()))
    print('uncovered avail:', avail.difference(covered).area)
    for g in avail.difference(covered).geoms if hasattr(avail.difference(covered),'geoms') else [avail.difference(covered)]:
        if g.area>0.3: print('  gap', g.area, tuple(round(v,2) for v in g.bounds))
