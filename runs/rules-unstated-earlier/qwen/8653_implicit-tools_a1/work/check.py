import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from geom import INP, OUT, poly_local, to_local

LAY = json.load(open('/home/agent/work/layout.json'))
F = LAY['facade']
inner = OUT.buffer(-F, join_style=2)
cores = [poly_local(c['polygon']) for c in INP['cores']]
# work in GLOBAL for fidelity to rounded output
cores_g = [Polygon(c['polygon']) if not isinstance(c['polygon'],dict) else Polygon(c['polygon']['exterior'],c['polygon'].get('holes',[])) for c in INP['cores']]
core_types = [c['type'] for c in INP['cores']]

bands=[]; zero=[]
for w in LAY['walls']:
    ls=LineString(w['path']); t=w['thickness']
    if t>0: bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    else: zero.append(ls)
wallband=unary_union(bands)
coreunion=unary_union(cores_g)
free = inner.difference(wallband).difference(coreunion)

# split free by zero lines
lines=[free.boundary] if free.geom_type=='Polygon' else [g.boundary for g in free.geoms]
# free may be MultiPolygon
def boundary_lines(g):
    if g.geom_type=='Polygon':
        return [g.exterior]+list(g.interiors)
    out=[]
    for p in g.geoms: out+= [p.exterior]+list(p.interiors)
    return out
bl=boundary_lines(free)
alllines=unary_union(bl+zero)
faces=[p for p in polygonize(alllines) if free.covers(p.representative_point())]
print('num faces', len(faces), 'free area', round(free.area,2))

# assign labels
def face_at(pt):
    P=Point(pt)
    for i,f in enumerate(faces):
        if f.covers(P): return i
    return None
lab_face={}
unlabeled=[]
for lab in LAY['labels']:
    i=face_at(lab['at'])
    if i is None:
        print('LABEL NOT IN ANY FACE:', lab); continue
    if i in lab_face: print('DUP LABEL face',i,lab_face[i],lab)
    lab_face[i]=lab
for i,f in enumerate(faces):
    if i not in lab_face: unlabeled.append((i,round(f.area,3)))
print('unlabeled faces (unused):', unlabeled, 'total', round(sum(a for _,a in unlabeled),2))

# net areas
net={}
for i,lab in lab_face.items():
    if 'unit' in lab and lab['type']!='balcony':
        net[lab['unit']]=net.get(lab['unit'],0)+faces[i].area
print('NET AREAS:')
for p in INP['programme']:
    u=p['unit_index']; got=net.get(u,0)
    print('  unit %d target %5.1f got %6.2f  err %+5.1f%%'%(u,p['net_area'],got,100*(got-p['net_area'])/p['net_area']))

# door adjacency
def wall_dir(pt):
    P=Point(pt); best=None;bd=1e9
    for w in LAY['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); d=ls.distance(P)
        if d<bd: bd=d;best=w
    if best is None or bd>0.2: return None,None
    ls=LineString(best['path'])
    # find segment containing projection
    proj=ls.project(P); ptl=ls.interpolate(proj)
    coords=list(best['path'])
    # direction from nearest segment
    seg=None;sd=1e9
    for a,b in zip(coords[:-1],coords[1:]):
        s=LineString([a,b]); dd=s.distance(P)
        if dd<sd: sd=dd;seg=(a,b)
    a,b=seg; dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy)
    perp=(-dy/n,dx/n)
    return perp,best['thickness']

adj=[]
for d in LAY['doors']:
    perp,t=wall_dir(d['at'])
    if perp is None:
        print('DOOR NOT ON WALL:',d); adj.append(None);continue
    off=t/2+0.03
    p1=Point(d['at'][0]+perp[0]*off, d['at'][1]+perp[1]*off)
    p2=Point(d['at'][0]-perp[0]*off, d['at'][1]-perp[1]*off)
    def side(P):
        for i,f in enumerate(faces):
            if f.covers(P): return ('face',i)
        for c,ct in zip(cores_g,core_types):
            if c.covers(P): return ('core',ct)
        return ('out',None)
    s1=side(p1);s2=side(p2)
    adj.append((s1,s2,d['kind']))
for a,d in zip(adj,LAY['doors']):
    if d['kind']=='entrance': print('ENTRANCE',d['at'],'->',a)

# connectivity per unit
from collections import defaultdict, deque
face_adj=defaultdict(set)
for a in adj:
    if a is None: continue
    s1,s2,k=a
    if s1[0]=='face' and s2[0]=='face':
        face_adj[s1[1]].add(s2[1]); face_adj[s2[1]].add(s1[1])
# open-plan zero walls connect the two faces they separate
for w in LAY['walls']:
    if w['thickness']>0: continue
    ls=LineString(w['path'])
    for frac in (0.25,0.5,0.75):
        p=ls.interpolate(frac,normalized=True)
        # direction
        coords=list(w['path']); seg=None;sd=1e9
        for a,b in zip(coords[:-1],coords[1:]):
            s=LineString([a,b]); dd=s.distance(p)
            if dd<sd: sd=dd;seg=(a,b)
        a,b=seg; dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy)
        if n==0: continue
        perp=(-dy/n,dx/n); off=0.02
        def sidef(P):
            for i,f in enumerate(faces):
                if f.covers(P): return i
            return None
        i1=sidef(Point(p.x+perp[0]*off,p.y+perp[1]*off))
        i2=sidef(Point(p.x-perp[0]*off,p.y-perp[1]*off))
        if i1 is not None and i2 is not None and i1!=i2:
            face_adj[i1].add(i2); face_adj[i2].add(i1)
print('UNIT CONNECTIVITY / ENTRANCE:')
for p in INP['programme']:
    u=p['unit_index']
    ufaces=[i for i,lab in lab_face.items() if lab.get('unit')==u]
    if not ufaces: print('  unit',u,'NO FACES');continue
    seen={ufaces[0]};q=deque([ufaces[0]])
    while q:
        x=q.popleft()
        for y in face_adj[x]:
            if y not in seen: seen.add(y);q.append(y)
    reach = seen>=set(ufaces)
    # entrance: any door of kind entrance touching a unit face and (corridor face or staircase core)
    ent=False
    for a in adj:
        if a is None: continue
        s1,s2,k=a
        if k!='entrance': continue
        for s,other in [(s1,s2),(s2,s1)]:
            if s[0]=='face' and s[1] in ufaces:
                if other[0]=='core' and other[1]=='staircase': ent=True
                if other[0]=='face' and lab_face.get(other[1],{}).get('type')=='corridor' and 'unit' not in lab_face.get(other[1],{}): ent=True
    print('  unit %d faces %d connected=%s entrance=%s'%(u,len(ufaces),reach,ent))

# stair access from public corridor
print('CORE DOORS:')
for a in adj:
    if a is None: continue
    s1,s2,k=a
    if s1[0]=='core' or s2[0]=='core':
        print('  ',s1,s2,k)
# public corridor faces
pub=[i for i,lab in lab_face.items() if lab['type']=='corridor' and 'unit' not in lab]
print('public corridor faces', [(i,round(faces[i].area,2)) for i in pub])
