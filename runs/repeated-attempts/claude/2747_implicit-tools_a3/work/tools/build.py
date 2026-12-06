import json, sys
sys.path.insert(0,'/home/agent/work/tools')
from geo import *
from shapely.geometry import LineString, Polygon, MultiLineString
F=0.4
P=Polygon(d['outline']); clipP=P.buffer(-F/2,join_style='mitre')
walls=[]; labels=[]; doors=[]
def W(pts,t=0.1,clip=True):
    wpts=[to_world(p) for p in pts]
    if clip and t>0 or (clip and t==0):
        g=LineString(wpts).intersection(clipP)
        parts=list(g.geoms) if hasattr(g,'geoms') else [g]
        for q in parts:
            if q.length<0.05: continue
            walls.append({"path":[[round(x,2),round(y,2)] for x,y in q.coords],"thickness":t})
    else:
        walls.append({"path":[list(p) for p in wpts],"thickness":t})
def Z(pts): W(pts,0)
def lab(u,v,typ,unit=None):
    x,y=to_world((u,v)); l={"at":[x,y],"type":typ}
    if unit is not None: l["unit"]=unit
    labels.append(l)
def door(u,v,w=0.8,kind='room'):
    x,y=to_world((u,v)); doors.append({"at":[x,y],"width":w,"kind":kind})
# --- core walls
for k in d['cores']:
    g=poly(k['polygon'])
    if k['type']=='staircase':
        r=g.simplify(0.005).buffer(0.09,join_style="mitre")
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in r.exterior.coords],"thickness":0.2})
    elif k['type']=='shaft':
        r=g.buffer(0.05,join_style='mitre')
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in r.exterior.coords],"thickness":0.1})
# elevator (3 sides, open towards staircase)
W([(6.2,20.45),(4.38,20.45),(4.38,21.98),(6.2,21.98)],0.22,clip=False)
exec(open('/home/agent/work/tools/plan.py').read())
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(walls),len(labels),len(doors))
