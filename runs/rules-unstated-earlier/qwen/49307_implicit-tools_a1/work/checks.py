import json, sys
from geom import *
from eval import build, evaluate
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from shapely import STRtree
import numpy as np

layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
r=evaluate(layout,verbose=False)
polys=r['polys']; facade_band=r['facade_band']
tree=STRtree(polys)
core_union=unary_union([Polygon(c.exterior.coords) for c in CORES])

def poly_at(pt):
    for i in tree.query(pt):
        if polys[i].covers(pt): return i
    return None

# map poly -> label key
pkey={}
for lab in layout['labels']:
    i=poly_at(Point(lab['at']))
    if i is not None: pkey[i]=(lab['type'],lab.get('unit'))

def wall_for_door(d):
    p=np.array(d['at']); best=None
    for w in layout['walls']:
        path=np.array(w['path']); t=w['thickness']
        for a,b in zip(path[:-1],path[1:]):
            ab=b-a; L=np.linalg.norm(ab)
            if L<1e-9: continue
            u=ab/L; rel=p-a; proj=float(rel@u)
            if proj<-0.05 or proj>L+0.05: continue
            perp=rel-proj*u; dist=np.linalg.norm(perp)
            if dist<=t/2+0.06:
                if best is None or dist<best[0]:
                    best=(dist,u,np.array([-u[1],u[0]]),t)
    return best

# door graph
edges=[]; door_info=[]
for d in layout['doors']:
    wf=wall_for_door(d)
    if wf is None:
        door_info.append((d,'NO WALL')); continue
    dist,u,nrm,t=wf
    p=np.array(d['at'])
    off=t/2+0.12
    ia=poly_at(Point(p+nrm*off)); ib=poly_at(Point(p-nrm*off))
    ca = core_union.covers(Point(p+nrm*off)); cb=core_union.covers(Point(p-nrm*off))
    door_info.append((d,('poly',ia,pkey.get(ia)),('poly',ib,pkey.get(ib)),('core',ca,cb)))
    nodes=[]
    if ia is not None: nodes.append(('p',ia))
    elif ca: nodes.append(('core',))
    if ib is not None: nodes.append(('p',ib))
    elif cb: nodes.append(('core',))
    if len(nodes)==2 and nodes[0]!=nodes[1]:
        edges.append((nodes[0],nodes[1],d['kind']))

# connectivity union-find
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
for a,b,k in edges: union(a,b)

print('=== DOORS ===')
for item in door_info:
    print(' ',item[0]['kind'],item[0]['at'],'->',item[1:])

# unit entrance check: each unit has entrance door connecting unit space to corridor/public or core
print('=== ENTRANCE / CONNECTIVITY ===')
units=sorted(set(lab['unit'] for lab in layout['labels'] if 'unit' in lab))
public_nodes=[('p',i) for i,k in pkey.items() if k==('corridor',None)]
for u in units:
    unodes=[('p',i) for i,k in pkey.items() if k[1]==u]
    # entrance doors of this unit
    ent=[(a,b) for a,b,k in edges if k=='entrance' and ((a in unodes) or (b in unodes))]
    ok_ent=False
    for a,b in ent:
        other = b if a in unodes else a
        if other==('core',) or other in public_nodes or (other[0]=='p' and pkey.get(other)==('corridor',None)):
            ok_ent=True
    # all unit rooms connected to entrance node?
    ent_nodes=set()
    for a,b in ent:
        if a in unodes: ent_nodes.add(a)
        if b in unodes: ent_nodes.add(b)
    reachable=all(any(find(n)==find(e) for e in ent_nodes) for n in unodes) if ent_nodes else False
    print(f'  unit {u}: entrance_ok={ok_ent} all_rooms_reachable={reachable} spaces={len(unodes)}')

# windows
print('=== WINDOWS (facade contact) ===')
outline_ext=OUTLINE.exterior
for i,k in pkey.items():
    typ,u=k
    if typ in ('living','bedroom','kitchen'):
        p=polys[i]
        # length of room boundary close to outline
        near=p.boundary.intersection(outline_ext.buffer(facade_band and layout['facade']+0.02))
        L=near.length
        print(f'  unit {u} {typ:8s} area={p.area:6.2f} facade_len={L:5.2f} {"OK" if L>0.7 else "NO WINDOW"}')

# room counts
print('=== ROOM COUNTS ===')
for u in units:
    rooms=DATA['programme'][u]['rooms']
    cnt={}
    for i,k in pkey.items():
        if k[1]==u: cnt[k[0]]=cnt.get(k[0],0)+1
    need_bed=int(round(rooms-1.5))
    ok = cnt.get('living',0)==1 and cnt.get('bedroom',0)==need_bed and cnt.get('kitchen',0)==1
    print(f'  unit {u}: {cnt} need_bed={need_bed} {"OK" if ok else "BAD"}')

# min room areas
print('=== SMALL ROOMS ===')
for i,k in pkey.items():
    if polys[i].area<4.0 and k[0] not in ('corridor',):
        print('  small',k,round(polys[i].area,2))
