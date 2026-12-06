import json,sys,math
sys.path.insert(0,'/home/agent/work/s')
from conv import convert,cpoly
from inp import D
from rot import toL
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points
L=json.load(open(sys.argv[1]))
rooms,polys,WU,C,O,I=convert(L,False)
for i,p in enumerate(polys):
    if not any(r['poly'] is p for r in rooms): print('unlabelled',round(p.area,2),[round(a,2) for a in toL(p.representative_point().coords[0])])
def room_at(pt):
    for k,r in enumerate(rooms):
        if r['poly'].buffer(0.02).contains(pt): return k
    return None
# doors
edges=[]
nd=len(rooms)
G={k:set() for k in range(nd)}; G['stair']=set()
for d in L['doors']:
    p=Point(d['at']); best=None
    for w in L['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(p)<=w['thickness']/2+1e-6:
            # find segment direction
            pts=w['path']
            for a,b in zip(pts,pts[1:]):
                s=LineString([a,b])
                if s.distance(p)<=w['thickness']/2+1e-6: best=(w,a,b)
    if best is None: print('DOOR NOT IN WALL',toL(d['at'])); continue
    w,a,b=best; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n;dy/=n
    off=w['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        for along in (-d['width']/2+0.02,0,d['width']/2-0.02):
            q=Point(p.x+dx*along+sg*(-dy)*off,p.y+dy*along+sg*dx*off)
            k=room_at(q)
            if k is None and C.buffer(0.05).contains(q): k='stair'
            sides.append(k)
    s1=set(sides[:3]); s2=set(sides[3:])
    tag=[rooms[k]['type'][:4]+str(rooms[k].get('unit','P')) if k!='stair' and k is not None else str(k) for k in sides]
    if len(s1)!=1 or len(s2)!=1 or None in s1|s2: print('DOOR PROBLEM',[round(x,2) for x in toL(d['at'])],d['kind'],tag)
    else:
        a1=s1.pop();a2=s2.pop();G.setdefault(a1,set()).add(a2);G.setdefault(a2,set()).add(a1)
        u1=rooms[a1].get('unit') if a1!='stair' else None; u2=rooms[a2].get('unit') if a2!='stair' else None
        if d['kind']=='entrance' and not ((u1 is None)!=(u2 is None)): print('ENTRANCE wrong',tag)
        if d['kind']=='room' and (u1!=u2): print('ROOM DOOR between units',tag)
# open adjacency (zero walls): rooms sharing boundary length>0.3 in same unit
for i in range(nd):
    for j in range(i+1,nd):
        inter=rooms[i]['poly'].intersection(rooms[j]['poly'])
        if inter.length>0.3:
            if rooms[i].get('unit')!=rooms[j].get('unit'): print('OPEN BETWEEN UNITS',i,j)
            G[i].add(j);G[j].add(i)
# reachability
start=[k for k in range(nd) if 'unit' not in rooms[k]]+['stair']
seen=set(start);st=list(start)
while st:
    x=st.pop()
    for y in G.get(x,()):
        if y not in seen: seen.add(y);st.append(y)
for k in range(nd):
    if k not in seen: print('UNREACHABLE',rooms[k]['type'],rooms[k].get('unit'))
# core contacts
for c in D['cores']:
    cp=cpoly(c['polygon'])
    for r in rooms:
        if 'unit' in r and r['poly'].distance(cp)<0.02: print('UNIT TOUCHES CORE',c['type'],r['type'],r['unit'])
# room widths
for r in rooms:
    p=r['poly']; mrr=p.minimum_rotated_rectangle; xs=mrr.exterior.coords
    e=[math.dist(xs[i],xs[i+1]) for i in range(2)]
    if min(e)<1.6 and r['type'] not in ('corridor',): print('narrow',r['type'],r.get('unit'),round(min(e),2),round(r['area'],1))
cov=unary_union([r['poly'] for r in rooms]+[C.intersection(O),WU.intersection(O),O.difference(I)]).area/O.area
print('coverage',round(cov,4))
