import build as B
from shapely.geometry import Point, LineString, MultiPolygon
from shapely.ops import unary_union
import math

res, polys = B.convert()
# map each label to cell index
cell_of = {}
for idx,(pt,typ,u,area,poly) in enumerate(res):
    cell_of[idx] = poly
# build adjacency via doors: find cells on each side of door
def cells_near_door(pt, w):
    # sample points perpendicular offset both sides
    best=None
    for coords,t in B.walls:
        if t<=0: continue
        ls=LineString(coords)
        if ls.distance(Point(pt)) < t/2+0.03:
            d=ls.project(Point(pt)); p1=ls.interpolate(max(0,d-0.5)); p2=ls.interpolate(min(ls.length,d+0.5))
            ang=math.atan2(p2.y-p1.y,p2.x-p1.x); best=(ang,t); break
    if best is None: return []
    ang,t=best; nx,ny=-math.sin(ang),math.cos(ang)
    sides=[]
    for sgn in (1,-1):
        q=Point(pt[0]+sgn*nx*(t/2+0.15), pt[1]+sgn*ny*(t/2+0.15))
        for poly in polys:
            if poly.contains(q): sides.append(poly); break
    return sides

# union-find over cells
parent={id(p):id(p) for p in polys}
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
# open edges connect cells touching along 0-thickness (already split? they are separate cells sharing boundary)
for i in range(len(polys)):
    for j in range(i+1,len(polys)):
        sh=polys[i].boundary.intersection(polys[j].boundary)
        if sh is not None and not sh.is_empty and sh.length>0.3:
            # check if a 0-thickness wall lies here (open) else physical wall blocks
            mid=sh.interpolate(0.5,normalized=True) if hasattr(sh,'interpolate') else None
            open_here=False
            for coords,t in B.walls:
                if t==0 and LineString(coords).distance(mid)<0.05: open_here=True; break
            # also no wall at all (e.g. corridor open to core) -> connect
            wall_here=False
            for coords,t in B.walls:
                if t>0 and LineString(coords).distance(mid)<t/2+0.02: wall_here=True; break
            if open_here or not wall_here:
                union(id(polys[i]),id(polys[j]))
for (pt,w,k) in B.doors:
    sides=cells_near_door(pt,w)
    if len(sides)==2: union(id(sides[0]),id(sides[1]))

# group labels by unit, check connected
from collections import defaultdict
unit_cells=defaultdict(set)
corr_cells=set()
for idx,(pt,typ,u,area,poly) in enumerate(res):
    if poly is None: continue
    if u is None: corr_cells.add(id(poly))
    elif typ!='balcony': unit_cells[u].add(id(poly))
for u in sorted(unit_cells):
    roots={find(c) for c in unit_cells[u]}
    print('U%d cells %d roots %d %s' % (u, len(unit_cells[u]), len(roots), 'CONNECTED' if len(roots)==1 else 'DISCONNECTED'))
# corridor connectivity to cores
print('corridor cells', len(corr_cells), 'roots', {find(c) for c in corr_cells})
for i,cp in enumerate(B.coreU.geoms if hasattr(B.coreU,'geoms') else [B.coreU]):
    touch=[find(id(p)) for p in polys if p.distance(cp)<0.05]
    print('core',i,'touching cell roots', set(touch))
