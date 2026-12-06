import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict
inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline']); cores=[Polygon(c['polygon']).buffer(0) for c in inp['cores']]
FAC=lay['facade']; usable=outline.buffer(-FAC,join_style=2); free=usable.difference(unary_union(cores))
bands=[]
for w in lay['walls']:
    t=w['thickness'] if w['thickness']>0 else 0.002
    bands.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
wu=unary_union(bands)
rooms=free.difference(wu)
comps=[rooms] if rooms.geom_type=='Polygon' else list(rooms.geoms)
comps=[c for c in comps if c.area>=0.05]
lab=[]
for l in lay['labels']:
    p=Point(l['at']); comp=None
    for c in comps:
        if c.contains(p): comp=c;break
    lab.append((l,comp))
# check labels clear of walls
badlabel=[l for l,c in lab if c is None]
print("labels not in any room:",len(badlabel),[l['type'] for l in badlabel])
ua=defaultdict(float); ur=defaultdict(list)
for l,c in lab:
    if l.get('unit') is not None:
        ur[l['unit']].append(l['type'])
        if l['type']!='balcony': ua[l['unit']]+=c.area
targets={0:81,1:100,2:81,3:107,4:88,5:101}; roomsreq={0:3.5,1:4.5,2:3.5,3:4.5,4:3.5,5:4.5}
print("=== net & room convention ===")
for u in sorted(targets):
    nbed=ur[u].count('bedroom'); nliv=ur[u].count('living'); nkit=ur[u].count('kitchen')
    conv=nbed+nliv+0.5*nkit
    print(f"u{u} net {ua[u]:6.2f}/{targets[u]} ({100*(ua[u]-targets[u])/targets[u]:+4.1f}%) conv {conv}/{roomsreq[u]} bed{nbed} liv{nliv} kit{nkit}")
unl=sum(c.area for c in comps if not any(c is cc for l,cc in lab))
# unlabeled = comps with no label
unlabeled=[c for c in comps if not any(cc is c for l,cc in lab)]
ua_unl=sum(c.area for c in unlabeled)
print("unlabeled area",round(ua_unl,2),"coverage",round((outline.area-ua_unl)/outline.area,4))
print("max wall t",max(w['thickness'] for w in lay['walls']),"facade",FAC)
# door validation
def room_at(p):
    for l,c in lab:
        if c.contains(Point(p)): return l
    return None
print("=== doors ===")
prob=[]
for d in lay['doors']:
    p=Point(d['at'])
    # find wall containing p
    wi=None
    for i,w in enumerate(lay['walls']):
        t=max(w['thickness'],0.002)
        if LineString(w['path']).buffer(t/2+0.01,cap_style=2,join_style=2).contains(p): wi=i;break
    if wi is None: prob.append((d,'no wall')); continue
    w=lay['walls'][wi]; ls=LineString(w['path'])
    # tangent
    proj=ls.project(p); pa=ls.interpolate(max(0,proj-0.1)); pb=ls.interpolate(min(ls.length,proj+0.1))
    tx,ty=pb.x-pa.x,pb.y-pa.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    off=max(w['thickness'],0.12)/2+0.12
    s1=room_at((p.x+nx*off,p.y+ny*off)); s2=room_at((p.x-nx*off,p.y-ny*off))
    if s1 is None or s2 is None: prob.append((d,'side missing')); continue
    u1,u2=s1.get('unit'),s2.get('unit')
    if d['kind']=='entrance':
        ok=(u1 is None)!=(u2 is None)
    else:
        ok=(u1==u2)
    if not ok: prob.append((d,f"{s1['type']}/{u1} <-> {s2['type']}/{u2}"))
print("door problems:",len(prob))
for d,why in prob: print("  ",d['at'],d['kind'],why)
# entrance per unit
ent=defaultdict(int)
for d in lay['doors']:
    if d['kind']=='entrance':
        p=Point(d['at'])
        # find unit side
        for l,c in lab:
            if l.get('unit') is not None and c.distance(p)<1.5: ent[l['unit']]+=1;break
print("entrances per unit",dict(ent))
