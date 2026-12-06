import json,sys
sys.path.insert(0,'/home/agent/work/scripts')
from common import *
FAC=0.3
Fc=OUT.buffer(-FAC/2,join_style=2)
RT=0.25; ROFF=0.14
# envelopes
env=[c for c in CORES]
env[0]=unary_union([CORES[0],box(10.24,10.0,10.4,11.28)])
ringpolys=[e.buffer(ROFF,join_style=2,mitre_limit=3) for e in env]
RP=unary_union(ringpolys)
walls=[]
def addline(geom,t):
    if geom.is_empty: return
    if geom.geom_type=='LineString': geoms=[geom]
    else: geoms=[g for g in getattr(geom,'geoms',[]) if g.geom_type=='LineString']
    for g in geoms:
        if g.length<0.05: continue
        pts=[[round(x,2),round(y,2)] for x,y in g.coords]
        # dedupe
        q=[pts[0]]
        for p in pts[1:]:
            if p!=q[-1]: q.append(p)
        if len(q)>=2: walls.append({"path":q,"thickness":t})
def W(pts,t=0.1):
    ln=LineString(pts)
    g=ln.intersection(Fc).difference(RP)
    if g.geom_type in('MultiLineString','GeometryCollection'):
        g=linemerge([x for x in g.geoms if x.geom_type=='LineString']) if len(g.geoms)>1 else g.geoms[0]
    addline(g,t)
# rings
for rp in ringpolys:
    ring=LineString(rp.exterior.coords).simplify(0.01)
    g=ring.intersection(Fc)
    if g.geom_type=='MultiLineString': g=linemerge(g)
    addline(g,RT)
DT=0.25
# demising
W([(7.0,27.5),(13.0,27.5)],DT)            # A/B
W([(1.0,19.0),(14.0,19.0)],DT)            # B/C
W([(3.0,12.9),(7.0,12.9),(7.0,9.95),(10.5,9.95)],DT)  # C/D
W([(12.45,1.0),(12.45,10.0)],DT)          # D/E
W([(21.1,1.0),(21.1,11.0)],DT)            # E/F
W([(31.05,6.6),(31.05,2.0)],DT)           # F/G
labels=[];doors=[]
def L(x,y,t,u=None):
    lab={"at":[x,y],"type":t}
    if u is not None: lab["unit"]=u
    labels.append(lab)
def Dr(x,y,w=0.8,k='room'):
    doors.append({"at":[x,y],"width":w,"kind":k})
def ringdoor(core,x,y,w=0.95):
    ring=LineString(ringpolys[core].exterior.coords)
    p=ring.interpolate(ring.project(Point(x,y)))
    Dr(round(p.x,2),round(p.y,2),w,'entrance')
U=dict(A=5,B=6,C=2,D=3,E=0,F=4,G=1)
exec(open('/home/agent/work/scripts/units.py').read())
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(walls),'walls',len(labels),'labels',len(doors),'doors')
