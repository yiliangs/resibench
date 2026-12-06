import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import polygonize
d=json.load(open('inp.json'))
U=(0.5497730395764561, 0.8353140756355447); V=(-0.8353140756355447, 0.5497730395764561); O=(0,6.64)
def g(p):
    u,w=p; return [round(O[0]+u*U[0]-w*V[0],2), round(O[1]+u*U[1]-w*V[1],2)]
FAC=0.3
W=[]  # (path local, t)
def wall(t,*pts): W.append(([list(p) for p in pts],t))
def ring(x0,y0,x1,y1,t=0.1):
    o=t/2; wall(t,(x0-o,y0-o),(x1+o,y0-o),(x1+o,y1+o),(x0-o,y1+o),(x0-o,y0-o))
L=[]; D=[]
def lab(u,w,typ,unit=None): L.append(((u,w),typ,unit))
def door(u,w,width=0.8,kind='room'): D.append(((u,w),width,kind))
exec(open('spec.py').read())
out={"facade":FAC,"walls":[{"path":[g(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=g(p),type=ty,**({"unit":un} if un is not None else {})) for p,ty,un in L],
 "doors":[{"at":g(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# check
outline=Polygon(d['outline'])
inner=outline.buffer(-FAC,join_style=2)
fac=outline.difference(inner)
def wpoly(w):
    pts=w['path'];t=w['thickness']
    if t==0: return None
    return LineString(pts).buffer(t/2,cap_style=2,join_style=2)
wp=[wpoly(w) for w in out['walls']]
cores=[Polygon(c['polygon']) for c in d['cores']]
solid=unary_union([fac]+[p for p in wp if p]+cores)
lines=[outline.exterior]+[LineString(w['path']) for w in out['walls'] if w['thickness']==0]
free=outline.difference(solid)
# split free by zero lines
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
zl=unary_union([LineString(w['path']) for w in out['walls'] if w['thickness']==0])
res=[]
for p in parts:
    cur=[p]
    for z in (zl.geoms if hasattr(zl,'geoms') else [zl]):
        nxt=[]
        for c in cur:
            try: nxt+=list(split(c,z).geoms)
            except Exception as e: nxt.append(c)
        cur=nxt
    res+=[q for q in cur if q.area>1e-4]
spaces=res
tot={}
used=set()
for (p,ty,un),lb in zip(L,out['labels']):
    pt=Point(lb['at'])
    hit=[i for i,s in enumerate(spaces) if s.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',p,ty,un,hit); continue
    i=hit[0]
    if i in used: print('DUP label',p,ty)
    used.add(i); a=spaces[i].area
    print(f'{str(un):4} {ty:10} {a:6.2f}  at {p}')
    if ty!='balcony' and un is not None: tot[un]=tot.get(un,0)+a
for i,s in enumerate(spaces):
    if i not in used and s.area>0.05: print('unlabelled',round(s.area,2),[round(c,2) for c in s.representative_point().coords[0]])
print({k:round(v,1) for k,v in sorted(tot.items())})
# doors check: door point inside some wall
for (p,wd,k),dd in zip(D,out['doors']):
    pt=Point(dd['at'])
    if not any(w and w.buffer(0.01).contains(pt) for w in wp): print('door not in wall',p)
# core contact check
for i,s in enumerate(spaces):
    for c in cores:
        if s.distance(c)<0.005 and i in used:
            for (p,ty,un),lb in zip(L,out['labels']):
                if s.contains(Point(lb['at'])) and un is not None: print('ROOM TOUCHES CORE',p,ty,un)
import pickle; pickle.dump((spaces,out,L),open('sp.pkl','wb'))
