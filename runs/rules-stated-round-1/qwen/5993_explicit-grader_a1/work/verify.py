import json, math
from shapely.geometry import Point, Polygon
from shapely import affinity
import build as b, gen

lay=json.load(open('/home/agent/work/layout.json'))
rooms, meta = gen.make()
rr, corr_u, walls, faces, bands = b.build(rooms, gen.CORR)
TH=b.TH
def R(p): return affinity.rotate(p,-TH,origin=(0,0))
# map labels to faces (rotated)
labels=[]
for lab in lay['labels']:
    p=R(Point(lab['at']))
    m=[f for f in faces if f.contains(p)]
    labels.append((lab, m[0] if m else None))
# door adjacency: connect faces near door point
doors=[]
for d in lay['doors']:
    p=R(Point(d['at']))
    near=[(f.area,f) for f in faces if f.boundary.distance(p)<0.35]
    near.sort(reverse=True)
    fs=[f for _,f in near[:2]]
    doors.append((d,p,fs))
# identify face -> label
def face_label(f):
    for lab,ff in labels:
        if ff is f: return lab
    return None
# unit connectivity
import collections
for u in range(6):
    ulabs=[(lab,f) for lab,f in labels if lab.get('unit')==u and f is not None and lab['type']!='balcony']
    faces_u=[f for _,f in ulabs]
    adj=collections.defaultdict(set)
    for d,p,fs in doors:
        if len(fs)==2 and fs[0] in faces_u and fs[1] in faces_u:
            adj[fs[0]].add(fs[1]); adj[fs[1]].add(fs[0])
    # entrance: door connecting unit face to corridor face
    ent=0
    for d,p,fs in doors:
        if d['kind']=='entrance':
            labs=[face_label(f) for f in fs]
            if any(l and l.get('unit')==u for l in labs) and any(l and l['type']=='corridor' and 'unit' not in l for l in labs):
                ent+=1
    # BFS
    if faces_u:
        seen={faces_u[0]}; stack=[faces_u[0]]
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        conn = len(seen)==len(faces_u)
    else: conn=False
    print('unit %d rooms %d connected %s entrance %d'%(u,len(faces_u),conn,ent))
# corridor to staircase
corr_faces=[f for lab,f in labels if lab['type']=='corridor' and 'unit' not in lab and f is not None]
for i,c in enumerate(b.CORESR):
    reach=False
    for d,p,fs in doors:
        if any(f in corr_faces for f in fs) and any(f.boundary.distance(c)<0.01 or c.contains(p) or c.boundary.distance(p)<0.3 for f in fs):
            reach=True
    print('staircase/core %d door-reach %s'%(i,reach))
