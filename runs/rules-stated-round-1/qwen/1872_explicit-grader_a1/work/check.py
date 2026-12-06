import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box, MultiLineString
from shapely.ops import unary_union, polygonize, split
from collections import defaultdict

txt=open('/home/agent/work/prompt.md').read()
D=json.loads(txt[txt.index('{"floor_id"'):].split('\n')[0])
O=np.array([0.0,31.64]); dvec=np.array([28.11,0.0])-O
eu=dvec/np.linalg.norm(dvec); ev=np.array([-eu[1],eu[0]])
def uv(P):
    P=np.asarray(P,float)-O; return np.array([P@eu,P@ev])
OUT=np.array(D['outline']); OUTPOLY=Polygon(OUT)
L=json.load(open('/home/agent/work/layout.json'))
FAC=L['facade']
FAC_BAND=OUTPOLY.difference(OUTPOLY.buffer(-FAC))
cores=[]
for c in D['cores']:
    p=c['polygon']
    cp=Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],cp))
CORE_U=unary_union([c for _,c in cores])
solid=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
solid_walls=unary_union(solid)
zero_lines=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
DRAW=unary_union([FAC_BAND,CORE_U,solid_walls])
FREE=OUTPOLY.difference(DRAW)
# split FREE by zero lines
geoms=list(FREE.geoms) if isinstance(FREE,MultiPolygon) else [FREE]
def split_by_lines(poly,lines):
    parts=[poly]
    for ln in lines:
        if not poly.intersects(ln): continue
        new=[]
        for p in parts:
            if p.intersects(ln) and ln.crosses(p) or (ln.intersects(p.boundary) and ln.intersection(p).length>0.01):
                try:
                    r=split(p,ln)
                    new.extend([g for g in r.geoms if g.area>0.02])
                except Exception:
                    new.append(p)
            else: new.append(p)
        parts=new
    return parts
faces=[]
for g in geoms:
    if g.area<0.02: continue
    faces.extend(split_by_lines(g,zero_lines))
faces=[f for f in faces if f.area>0.02]
print("num faces",len(faces),"free area",round(FREE.area,2))
face_labels=defaultdict(list)
for lb in L['labels']:
    p=Point(lb['at']); found=None
    for k,f in enumerate(faces):
        if f.covers(p): found=k;break
    if found is None: print("LABEL NOT IN FACE",lb)
    else: face_labels[found].append(lb)
for k,f in enumerate(faces):
    ls=face_labels.get(k,[])
    if len(ls)!=1:
        print("FACE",k,"area",round(f.area,2),"labels",[(x['type'],x.get('unit')) for x in ls])
unit_area=defaultdict(float); unit_rooms=defaultdict(list); room_face={}
for k,ls in face_labels.items():
    if len(ls)==1:
        lb=ls[0]
        if 'unit' in lb:
            unit_area[lb['unit']]+=faces[k].area
            unit_rooms[lb['unit']].append((lb['type'],round(faces[k].area,2),k))
            room_face[k]=lb
prog={p['unit_index']:p for p in D['programme']}
print("\nUNIT AREAS:")
for u in sorted(unit_area):
    tgt=prog[u]['net_area']; a=unit_area[u]; rms=prog[u]['rooms']
    nbed=sum(1 for t,_,_ in unit_rooms[u] if t=='bedroom'); nliv=sum(1 for t,_,_ in unit_rooms[u] if t=='living')
    nkit=sum(1 for t,_,_ in unit_rooms[u] if t=='kitchen'); nbath=sum(1 for t,_,_ in unit_rooms[u] if t=='bathroom')
    conv=nbed+nliv+0.5*nkit; ok=abs(a-tgt)<=0.1*tgt
    print(f" unit{u}: net={a:.2f} tgt={tgt} {'OK' if ok else 'FAIL'} conv={conv}/{rms} bed={nbed} liv={nliv} kit={nkit} bath={nbath}")
    print("   ",[(t,ar) for t,ar,_ in unit_rooms[u]])
# min room checks
print("\nROOM MIN (bed/living>=10):")
for k,lb in room_face.items():
    if lb['type'] in ('bedroom','living') and faces[k].area<10:
        print("  SMALL",lb,round(faces[k].area,2))
# connectivity via doors + open(zero) connections
# build face adjacency: doors connect faces across wall; zero-lines connect adjacent faces
adj=defaultdict(set)
# open connections: faces sharing a zero-line edge
for ln in zero_lines:
    touch=[k for k,f in enumerate(faces) if f.boundary.distance(ln)<0.02 and f.intersection(ln.buffer(0.03)).length>0.05]
    for a in touch:
        for b in touch:
            if a!=b: adj[a].add(b)
# doors
def faces_at(pt):
    res=[]
    for k,f in enumerate(faces):
        if f.distance(pt)<0.25: res.append((k,f.distance(pt)))
    res.sort(key=lambda x:x[1])
    return [k for k,_ in res[:2]]
ent_count=defaultdict(int)
for dr in L['doors']:
    p=Point(dr['at'])
    # find wall direction near door
    best=None;bd=1e9
    for w in L['walls']:
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<bd: bd=dd;best=w
    if best is None: continue
    ls=LineString(best['path'])
    # tangent
    coords=list(ls.coords); 
    # nearest segment
    seg=None;sd=1e9
    for a,b in zip(coords,coords[1:]):
        s=LineString([a,b]); dd=s.distance(p)
        if dd<sd: sd=dd;seg=(np.array(a),np.array(b))
    t=seg[1]-seg[0]; t=t/np.linalg.norm(t); n=np.array([-t[1],t[0]])
    off=best['thickness']/2+0.06
    p1=Point(np.array(dr['at'])+n*off); p2=Point(np.array(dr['at'])-n*off)
    f1=[k for k,f in enumerate(faces) if f.covers(p1)]
    f2=[k for k,f in enumerate(faces) if f.covers(p2)]
    if f1 and f2:
        adj[f1[0]].add(f2[0]); adj[f2[0]].add(f1[0])
        if dr['kind']=='entrance':
            lb=room_face.get(f1[0]) or room_face.get(f2[0])
            if lb: ent_count[lb['unit']]+=1
    else:
        print("DOOR not connecting",dr,"f1",f1,"f2",f2)
print("\nENTRANCE counts:",dict(ent_count))
# unit connectivity & public circulation
pub={'corridor','living','dining'}
for u in sorted(unit_area):
    ks=[k for t,ar,k in unit_rooms[u]]
    # connected component via adj restricted to unit + open
    seen={ks[0]}; stack=[ks[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in ks and y not in seen: seen.add(y);stack.append(y)
    if len(seen)!=len(ks): print("UNIT",u,"DISCONNECTED",len(seen),"/",len(ks))
print("\nTILING:")
covered=unary_union([DRAW,unary_union([faces[k] for k in face_labels])])
print(" coverage",round(covered.intersection(OUTPOLY).area/OUTPOLY.area*100,2),"%")
