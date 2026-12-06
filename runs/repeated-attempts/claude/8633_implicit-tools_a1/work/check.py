import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from sim import simulate
from geo import d
lay=json.load(open('layout.json'))
res,geoms=simulate(lay)
out=Polygon(d['outline']); inner=out.buffer(-lay['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
name=lambda lab:f"{lab.get('unit','P')}:{lab['type']}@{lab['at']}"
# windows / facade contact
for lab,g in res:
    fl=g.boundary.intersection(inner.exterior.buffer(0.01)).length
    cl=sum(g.buffer(0.01).intersection(c).area>1e-4 for c in cores)
    mrr=g.minimum_rotated_rectangle; xs=mrr.exterior.coords
    e=[math.dist(xs[i],xs[i+1]) for i in range(2)]
    print(f"{name(lab):45s} area {g.area:6.2f} facade {fl:5.2f} minside {min(e):4.2f} coretouch {cl}")
# doors
def space_at(p):
    for lab,g in res:
        if g.contains(p): return name(lab)
    return None
for dr in lay['doors']:
    p=Point(dr['at'])
    best=None
    for w in lay['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02 and w['thickness']>0:
            # segment direction
            pts=w['path']
            for a,b in zip(pts,pts[1:]):
                s=LineString([a,b])
                if s.distance(p)<0.02: best=(a,b,w['thickness'])
    if not best: print('DOOR NOT ON WALL',dr); continue
    a,b,t=best; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; nx,ny=-uy,ux
    off=t/2+0.06; hw=dr['width']/2
    sides=[]
    for sgn in (1,-1):
        ss=[space_at(Point(p.x+sgn*nx*off+k*ux*hw*0.98,p.y+sgn*ny*off+k*uy*hw*0.98)) for k in (-1,0,1)]
        sides.append(ss)
    ok=all(len(set(s))==1 and s[0] for s in sides)
    print('DOOR',dr['kind'],dr['width'],'OK' if ok else 'BAD',sides[0][1],'<->',sides[1][1], '' if ok else sides)
