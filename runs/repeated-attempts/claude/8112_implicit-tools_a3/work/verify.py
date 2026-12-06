import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geo import O, C
J=json.load(open('layout.json'))
F=J['facade']
OUT=Polygon(O); cores=[Polygon(c) for c in C]
inner=OUT.buffer(-F,join_style=2)
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=3,join_style=2) for w in J['walls'] if w['thickness']>0]
wu=unary_union(bands)
free=inner.difference(wu).difference(unary_union(cores))
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for w in J['walls']:
    if w['thickness']==0:
        z=LineString(w['path']); ng=[]
        for g in geoms: ng+= list(split(g,z).geoms) if g.intersects(z) else [g]
        geoms=ng
sp={}
for i,L in enumerate(J['labels']):
    p=Point(L['at'])
    if wu.contains(p) or not inner.contains(p): print('label in wall/facade',L)
    hit=[k for k,g in enumerate(geoms) if g.contains(p)]
    if len(hit)!=1: print('label problem',L,hit); continue
    if hit[0] in sp: print('dup label',L)
    sp[hit[0]]=L
tot={}
for k,L in sp.items(): 
    if L['type']!='balcony': tot[L.get('unit')]=tot.get(L.get('unit'),0)+geoms[k].area
print({k:round(v,1) for k,v in tot.items()})
for k,g in enumerate(geoms):
    if k not in sp: print('unlabeled space',round(g.area,3),g.representative_point().coords[0])
# adjacency of each space to cores w/o wall
for k,g in sp.items():
    for c in cores:
        if geoms[k].distance(c)<0.005: print('touches core:',g['type'],g.get('unit'), round(geoms[k].intersection(c.buffer(0.01)).area,3))
# doors
def space_at(pt):
    for k,g in enumerate(geoms):
        if g.buffer(1e-6).contains(pt): return k
    return None
graph={}
for d in J['doors']:
    p=Point(d['at']); best=None
    for w in J['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            seg=LineString([a,b])
            if seg.distance(p)<=max(w['thickness']/2,0.02)+1e-6:
                best=(w,a,b); break
        if best: break
    if not best: print('door not in wall',d); continue
    w,a,b=best; t=w['thickness']
    dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy); ux,uy=dx/Ln,dy/Ln; nx,ny=-uy,ux
    # project
    s=(p.x-a[0])*ux+(p.y-a[1])*uy; cx,cy=a[0]+ux*s,a[1]+uy*s
    sides=[]
    for sg in (1,-1):
        ks=set()
        for f in (-0.5,0,0.5):
            q=Point(cx+ux*f*d['width']+sg*nx*(t/2+0.05), cy+uy*f*d['width']+sg*ny*(t/2+0.05))
            ks.add(space_at(q))
        sides.append(ks)
    ok=all(len(x)==1 and None not in x for x in sides)
    A=list(sides[0])[0]; Bk=list(sides[1])[0]
    la=sp.get(A,{}); lb=sp.get(Bk,{})
    print(('OK ' if ok else 'BAD'),d['kind'],(la.get('type'),la.get('unit')),'<->',(lb.get('type'),lb.get('unit')), 'seglen',round(Ln,2))
    graph.setdefault(A,set()).add(Bk); graph.setdefault(Bk,set()).add(A)
# zero-wall adjacency
for i in sp:
    for j in sp:
        if i<j and sp[i].get('unit')==sp[j].get('unit') and geoms[i].intersection(geoms[j]).length>0.5:
            graph.setdefault(i,set()).add(j); graph.setdefault(j,set()).add(i)
# reachability from public corridors
start=[k for k,L in sp.items() if L['type']=='corridor' and 'unit' not in L]
seen=set(start); st=list(start)
while st:
    k=st.pop()
    for n in graph.get(k,()):
        if n not in seen: seen.add(n); st.append(n)
for k,L in sp.items():
    if k not in seen: print('UNREACHABLE',L)
print('public corridor touches staircase:',[any(geoms[k].distance(c)<0.01 for c in cores) for k in start])
