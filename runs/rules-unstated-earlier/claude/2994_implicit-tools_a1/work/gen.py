import json,math
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,split,polygonize
d=json.load(open('in.json'))
th=math.atan2(13.84,28.18); c,s=math.cos(th),math.sin(th)
G=lambda u,v:(u*c-v*s,u*s+v*c)
Lc=lambda x,y:(x*c+y*s,-x*s+y*c)
out=Polygon(d['outline']); F=0.3
mid=out.buffer(-0.15,join_style=2)
cores=[(co['type'],Polygon(co['polygon'])) for co in d['cores']]
walls=[];labels=[];doors=[]
def ext(a,b):
    # extend from a through b to facade centre
    ax,ay=G(*a);bx,by=G(*b);dx,dy=bx-ax,by-ay;n=math.hypot(dx,dy);dx/=n;dy/=n
    ray=LineString([(ax,ay),(ax+dx*40,ay+dy*40)])
    ip=ray.intersection(mid.exterior)
    pts=[ip] if ip.geom_type=='Point' else list(ip.geoms)
    p=min(pts,key=lambda q:q.distance(Point(ax,ay)))
    return (p.x,p.y)
def W(pts,t,fa=False,fb=False):
    g=[G(*p) for p in pts]
    if fa: g[0]=ext(pts[1],pts[0])
    if fb: g[-1]=ext(pts[-2],pts[-1])
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in g],"thickness":t})
def Lb(u,v,typ,unit=None):
    x,y=G(u,v);l={"at":[round(x,2),round(y,2)],"type":typ}
    if unit is not None:l["unit"]=unit
    labels.append(l)
def D(u,v,w,kind="room"):
    x,y=G(u,v);doors.append({"at":[round(x,2),round(y,2)],"width":w,"kind":kind})
# staircase hull ring
st=[p for t,p in cores if t=='staircase'][0]
near=[p for t,p in cores if p.distance(st)<0.3]
hull=unary_union(near).convex_hull
TS=0.25
ring=hull.buffer(TS/2,join_style=2).exterior
walls.append({"path":[[round(x,2),round(y,2)] for x,y in ring.coords],"thickness":TS})
# other shafts rings
for t,p in cores:
    if t=='shaft' and p.distance(st)>=0.3:
        r=p.buffer(0.1,join_style=2).exterior
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in r.coords],"thickness":0.2})
# hull west/east face in local u
hl=[Lc(*q) for q in hull.exterior.coords]
P=json.load(open('params.json'))
exec(open('plan.py').read())
from shapely.ops import nearest_points
WL=unary_union([LineString(w['path']) for w in walls if w['thickness']>0])
for dd in doors:
    q=nearest_points(WL,Point(dd['at']))[0]; dd['at']=[round(q.x,2),round(q.y,2)]
json.dump({"facade":F,"walls":walls,"labels":labels,"doors":doors},open('layout.json','w'))
