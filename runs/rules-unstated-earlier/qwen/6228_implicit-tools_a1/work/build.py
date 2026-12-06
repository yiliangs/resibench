import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
O = np.array([28.56, 0.99])
e1 = np.array([-0.52722503, 0.84972572]); e1 = e1/np.linalg.norm(e1)
e2 = np.array([e1[1], -e1[0]])
P = Polygon(data['outline'])
def W(q):
    p = O + q[0]*e1 + q[1]*e2
    return [round(float(p[0]),2), round(float(p[1]),2)]
def F(p):
    d = np.array(p) - O
    return np.array([d@e1, d@e2])

FAC = 0.3
walls = []; labels = []; doors = []
def wall(pts, t): walls.append([list(map(list,pts)), t])
def lab(q, ty, u=None): labels.append((list(q), ty, u))
def door(q, w, k): doors.append((list(q), w, k))

aL0=12.24; bL=9.53
aCA0,aCA1=12.24,18.10; bCA_lo,bCA_hi=8.03,9.53
a13=24.00; a34=29.00
aCB0,aCB1=34.95,40.76; bCB_lo,bCB_hi=8.03,9.49
aR=40.76; bR=9.53
BB,BT,AL,AT = 0.30,15.02,-0.90,54.10   # sentinels snapped to facade band

# demising / corridor
wall([[aL0,BB],[aL0,BT]],0.2)
wall([[AL,bL],[aL0,bL]],0.2)
wall([[aCA0,bCA_lo],[aCA1,bCA_lo]],0.2)
wall([[aCA0,bCA_hi],[aCA1,bCA_hi]],0.2)
wall([[aCA1,bCA_lo],[aCA1,9.63]],0.2)
wall([[aCA1,9.63],[aCA1,BT]],0.2)
wall([[a13,BB],[a13,BT]],0.2)
wall([[a34,BB],[a34,BT]],0.2)
wall([[aCB0,BB],[aCB0,4.55]],0.2)
wall([[aCB0,6.05],[aCB0,bCB_lo]],0.2)
wall([[aCB0,bCB_lo],[aCB0,bCB_hi]],0.2)
wall([[aCB0,bCB_hi],[aCB0,BT]],0.2)
wall([[aCB0,bCB_lo],[aCB1,bCB_lo]],0.2)
wall([[aCB0,bCB_hi],[aCB1,bCB_hi]],0.2)
wall([[aR,BB],[aR,BT]],0.2)
wall([[aR,bR],[AT,bR]],0.2)

# unit 0
wall([[7.60,BB],[7.60,bL]],0.1)
wall([[AL,5.65],[7.60,5.65]],0.0)
wall([[7.60,4.45],[aL0,4.45]],0.1)
wall([[10.00,4.45],[10.00,6.65]],0.1)
wall([[7.60,6.65],[aL0,6.65]],0.1)
lab([3.5,3.0],'living',0); lab([3.5,7.5],'kitchen',0)
lab([9.9,2.4],'bedroom',0); lab([8.8,5.5],'storeroom',0)
lab([11.1,5.5],'bathroom',0); lab([10.0,8.0],'corridor',0)
door([7.60,8.0],0.85,'room'); door([7.60,2.4],0.85,'room')
door([8.8,6.65],0.8,'room'); door([11.1,6.65],0.8,'room')
door([aL0,8.8],1.0,'entrance')

# unit 2
wall([[7.00,bL],[7.00,BT]],0.1)
wall([[2.60,bL],[2.60,BT]],0.1)
wall([[2.60,11.35],[7.00,11.35]],0.1)
wall([[7.00,bL],[7.00,11.35]],0.0)
wall([[AL,12.35],[2.60,12.35]],0.1)
lab([9.6,12.3],'living',2); lab([4.8,10.4],'kitchen',2)
lab([4.8,13.2],'bedroom',2); lab([0.9,10.9],'storeroom',2); lab([0.9,13.7],'bathroom',2)
door([7.00,13.2],0.85,'room'); door([2.60,10.4],0.8,'room')
door([0.9,12.35],0.8,'room'); door([2.60,13.7],0.8,'room')
door([aL0,10.5],1.0,'entrance')

