import json, math, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from frame import to_local, to_global, data

outline = Polygon(data['outline'])
core = Polygon(data['cores'][0]['polygon'])
FAC = 0.3

def wall_poly(path, t):
    ls = LineString(path)
    if t == 0:
        return ls.buffer(0.0001)
    return ls.buffer(t/2, cap_style=2, join_style=2)

def convert(layout):
    fac = layout['facade']
    band = outline.difference(outline.buffer(-fac))
    solids = [band, core]
    for w in layout['walls']:
        if w['thickness'] == 0:
            solids.append(LineString(w['path']).buffer(0.005, cap_style=2))
        else:
            solids.append(wall_poly(w['path'], w['thickness']))
    solid = unary_union(solids)
    free = outline.difference(solid)
    polys = list(free.geoms) if hasattr(free,'geoms') else [free]
    # assign labels
    rooms=[]
    for lab in layout['labels']:
        p=Point(lab['at'])
        best=None
        for poly in polys:
            if poly.contains(p):
                best=poly; break
        if best is None:
            # nearest
            best=min(polys,key=lambda q:q.distance(p))
        rooms.append((lab,best))
    return rooms, polys, solid

def report(layout):
    rooms, polys, solid = convert(layout)
    used = unary_union([r[1] for r in rooms]+[solid])
    unused = outline.difference(used).area
    print('outline',round(outline.area,2),'unused',round(unused,2), f'({100*unused/outline.area:.1f}%)')
    byunit={}
    for lab,poly in rooms:
        un=lab.get('unit','public')
        byunit.setdefault(un,[]).append((lab['type'],round(poly.area,2),lab['at']))
    for un,rs in byunit.items():
        tot=sum(a for t,a,_ in rs if t!='balcony')
        print('unit',un,'net',round(tot,2))
        for t,a,at in sorted(rs):
            print('   ',t,a,at)
    return rooms

if __name__=='__main__':
    layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
    report(layout)
