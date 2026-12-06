import json, math
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import design as d
from framework import *

rooms=[r for r in d.rooms if r['poly'] is not None]
# index rooms by unit
def room_name(r):
    l=r['label']; return (l.get('unit'),l['type'])
# adjacency via doors: find rooms whose boundary near door point
adj={}
def add(a,b):
    adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
names=[room_name(r) for r in rooms]
for dr in d.doors:
    pt=Point(dr['at'])
    near=[]
    for r in rooms:
        if r['poly'].boundary.distance(pt)<0.2:
            near.append(room_name(r))
    near=list(set(near))
    for i in range(len(near)):
        for j in range(i+1,len(near)):
            add(near[i],near[j])
# open boundaries (th=0 walls): connect rooms on both sides
for path,th in d.walls:
    if th>0: continue
    ls=LineString(path)
    # sample along the line, find rooms on both sides
    L=ls.length
    for f in (0.2,0.5,0.8):
        p=ls.interpolate(f*L)
        # normal
        p2=ls.interpolate(min(L,f*L+0.05))
        dx,dy=p2.x-p.x,p2.y-p.y; n=math.hypot(dx,dy)
        if n<1e-9: continue
        nx,ny=-dy/n,dx/n
        sides=[]
        for sgn in (1,-1):
            q=Point(p.x+sgn*nx*0.15,p.y+sgn*ny*0.15)
            for r in rooms:
                if r['poly'].covers(q): sides.append(room_name(r)); break
        if len(sides)==2 and sides[0]!=sides[1]:
            add(sides[0],sides[1])

# unit connectivity
from collections import defaultdict
byunit=defaultdict(list)
for n in names:
    if n[0] is not None: byunit[n[0]].append(n)
print('=== unit connectivity ===')
for u,ns in sorted(byunit.items()):
    ns=set(ns)
    start=next(iter(ns)); seen={start}; stack=[start]
    while stack:
        x=stack.pop()
        for y in adj.get(x,[]):
            if y in ns and y not in seen: seen.add(y); stack.append(y)
    cut=ns-seen
    print('unit',u,'rooms',len(ns),'connected',len(seen),'CUT' if cut else 'OK', cut if cut else '')
# entrance into public
print('=== entrances ===')
for dr in d.doors:
    if dr['kind']!='entrance': continue
    pt=Point(dr['at']); near=[]
    for r in rooms:
        if r['poly'].boundary.distance(pt)<0.2: near.append(room_name(r))
    print('entrance near',set(near))