# unit 1
wall([[15.95,BB],[15.95,bCA_lo]],0.1)
wall([[aL0,5.55],[15.95,5.55]],0.1)
wall([[16.00,3.25],[18.10,3.25]],0.1)
wall([[16.00,4.55],[18.10,4.55]],0.1)
wall([[16.00,6.05],[18.10,6.05]],0.1)
wall([[18.10,BB],[18.10,4.55]],0.1)
wall([[18.10,6.05],[18.10,bCA_lo]],0.1)
wall([[18.10,4.55],[a13,4.55]],0.1)
wall([[21.30,BB],[21.30,4.55]],0.1)
wall([[18.10,6.05],[a13,6.05]],0.1)
wall([[18.10,11.05],[a13,11.05]],0.0)
lab([14.1,2.9],'bedroom',1); lab([14.1,6.7],'corridor',1)
lab([17.0,1.8],'bathroom',1); lab([17.0,3.9],'storeroom',1); lab([17.0,7.0],'bathroom',1)
lab([19.7,2.4],'bedroom',1); lab([22.6,2.4],'bedroom',1)
lab([21.0,5.3],'corridor',1); lab([21.0,8.5],'living',1); lab([21.0,13.0],'kitchen',1)
door([15.95,7.0],0.8,'room'); door([14.1,5.55],0.85,'room')
door([15.95,5.8],0.85,'room'); door([17.0,4.55],0.8,'room')
door([19.7,4.55],0.85,'room'); door([22.6,4.55],0.85,'room')
door([21.0,6.05],0.9,'room'); door([18.10,1.8],0.8,'room')
door([15.0,bCA_lo],1.0,'entrance')

# unit 3 (mirror of unit 1, a' = 53.1 - a)
wall([[37.15,BB],[37.15,bCB_lo]],0.1)
wall([[37.15,5.55],[aR,5.55]],0.1)
wall([[aCB0,3.25],[37.15,3.25]],0.1)
wall([[aCB0,4.55],[37.15,4.55]],0.1)
wall([[aCB0,6.05],[37.15,6.05]],0.1)
wall([[a34,4.55],[aCB0,4.55]],0.1)
wall([[31.80,BB],[31.80,4.55]],0.1)
wall([[a34,6.05],[aCB0,6.05]],0.1)
wall([[a34,11.05],[aCB0,11.05]],0.0)
lab([33.4,2.4],'bedroom',3); lab([30.4,2.4],'bedroom',3)
lab([32.0,5.3],'corridor',3); lab([32.0,8.5],'living',3); lab([32.0,13.0],'kitchen',3)
lab([36.0,1.8],'bathroom',3); lab([36.0,3.9],'storeroom',3); lab([36.0,7.0],'bathroom',3)
lab([38.9,2.9],'bedroom',3); lab([38.9,6.7],'corridor',3)
door([37.15,7.0],0.8,'room'); door([38.9,5.55],0.85,'room')
door([37.15,5.8],0.85,'room'); door([36.0,4.55],0.8,'room')
door([33.4,4.55],0.85,'room'); door([30.4,4.55],0.85,'room')
door([32.0,6.05],0.9,'room'); door([aCB0,1.8],0.8,'room')
door([38.9,bCB_lo],1.0,'entrance')

# unit 5 (mirror of unit 0, a' = 53.1 - a)
wall([[45.50,BB],[45.50,bR]],0.1)
wall([[45.50,5.65],[AT,5.65]],0.0)
wall([[aR,4.45],[45.50,4.45]],0.1)
wall([[43.10,4.45],[43.10,6.65]],0.1)
wall([[aR,6.65],[45.50,6.65]],0.1)
lab([49.7,3.0],'living',5); lab([49.7,7.5],'kitchen',5)
lab([43.2,2.4],'bedroom',5); lab([44.3,5.5],'storeroom',5)
lab([42.0,5.5],'bathroom',5); lab([43.1,8.0],'corridor',5)
door([45.50,8.0],0.85,'room'); door([45.50,2.4],0.85,'room')
door([44.3,6.65],0.8,'room'); door([42.0,6.65],0.8,'room')
door([aR,8.8],1.0,'entrance')

