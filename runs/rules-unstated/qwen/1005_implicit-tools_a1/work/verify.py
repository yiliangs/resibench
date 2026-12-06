import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import collections

data = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
cores=[]
for core in data['cores']:
    poly=core['polygon']
    p=Polygon(poly['exterior'],poly.get('holes',[])) if isinstance(poly,dict) else Polygon(poly)
    cores.append(p)
cores_u=unary_union(cores)
fac=L['facade']
inner=outline.buffer(-fac, join_style=2)

# coordinate precision check
def chk(pts):
    for p in pts:
        for t in p:
            assert abs(t-round(t,2))<1e-9, ('precision',p)
for w in L['walls']:
    chk(w['path']); assert 0<=w['thickness']<=0.45, w
for d in L['doors']: chk([d['at']])
for l in L['labels']: chk([l['at']])
assert fac<=0.45

wg=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
walls_u=unary_union(wg)
usable=inner.difference(cores_u).difference(walls_u)
faces=[f for f in polygonize(unary_union([usable.boundary]+zl)) if usable.contains(f.representative_point())]
def face_at(p):
    pt=Point(p)
    for f in faces:
        if f.contains(pt): return f
    return None

unit_net={}; used={}; noface=[]; counts=collections.defaultdict(lambda:collections.Counter())
for l in L['labels']:
    f=face_at(l['at'])
    if f is None: noface.append(l); continue
    counts[l.get('unit')][l['type']]+=1
    if id(f) not in used:
        used[id(f)]=f
        if l.get('unit') is not None:
            unit_net[l['unit']]=unit_net.get(l['unit'],0)+f.area
unused=[f for f in faces if id(f) not in used]
cov=(outline.area-sum(f.area for f in unused))/outline.area*100
print('labels with no face:', noface)
print('NET', {k:round(v,2) for k,v in sorted(unit_net.items())}, 'targets {0:53,1:90,2:72}')
print('coverage %', round(cov,2))
print('unused area', round(sum(f.area for f in unused),2))
for u in (0,1,2):
    c=counts[u]; rooms=c['living']+c['bedroom']+0.5*c['kitchen']
    print('unit',u,'room convention',rooms,'types',dict(c))
print('public corridor types', dict(counts[None]))

# demising: no unit face may touch a core
viol=[]
for l in L['labels']:
    if l.get('unit') is None: continue
    f=face_at(l['at'])
    if f is None: continue
    for i,core in enumerate(cores):
        if f.distance(core)<1e-6:
            viol.append((l['type'],l['unit'],data['cores'][i]['type']))
print('demising violations', viol)

# door connectivity in xy
idx={id(f):i for i,f in enumerate(faces)}
def side(p, wall_dir, sgn):
    # perpendicular offset
    dx,dy=wall_dir; n=(-dy,dx); import math
    ln=math.hypot(*n); n=(n[0]/ln,n[1]/ln)
    q=(p[0]+sgn*0.25*n[0], p[1]+sgn*0.25*n[1])
    f=face_at(q); return idx[id(f)] if f else None
adj=collections.defaultdict(set)
bad=[]
for d in L['doors']:
    p=d['at']; w=d['width']
    # find wall containing p to get direction
    best=None
    for wl in L['walls']:
        ls=LineString(wl['path'])
        if ls.distance(Point(p))<0.02:
            # direction at nearest point
            t=ls.project(Point(p)); pa=ls.interpolate(max(0,t-0.1)); pb=ls.interpolate(min(ls.length,t+0.1))
            best=(pb.x-pa.x,pb.y-pa.y); break
    if best is None: bad.append(('nowall',p)); continue
    f1=side(p,best,1); f2=side(p,best,-1)
    if f1 is None or f2 is None or f1==f2: bad.append((p,f1,f2)); continue
    adj[f1].add(f2); adj[f2].add(f1)
for z in zl:
    touch=[i for i,f in enumerate(faces) if f.boundary.intersection(z).length>0.05]
    for i in touch:
        for j in touch:
            if i!=j: adj[i].add(j)
print('bad doors', bad)
lab_idx=[idx[id(face_at(l['at']))] if face_at(l['at']) else None for l in L['labels']]
pub=set(lab_idx[i] for i,l in enumerate(L['labels']) if l['type']=='corridor' and l.get('unit') is None)
stair=cores[2]
print('public touches stair', any(faces[i].distance(stair)<1e-6 for i in pub))
ent={}
for d in L['doors']:
    if d['kind']!='entrance': continue
    p=d['at']
    for wl in L['walls']:
        ls=LineString(wl['path'])
        if ls.distance(Point(p))<0.02:
            t=ls.project(Point(p)); pa=ls.interpolate(max(0,t-0.1)); pb=ls.interpolate(min(ls.length,t+0.1))
            dr=(pb.x-pa.x,pb.y-pa.y); break
    for s in (1,-1):
        f=side(p,dr,s)
        if f is not None:
            us=[L['labels'][k].get('unit') for k in range(len(L['labels'])) if lab_idx[k]==f and L['labels'][k].get('unit') is not None]
            if us: ent[us[0]]=f
for u in (0,1,2):
    seen=set(); st=[ent.get(u)]
    while st:
        x=st.pop()
        if x in seen or x is None: continue
        seen.add(x); st.extend(adj[x]-seen)
    miss=[L['labels'][k]['type'] for k in range(len(L['labels'])) if L['labels'][k].get('unit')==u and lab_idx[k] not in seen]
    print('unit',u,'unreachable',miss)
print('VALID')
