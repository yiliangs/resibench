import json, sys, math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, nearest_points
import geom

def analyze(layout):
    walls=layout['walls']; doors=layout['doors']; labels=layout['labels']
    sp=geom.spaces(walls,layout['facade'])
    def space_of(pt):
        for i,p in enumerate(sp):
            if p.contains(pt): return i
        return None
    lab={}
    for l in labels:
        i=space_of(Point(l['at']))
        if i is not None: lab[i]=l
    # wall segments
    segs=[]
    for w in walls:
        pts=w['path']; t=w['thickness']
        for a,b in zip(pts[:-1],pts[1:]):
            segs.append((a,b,t))
    adj={i:set() for i in range(len(sp))}
    door_info=[]
    for d in doors:
        x,y=d['at']; pt=Point(x,y)
        best=None;bd=1e9
        for a,b,t in segs:
            ls=LineString([a,b]); dist=ls.distance(pt)
            if dist<bd: bd=dist;best=(a,b,t,ls)
        a,b,t,ls=best
        on = bd<=t/2+0.02
        # perpendicular
        dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
        nx=-dy/L; ny=dx/L
        off=t/2+0.06
        p1=Point(x+nx*off,y+ny*off); p2=Point(x-nx*off,y-ny*off)
        s1=space_of(p1); s2=space_of(p2)
        if s1 is not None and s2 is not None and s1!=s2:
            adj[s1].add(s2); adj[s2].add(s1)
        door_info.append((d['kind'],d.get('width'),round(bd,3),on,s1,s2,
                          lab.get(s1,{}).get('type'),lab.get(s2,{}).get('type'),
                          lab.get(s1,{}).get('unit'),lab.get(s2,{}).get('unit')))
    # open-plan: merge spaces across zero-thickness walls
    for a,b,t in segs:
        if t==0:
            dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
            nx=-dy/L; ny=dx/L
            mx=(a[0]+b[0])/2; my=(a[1]+b[1])/2
            s1=space_of(Point(mx+nx*0.05,my+ny*0.05)); s2=space_of(Point(mx-nx*0.05,my-ny*0.05))
            if s1 is not None and s2 is not None and s1!=s2:
                adj[s1].add(s2); adj[s2].add(s1)
    print('=== doors (kind,width,dist_to_wall,on_wall,spaceA,spaceB,typeA,typeB,unitA,unitB) ===')
    for di in door_info: print('  ',di)
    # connectivity per unit
    print('=== connectivity ===')
    from collections import defaultdict, deque
    unit_spaces=defaultdict(list)
    for i,l in lab.items():
        if l.get('unit') is not None: unit_spaces[l['unit']].append(i)
    for u,ss in unit_spaces.items():
        # entrance spaces: those adjacent via entrance door to corridor/stair
        seen=set(); 
        for s in ss:
            if s in seen: continue
            comp=set(); q=deque([s]); seen.add(s)
            while q:
                c=q.popleft(); comp.add(c)
                for n in adj[c]:
                    if n in ss and n not in seen:
                        seen.add(n); q.append(n)
            if len(comp)>1 or len(ss)>1:
                pass
        # report components
        seen=set(); comps=[]
        for s in ss:
            if s in seen: continue
            comp=set(); q=deque([s]); seen.add(s)
            while q:
                c=q.popleft(); comp.add(c)
                for n in adj[c]:
                    if n in ss and n not in seen:
                        seen.add(n); q.append(n)
            comps.append(comp)
        types=[lab[s]['type'] for s in ss]
        print(f'unit {u}: {len(ss)} rooms, {len(comps)} door-connected components')
        if len(comps)>1:
            for c in comps: print('   comp:',[lab[s]['type'] for s in c])
    # rooms without any door
    print('=== spaces with no door ===')
    for i,l in lab.items():
        if not adj[i]:
            print('  ',l['type'],l.get('unit'),round(sp[i].area,2))

if __name__=='__main__':
    analyze(json.loads(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json').read()))
