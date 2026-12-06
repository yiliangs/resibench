import json
from shapely.geometry import Polygon, LineString, Point
L=json.load(open('/home/agent/work/layout_st.json'))
inp=json.load(open('/home/agent/work/input.json'))
d=(0.6040096014370102,-0.7969770394257942); n=(0.7969770394257942,0.6040096014370102)
raw=[(p[0]*d[0]+p[1]*d[1],p[0]*n[0]+p[1]*n[1]) for p in inp['outline']]
s0=min(p[0] for p in raw); t0=min(p[1] for p in raw)
outline=Polygon(inp['outline'])
def to_xy(s,t): return ((s+s0)*d[0]+(t+t0)*n[0],(s+s0)*d[1]+(t+t0)*n[1])
def trim(a,b):
    # move outside endpoints onto outline boundary along the line
    ls=LineString([a,b])
    if outline.contains(ls): return a,b
    bd=outline.boundary
    def fix(p,q):
        if outline.contains(Point(p)) or bd.distance(Point(p))<1e-6: return p
        # intersect ray p->q extended both ways with boundary, pick nearest to p within segment direction
        ip=ls.intersection(bd)
        pts=[ip] if ip.geom_type=='Point' else (list(ip.geoms) if ip.geom_type=='MultiPoint' else [])
        best=None;bdist=1e9
        for g in pts:
            if g.geom_type!='Point': continue
            dd=Point(p).distance(g)
            if dd<bdist: bdist=dd;best=(g.x,g.y)
        return best if best else p
    a2=fix(a,b); b2=fix(b,a)
    return a2,b2
walls=[]
for p1,p2,th in L['walls']:
    a=to_xy(*p1); b=to_xy(*p2)
    a,b=trim(a,b)
    walls.append({"path":[[round(a[0],2),round(a[1],2)],[round(b[0],2),round(b[1],2)]],"thickness":round(th,2)})
labels=[]
for s,t,ty,u in L['labels']:
    x,y=to_xy(s,t); lab={"at":[round(x,2),round(y,2)],"type":ty}
    if u is not None: lab["unit"]=u
    labels.append(lab)
doors=[]
for s,t,w,k in L['doors']:
    x,y=to_xy(s,t); doors.append({"at":[round(x,2),round(y,2)],"width":round(w,2),"kind":k})
json.dump({"facade":0.3,"walls":walls,"labels":labels,"doors":doors},open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