# unit 4 (mirror of unit 2)
wall([[46.10,bR],[46.10,BT]],0.1)
wall([[50.50,bR],[50.50,BT]],0.1)
wall([[46.10,11.35],[50.50,11.35]],0.1)
wall([[46.10,bR],[46.10,11.35]],0.0)
wall([[50.50,12.35],[AT,12.35]],0.1)
lab([43.4,12.3],'living',4); lab([48.3,10.4],'kitchen',4)
lab([48.3,13.2],'bedroom',4); lab([52.2,10.9],'storeroom',4); lab([52.2,13.7],'bathroom',4)
door([46.10,13.2],0.85,'room'); door([50.50,10.4],0.8,'room')
door([52.2,12.35],0.8,'room'); door([50.50,13.7],0.8,'room')
door([aR,10.5],1.0,'entrance')

door([15.0,bCA_hi],1.0,'room'); door([37.5,bCB_hi],1.0,'room')
lab([15.0,8.8],'corridor'); lab([37.8,8.8],'corridor')

# ---- snap facade-touching endpoints to facade band centreline ----
of = np.array([F(p) for p in data['outline']])
def edge_b(a0):
    line = LineString([W([a0,-3]), W([a0,19])])
    inter = P.intersection(line)
    bs=[]
    geoms = inter.geoms if inter.geom_type=='MultiLineString' else [inter]
    for g in geoms:
        if g.geom_type=='LineString': bs += [F(c)[1] for c in g.coords]
    return (min(bs),max(bs)) if bs else (0.0,15.32)
def edge_a(b0):
    line = LineString([W([-3,b0]), W([57,b0])])
    inter = P.intersection(line)
    aa=[]
    geoms = inter.geoms if inter.geom_type=='MultiLineString' else [inter]
    for g in geoms:
        if g.geom_type=='LineString': aa += [F(c)[0] for c in g.coords]
    return (min(aa),max(aa)) if aa else (-1.3,54.4)
for pts,t in walls:
    for i,(a,b) in enumerate(pts):
        if b==BB: pts[i][1]=round(edge_b(a)[0]+0.15,3)
        elif b==BT: pts[i][1]=round(edge_b(a)[1]-0.15,3)
        if a==AL: pts[i][0]=round(edge_a(b)[0]+0.15,3)
        elif a==AT: pts[i][0]=round(edge_a(b)[1]-0.15,3)

out = {"facade": FAC,
       "walls": [{"path":[W(q) for q in pts], "thickness": t} for pts,t in walls],
       "labels": [{"at": W(q), "type": ty, **({"unit":u} if u is not None else {})} for q,ty,u in labels],
       "doors": [{"at": W(q), "width": w, "kind": k} for q,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))

# ================= simulator =================
cores=[]
for c in data['cores']:
    poly=c['polygon']
    cores.append(Polygon(poly['exterior'],poly.get('holes',[])) if isinstance(poly,dict) else Polygon(poly))
