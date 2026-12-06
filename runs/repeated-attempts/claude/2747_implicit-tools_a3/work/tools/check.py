import json, sys, math
sys.path.insert(0,'/home/agent/work/tools')
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geo import d, to_local, poly
from render import Canvas
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
P=Polygon(d['outline'])
f=L['facade']
inner=P.buffer(-f,join_style='mitre')
wall_geoms=[];zero=[]
for w in L['walls']:
    pts=w['path']; t=w['thickness']
    ls=LineString(pts)
    if t==0: zero.append(ls.buffer(0.002,cap_style='flat')); continue
    if len(pts)>2 and pts[0]==pts[-1]:
        g=Polygon(pts).exterior.buffer(t/2,join_style='mitre')
    else:
        g=ls.buffer(t/2,cap_style='flat',join_style='mitre')
    wall_geoms.append(g)
cores=[(k['type'],poly(k['polygon'])) for k in d['cores']]
W=unary_union(wall_geoms)
Z=unary_union(zero) if zero else Polygon()
C=unary_union([c for _,c in cores])
free=inner.difference(W).difference(C).difference(Z)
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
faces=[g for g in faces if g.area>1e-4]
lab={}
problems=[]
for i,l in enumerate(L['labels']):
    p=Point(l['at'])
    hit=[j for j,g in enumerate(faces) if g.contains(p)]
    if not hit: problems.append(f"label {i} {l} not in a face"); continue
    j=hit[0]
    if j in lab: problems.append(f"face {j} labelled twice: {lab[j]} and {l}")
    lab[j]=l
unit_area={}
rooms={}
for j,g in enumerate(faces):
    if j not in lab:
        if g.area>0.05: problems.append(f"unlabelled face area {g.area:.2f} at {to_local(g.representative_point().coords[0])}")
        continue
    l=lab[j]; u=l.get('unit')
    unit_area[u]=unit_area.get(u,0)+g.area
    rooms.setdefault(u,[]).append((l['type'],round(g.area,2),j))
prog={p['unit_index']:p for p in d['programme']}
for u in sorted(unit_area,key=lambda x:(x is None, x)):
    tgt=prog[u]['net_area'] if u is not None else None
    print('unit',u,'area',round(unit_area[u],2),'target',tgt, prog[u]['rooms'] if u is not None else '')
    for r in sorted(rooms[u]): print('   ',r)
# doors
stair=[c for t,c in cores if t=='staircase'][0]
adj={}
def face_at(pt):
    p=Point(pt)
    for j,g in enumerate(faces):
        if g.distance(p)<0.02: return j
    if stair.distance(p)<0.02: return 'stair'
    return None
for k,dr in enumerate(L['doors']):
    p=Point(dr['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<=w['thickness']/2+1e-6 and (best is None or dd<best[0]): best=(dd,w,ls)
    if best is None:
        # maybe in stair ring etc
        problems.append(f"door {k} {dr} not in a wall"); continue
    _,w,ls=best
    s=ls.project(p); a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx; t=w['thickness']
    # check full width along the wall
    sides=[]
    for sgn in (1,-1):
        js=set()
        for off in (-dr['width']/2+0.02,0,dr['width']/2-0.02):
            q=(p.x+dx*off+sgn*nx*(t/2+0.06), p.y+dy*off+sgn*ny*(t/2+0.06))
            js.add(face_at(q))
        sides.append(js)
    ok=all(len(s)==1 and None not in s for s in sides)
    A=list(sides[0])[0] if len(sides[0])==1 else None; B=list(sides[1])[0] if len(sides[1])==1 else None
    if not ok: problems.append(f"door {k} at {to_local(dr['at'])} sides {sides}")
    if A is not None and B is not None:
        adj.setdefault(A,set()).add(B); adj.setdefault(B,set()).add(A)
        la=lab.get(A,{'type':'stair'} if A=='stair' else None); lb=lab.get(B,{'type':'stair'} if B=='stair' else None)
        ua=la.get('unit','pub') if la else '?'; ub=lb.get('unit','pub') if lb else '?'
        if dr['kind']=='entrance' and not ((ua=='pub' or A=='stair') ^ (ub=='pub' or B=='stair')):
            problems.append(f"entrance door {k} connects {la} {lb}")
        if dr['kind']=='room' and ua!=ub: problems.append(f"room door {k} connects different units {la} {lb}")
# zero-wall adjacency
for j,g in enumerate(faces):
    for i in range(j):
        if j in lab and i in lab and lab[j].get('unit')==lab[i].get('unit'):
            inter=g.buffer(0.01).intersection(faces[i].buffer(0.01))
            if inter.area>0.003:
                adj.setdefault(i,set()).add(j); adj.setdefault(j,set()).add(i)
# reachability from stair
seen={'stair'}; st=['stair']
while st:
    x=st.pop()
    for y in adj.get(x,()):
        if y not in seen: seen.add(y); st.append(y)
for j in lab:
    if j not in seen: problems.append(f"unreachable {lab[j]}")
print('\n'.join(problems) if problems else 'no problems')
# render
cv=Canvas(-2,15,-2,38,40)
from shapely import affinity
import geo
def loc(g):
    return shapely.ops.transform(lambda x,y: tuple(zip(*[geo.to_local((a,b)) for a,b in zip(x,y)])) if False else _loc(x,y), g)
import numpy as np
def _loc(x,y):
    x=np.asarray(x);y=np.asarray(y)
    X=x-geo.O[0];Y=y-geo.O[1]
    return (geo.c*X+geo.s*Y, -geo.s*X+geo.c*Y)
cols={'living':(255,220,150),'kitchen':(255,170,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(230,230,230),'storeroom':(200,200,160),'dining':(255,200,200),'balcony':(200,255,200)}
cv.fill(shapely.ops.transform(_loc,P),(80,80,80))
for j,g in enumerate(faces):
    gl=shapely.ops.transform(_loc,g)
    if j in lab:
        u=lab[j].get('unit'); base=cols[lab[j]['type']]
        tint=[(0,0,0),(-30,0,0),(0,-30,0),(0,0,-30),(-30,-30,0),(0,-30,-30),(-30,0,-30),(10,10,10)][(u if u is not None else 7)%8]
        cv.fill(gl,tuple(max(0,min(255,a+b)) for a,b in zip(base,tint)))
    else: cv.fill(gl,(255,0,255))
for t,cg in cores: cv.fill(shapely.ops.transform(_loc,cg),{'shaft':(200,0,0),'staircase':(0,140,0),'elevator':(0,0,200)}[t])
for dr in L['doors']:
    u,v=_loc([dr['at'][0]],[dr['at'][1]]); cv.dot(float(u[0]),float(v[0]),(255,0,0) if dr['kind']=='entrance' else (0,160,0),4)
for l in L['labels']:
    u,v=_loc([l['at'][0]],[l['at'][1]]); cv.dot(float(u[0]),float(v[0]),(0,0,0),2)
cv.save('/home/agent/work/check.png')
if '--dbg' in sys.argv:
    for j,g in enumerate(faces):
        if j not in lab and g.area>0.01:
            gl=shapely.ops.transform(_loc,g); print('unl',[tuple(round(a,2) for a in p) for p in gl.exterior.coords])
    j=31; gl=shapely.ops.transform(_loc,faces[j]); print('f31',[tuple(round(a,2) for a in p) for p in gl.exterior.coords])
