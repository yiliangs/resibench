import build, geom
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from collections import defaultdict, deque

build.build()
parts = build.faces()  # closed-door room faces (reliable splitting)
def face_id(pt):
    p=Point(pt)
    for i,f in enumerate(parts):
        if f.covers(p): return i
    return None

# label -> face
lab_face={}
for (at,typ,uid) in build.labels:
    lab_face[(typ,uid,at)]=face_id(at)

adj=defaultdict(set)
door_info=[]
for (at,width,kind,d) in build.doors:
    d=np.array(d,float); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]])
    c=np.array(at)
    f1=face_id(c+n*0.25); f2=face_id(c-n*0.25)
    door_info.append((kind,at,f1,f2))
    if f1 is not None and f2 is not None:
        adj[f1].add(f2); adj[f2].add(f1)

# map faces to unit/lobby
face_unit={}
for (typ,uid,at),fi in lab_face.items():
    if fi is not None: face_unit[fi]=uid

# check each unit: all its room faces connected, and connected to a lobby face
units=defaultdict(list)
lobby_faces=[]
for (typ,uid,at),fi in lab_face.items():
    if fi is None:
        print('LABEL NO FACE',typ,uid,at); continue
    if uid is None: lobby_faces.append(fi)
    else: units[uid].append(fi)

def reach(start):
    seen={start}; q=deque([start])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    return seen

print('lobby faces',lobby_faces)
allok=True
for uid,fis in units.items():
    r=reach(fis[0])
    missing=[f for f in fis if f not in r]
    lob=[f for f in lobby_faces if f in r]
    ok = (not missing) and bool(lob)
    allok &= ok
    print(f'unit{uid}: rooms={len(fis)} disconnected={len(missing)} reaches_lobby={lob} {"OK" if ok else "FAIL"}')
# entrance doors must join unit face to lobby face
print('--- entrance doors ---')
for kind,at,f1,f2 in door_info:
    if kind=='entrance':
        u1=face_unit.get(f1); u2=face_unit.get(f2)
        print('entrance',tuple(round(v,2) for v in at),'faces',f1,f2,'units',u1,u2)
print('ALL OK' if allok else 'PROBLEMS')