coreU=unary_union(cores)
inner=P.buffer(-FAC,join_style=2)
wshapes=[]; zero_lines=[]
for w in out['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wshapes.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero_lines.append(ls)
wallU=unary_union(wshapes)
# walls must stay inside outline & out of cores
for w,sh in zip(out['walls'],wshapes):
    if not P.covers(sh): print('WALL OUTSIDE OUTLINE', w['path'])
    if sh.intersection(coreU).area>0.005: print('WALL OVERLAPS CORE', w['path'], round(sh.intersection(coreU).area,3))
usable=inner.difference(wallU).difference(coreU)
bounds=unary_union([usable.boundary]+zero_lines)
faces=[f for f in polygonize(bounds) if usable.contains(f.representative_point())]
print('num faces',len(faces))
def face_at(pt):
    p=Point(pt)
    for i,f in enumerate(faces):
        if f.covers(p): return i
    return None
label_face={}
for L in out['labels']:
    i=face_at(L['at'])
    if i is None: print('LABEL NOT IN FACE',L); continue
    if i in label_face: print('TWO LABELS SAME FACE',label_face[i],L)
    label_face[i]=L
unit_area=defaultdict(float); unit_rooms=defaultdict(list); unlabeled=[]
for i,f in enumerate(faces):
    L=label_face.get(i)
    if L is None:
        if f.area>0.3: unlabeled.append((round(f.area,2),[round(v,2) for v in f.representative_point().coords[0]]))
        continue
    u=L.get('unit')
    if u is not None:
        unit_area[u]+=f.area; unit_rooms[u].append((L['type'],round(f.area,2)))
print('unlabeled >0.3m2:',unlabeled)
prog={p['unit_index']:p for p in data['programme']}
for u in sorted(unit_area):
    tgt=prog[u]['net_area']; rm=prog[u]['rooms']
    types=[t for t,_ in unit_rooms[u]]
    nroom=types.count('living')+types.count('bedroom')
    ok = abs(nroom+0.5*types.count('kitchen')-rm)<0.01
    print(f"unit {u}: net {unit_area[u]:.1f}/{tgt} ({100*(unit_area[u]-tgt)/tgt:+.1f}%) rooms {nroom}+{types.count('kitchen')}k want {rm} {'OK' if ok else 'BAD'} {sorted(unit_rooms[u])}")

adj=defaultdict(set)
def add(a,b):
    if a is not None and b is not None and a!=b: adj[a].add(b); adj[b].add(a)
for zl in zero_lines:
    c0=np.array(zl.coords[0]); c1=np.array(zl.coords[-1])
    tv=c1-c0; tv=tv/np.linalg.norm(tv); nv=np.array([-tv[1],tv[0]])
    for tp in np.linspace(0.08,0.92,12):
        pt=c0+tp*(c1-c0); add(face_at(pt+nv*0.06),face_at(pt-nv*0.06))
def door_sides(D):
    p=np.array(D['at']); best=None; bd=1e9
    for w in out['walls']:
        ls=LineString(w['path']); d=ls.distance(Point(p))
        if d<bd: bd=d; best=w
    if bd>best['thickness']/2+0.03:
        print('DOOR NOT ON WALL',D,'dist',round(bd,3)); return None
    ls=LineString(best['path']); prj=ls.project(Point(p))
    p1=ls.interpolate(max(0,prj-0.05)); p2=ls.interpolate(min(ls.length,prj+0.05))
    tv=np.array(p2.coords[0])-np.array(p1.coords[0]); tv=tv/np.linalg.norm(tv)
    nv=np.array([-tv[1],tv[0]]); off=best['thickness']/2+0.06
    return (p+nv*off, p-nv*off, best)
for D in out['doors']:
    r=door_sides(D)
    if r is None: continue
    pa,pb,best=r
    fa,fb=face_at(pa),face_at(pb)
    ca,cb=coreU.covers(Point(pa)),coreU.covers(Point(pb))
    if fa is not None and fb is not None: add(fa,fb)
    if ca and fb is not None: adj[fb].add('CORE')
    if cb and fa is not None: adj[fa].add('CORE')
    if D['kind']=='entrance':
        la,lb=label_face.get(fa),label_face.get(fb)
        ok=False
        if la and la.get('unit') is not None and (cb or (label_face.get(fb,{}).get('type')=='corridor' and label_face.get(fb,{}).get('unit') is None)): ok=True
        if lb and lb.get('unit') is not None and (ca or (label_face.get(fa,{}).get('type')=='corridor' and label_face.get(fa,{}).get('unit') is None)): ok=True
        if not ok: print('ENTRANCE BAD',D,la,lb,'core',ca,cb)
    else:
        la,lb=label_face.get(fa),label_face.get(fb)
        if la and lb and la.get('unit')!=lb.get('unit') and not (la.get('unit') is None or lb.get('unit') is None):
            print('ROOM DOOR BETWEEN UNITS',D)
for u in sorted(unit_area):
    fs=[i for i,L in label_face.items() if L.get('unit')==u]
    seen={fs[0]}; stack=[fs[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y=='CORE' or y in seen: continue
            if label_face.get(y,{}).get('unit')==u: seen.add(y); stack.append(y)
    if set(fs)-seen:
        print('unit',u,'DISCONNECTED',[label_face[m] for m in set(fs)-seen])
        for m in set(fs)-seen:
            print('   neighbors of',label_face[m],':',[label_face.get(y,y) for y in adj[m]])
for i,L in label_face.items():
    if L['type']=='corridor' and L.get('unit') is None and 'CORE' not in adj[i]:
        print('CORRIDOR NOT CONNECTED TO CORE',L)
for i,f in enumerate(faces):
    L=label_face.get(i)
    if L and L.get('unit') is not None:
        sh=f.boundary.intersection(coreU.boundary)
        if sh.length>0.05: print('UNIT TOUCHES CORE NO WALL',L,round(sh.length,2))
print('total net',round(sum(unit_area.values()),1),'plate',round(P.area,1))
