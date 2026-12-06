import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from check import convert, load, O, D, CORES
import numpy as np

L=load(); C=convert(L)
spaces=C['spaces']; labels=L['labels']
own={}
for lb in labels:
    pt=Point(lb['at'])
    for i,s in enumerate(spaces):
        if s.contains(pt): own[i]=lb; break
coreU=C['coreU']
print('--- contacts (<0.02 m) ---')
for i,s in enumerate(spaces):
    lb=own.get(i)
    if lb is None: continue
    u=lb.get('unit')
    if u is None: continue
    for j,c in enumerate(CORES):
        d=s.distance(c)
        if d<0.02:
            inter=s.buffer(0.02).intersection(c)
            print(f'  unit{u} {lb["type"]} | core{j} {D["cores"][j]["type"]}: {d:.4f} len~{inter.area/0.04:.2f}')
    for k,t in enumerate(spaces):
        if k==i: continue
        lb2=own.get(k)
        if lb2 is None: continue
        u2=lb2.get('unit')
        if u2==u: continue
        d=s.distance(t)
        if d<0.02:
            print(f'  unit{u} {lb["type"]} | {("pub" if u2 is None else "unit"+str(u2))} {lb2["type"]}: {d:.4f}')
print('--- acute corners (<20 deg) in bedrooms/living/kitchen ---')
for i,s in enumerate(spaces):
    lb=own.get(i)
    if lb is None or lb['type'] not in ('bedroom','living','kitchen'): continue
    cs=list(s.exterior.coords)[:-1]
    n=len(cs)
    for a in range(n):
        p0=np.array(cs[(a-1)%n]); p1=np.array(cs[a]); p2=np.array(cs[(a+1)%n])
        v1=p0-p1; v2=p2-p1
        l1=np.linalg.norm(v1); l2=np.linalg.norm(v2)
        if l1<0.1 or l2<0.1: continue
        ang=math.degrees(math.acos(max(-1,min(1,float(v1@v2)/(l1*l2)))))
        if ang<20: print(f'  unit{lb.get("unit")} {lb["type"]} corner {ang:.1f} at {tuple(round(x,2) for x in cs[a])} edges {l1:.2f},{l2:.2f}')
print('--- wall end gaps ---')
wl=[LineString(w['path']) for w in L['walls']]
wallsU=C['wallU']; fac=C['facade']
block=unary_union([wallsU,fac,coreU])
for i,w in enumerate(L['walls']):
    for end in (w['path'][0], w['path'][-1]):
        p=Point(end)
        if block.buffer(0.001).contains(p): continue
        # distance to other blockers
        others=unary_union([wallsU.difference(wl[i].buffer(w['thickness']/2+0.001,cap_style=2,join_style=2)), fac, coreU])
        d=others.distance(p)
        if d>0.02: print(f'  wall{i} end {end} gap {d:.3f}')
