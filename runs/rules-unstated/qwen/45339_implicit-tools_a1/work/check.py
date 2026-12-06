import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline'])
FAC=lay['facade']
core=Polygon(data['cores'][0]['polygon'])

inner=outline.buffer(-FAC, join_style=2)
facade_band=outline.difference(inner)

def wall_poly(w):
    th=w['thickness']
    if th<=0: return None
    ls=LineString(w['path'])
    return ls.buffer(th/2, cap_style=2, join_style=2)

wunion=unary_union([p for p in (wall_poly(w) for w in lay['walls']) if p])
obst=unary_union([facade_band,wunion,core])
spaces=outline.difference(obst)
polys=list(spaces.geoms) if isinstance(spaces,MultiPolygon) else [spaces]
# split by zero-thickness walls (open-plan separators)
from shapely.ops import split as shsplit
zero_lines=[LineString(w['path']) for w in lay['walls'] if w['thickness']<=0]
for zl in zero_lines:
    new=[]
    for p in polys:
        if p.intersects(zl):
            try:
                r=shsplit(p,zl)
                new.extend(list(r.geoms))
            except Exception:
                new.append(p)
        else:
            new.append(p)
    polys=new
polys=[p for p in polys if p.area>1e-6]
print('num spaces',len(polys))

# match labels
used={}
unit_area={0:0.0,1:0.0}
balc={0:0.0,1:0.0}
corridor_area=0.0
unmatched=[]
for lab in lay['labels']:
    pt=Point(lab['at'])
    found=None
    for i,p in enumerate(polys):
        if p.contains(pt):
            found=i;break
    if found is None:
        unmatched.append(lab); continue
    if found in used:
        print('DUP label space',found,used[found],lab)
    used[found]=lab
    a=polys[found].area
    ty=lab['type']; un=lab.get('unit')
    if ty=='balcony': balc[un]=balc.get(un,0)+a
    elif un is None: corridor_area+=a
    else: unit_area[un]=unit_area.get(un,0)+a
print('unmatched labels',unmatched)
unlabeled=[(i,round(p.area,3)) for i,p in enumerate(polys) if i not in used]
print('unlabeled spaces',unlabeled)
print('unit net areas',{k:round(v,2) for k,v in unit_area.items()})
print('balconies',{k:round(v,2) for k,v in balc.items()})
print('public corridor',round(corridor_area,2))
labeled_area=sum(polys[i].area for i in used)
obst_in=obst.intersection(outline).area
cov=(labeled_area+obst_in)/outline.area
print('coverage',round(cov*100,2),'%')
print('plate',round(outline.area,2))

# connectivity with doors
door_polys=[]
for d in lay['doors']:
    # find wall containing point
    pt=Point(d['at'])
    best=None;bd=1e9
    for w in lay['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        dist=ls.distance(pt)
        if dist<bd: bd=dist;best=w
    if best is None or bd>0.3:
        print('door not on wall',d,bd);continue
    ls=LineString(best['path'])
    # direction: project
    # get nearest segment direction
    coords=list(ls.coords)
    segdir=None
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b])
        if seg.distance(pt)<0.2:
            vec=np.array(b)-np.array(a);vec=vec/np.linalg.norm(vec);segdir=vec;break
    if segdir is None:
        vec=np.array(coords[1])-np.array(coords[0]);segdir=vec/np.linalg.norm(vec)
    c=np.array(d['at']);w=d['width'];th=best['thickness']+0.02
    perp=np.array([-segdir[1],segdir[0]])
    p1=c+segdir*w/2+perp*th/2
    p2=c+segdir*w/2-perp*th/2
    p3=c-segdir*w/2-perp*th/2
    p4=c-segdir*w/2+perp*th/2
    door_polys.append(Polygon([p1,p2,p3,p4]))
obst2=unary_union([facade_band,wunion,core]+door_polys)
# openings: subtract doors from walls only
obst_open=unary_union([facade_band, wunion.difference(unary_union(door_polys)), core])
sp2=outline.difference(obst_open)
polys2=list(sp2.geoms) if isinstance(sp2,MultiPolygon) else [sp2]
# build graph: spaces adjacent via door openings
# map original label spaces to polys2 by point
def space_of(pt):
    for i,p in enumerate(polys2):
        if p.contains(pt): return i
    return None
lab_space={}
for lab in lay['labels']:
    lab_space[lab['type']+str(lab.get('unit'))+str(lab['at'])]=space_of(Point(lab['at']))
# check each door connects two spaces
for d in lay['doors']:
    pt=Point(d['at'])
    # sample both sides
    nb=[]
    for i,p in enumerate(polys2):
        if p.distance(pt)<0.6: nb.append(i)
    # print(d['kind'],d['at'],nb)
print('spaces after doors',len(polys2))
# unit connectivity: all rooms of a unit in same component as entrance
from collections import defaultdict
comp=defaultdict(list)
for lab in lay['labels']:
    key=lab['type']+str(lab.get('unit'))+str(lab['at'])
    comp[lab.get('unit')].append((lab['type'],lab_space[key]))
for un,items in comp.items():
    print('unit',un,items)
