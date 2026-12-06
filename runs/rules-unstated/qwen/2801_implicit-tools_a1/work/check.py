import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import strtree
from scipy import ndimage
from geom import OUT, CORES, DATA, to_frame

RES = 0.03
lay = json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout_raw.json'))
F = lay['facade']

minx,miny,maxx,maxy = OUT.bounds
nx = int(np.ceil((maxx-minx)/RES))+1
ny = int(np.ceil((maxy-miny)/RES))+1
xs = minx + (np.arange(nx)+0.5)*RES
ys = miny + (np.arange(ny)+0.5)*RES
XX,YY = np.meshgrid(xs,ys)
pts = np.column_stack([XX.ravel(),YY.ravel()])

import shapely
in_outline = shapely.contains_xy(OUT, pts[:,0], pts[:,1]).reshape(ny,nx)

facade_band = OUT.difference(OUT.buffer(-F, join_style=2))
solid = facade_band
wall_polys=[]
for w in lay['walls']:
    if w['thickness']<=0: continue
    ls = LineString(w['path'])
    wp = ls.buffer(w['thickness']/2.0, cap_style=2, join_style=2)
    wall_polys.append(wp)
    solid = solid.union(wp)
for cp in CORES:
    solid = solid.union(cp)
solid = solid.intersection(OUT)

in_solid = shapely.contains_xy(solid, pts[:,0], pts[:,1]).reshape(ny,nx)
# zero-thickness walls separate spaces (open plan) but take no area
zero_mask = np.zeros((ny,nx),bool)
for w in lay['walls']:
    if w['thickness']<=0:
        zp = LineString(w['path']).buffer(RES*0.6, cap_style=2, join_style=2)
        zero_mask |= shapely.contains_xy(zp, pts[:,0], pts[:,1]).reshape(ny,nx)
in_solid = in_solid | zero_mask
free = in_outline & ~in_solid

lab_idx, n = ndimage.label(free)
# map labels
def cell_of(p):
    i = int((p[1]-miny)/RES); j = int((p[0]-minx)/RES)
    return i,j
areas = np.bincount(lab_idx.ravel(), minlength=n+1)*RES*RES
label_info=[]
comp_of_label={}
for L in lay['labels']:
    i,j = cell_of(L['at'])
    c = lab_idx[i,j]
    comp_of_label[id(L)] = c
    label_info.append((L, c, areas[c] if c>0 else 0.0))

# per unit net
unit_area={}
unit_rooms={}
for L,c,a in label_info:
    u=L.get('unit')
    if u is None: continue
    unit_area[u]=unit_area.get(u,0)+a
    unit_rooms.setdefault(u,[]).append((L['type'],round(a,2)))

# unlabeled free components
labeled_comps=set(c for _,c,_ in label_info if c>0)
unused=[(c,round(areas[c],2)) for c in range(1,n+1) if c not in labeled_comps and areas[c]>0.05]

# coverage
core_area=sum(cp.area for cp in CORES)
wall_area=solid.area
covered = sum(a for _,c,a in label_info if c>0) + solid.area
print('plate %.2f'%OUT.area)
print('coverage %.2f%%'%(100*covered/OUT.area))
print('solid(walls+facade+cores) %.2f'%solid.area)
for u in sorted(unit_area):
    print('unit',u,'net %.2f'%unit_area[u], 'target 113', 'rooms:',unit_rooms[u])
print('public corridor areas:', [round(a,2) for L,c,a in label_info if L.get('unit') is None])
print('unused comps:', unused[:20], 'total unused %.2f'%sum(a for _,a in unused))
# labels that landed in solid (c==0)
bad=[L['at'] for L,c,a in label_info if c==0]
print('labels in solid:', bad)

# connectivity with doors open
free2 = free.copy()
for d in lay['doors']:
    p=np.array(d['at']); w=d['width']
    # find wall direction: nearest wall segment
    best=None;bd=1e9
    for wl in lay['walls']:
        path=wl['path']
        for k in range(len(path)-1):
            a=np.array(path[k]);b=np.array(path[k+1])
            ab=b-a;ln=np.linalg.norm(ab)
            if ln<1e-9:continue
            t=np.clip((p-a)@ab/ln**2,0,1)
            proj=a+t*ab;dist=np.linalg.norm(p-proj)
            if dist<bd:bd=dist;best=(a,b,ln)
    if best is None:continue
    a,b,ln=best;dirv=(b-a)/ln;normal=np.array([-dirv[1],dirv[0]])
    # oriented box: along dirv width w, across normal thickness 0.6
    ctr=p
    corners=[ctr+dirv*(w/2)+normal*0.35, ctr+dirv*(w/2)-normal*0.35,
             ctr-dirv*(w/2)-normal*0.35, ctr-dirv*(w/2)+normal*0.35]
    poly=Polygon(corners)
    mask=shapely.contains_xy(poly, pts[:,0], pts[:,1]).reshape(ny,nx)
    free2 |= (mask & in_outline)
lab2,n2=ndimage.label(free2)
# each unit's rooms should share one component
for u in sorted(unit_rooms):
    comps=set()
    for L,c,a in label_info:
        if L.get('unit')==u:
            i,j=cell_of(L['at']);comps.add(lab2[i,j])
    print('unit',u,'connectivity comps:',comps)
