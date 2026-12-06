import json,sys,math; sys.path.insert(0,'tools')
from emu import *
L=json.load(open(sys.argv[1]))
res,unl,polys=assign(L)
idx={}
for lab,hit,pg in res:
    if hit is not None: idx[hit]=lab
def space_at(pt):
    p=Point(pt)
    for i,pg in enumerate(polys):
        if pg.distance(p)<1e-6 and pg.contains(p): return i
    for t,c in CORES:
        if c.contains(p): return t
    return None
def name(i):
    if isinstance(i,str) or i is None: return str(i)
    l=idx.get(i); return f"{l['type']}{'/u'+str(l['unit']) if l and 'unit' in l else '/pub'}" if l else f"UNLAB{i}"
G={}
for d in L['doors']:
    p=Point(d['at']); best=None
    for w in L['walls']:
        ls=LineString(w['path']); dist=ls.distance(p)
        if dist<max(w['thickness'],0.05)/2+0.02 and (best is None or dist<best[0]): best=(dist,w,ls)
    if best is None: print('DOOR NOT IN WALL',d); continue
    _,w,ls=best
    s=ls.project(p); a=ls.interpolate(max(0,s-0.05)); b=ls.interpolate(min(ls.length,s+0.05))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.08
    s1=space_at((p.x+nx*off,p.y+ny*off)); s2=space_at((p.x-nx*off,p.y-ny*off))
    # check door span clear on both sides
    ok=True
    for k in (-1,1):
        q=ls.interpolate(min(max(0,s+k*(d['width']/2-0.02)),ls.length))
        for sg in (1,-1):
            if space_at((q.x+sg*nx*off,q.y+sg*ny*off)) not in (s1 if sg==1 else s2,): ok=False
    print(d['kind'],d['at'],name(s1),'<->',name(s2),'' if ok else 'SPAN-PROBLEM')
    G.setdefault(s1,set()).add(s2); G.setdefault(s2,set()).add(s1)
# zero-thickness adjacency within units
for i,pi in enumerate(polys):
    for j,pj in enumerate(polys):
        if i<j and i in idx and j in idx and pi.buffer(0.01).intersection(pj.buffer(0.01)).area>0.005:
            if idx[i].get('unit')==idx[j].get('unit') and 'unit' in idx[i]:
                G.setdefault(i,set()).add(j); G.setdefault(j,set()).add(i)
# reachability from public corridors
start=[i for i in idx if 'unit' not in idx[i]]
seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in G.get(x,()):
        if y not in seen and not isinstance(y,str) and y is not None: seen.add(y); st.append(y)
for i in idx:
    if i not in seen: print('UNREACHABLE',name(i),idx[i]['at'])
# public corridors touching stairs
for i in start:
    for t,c in CORES:
        if t=='staircase' and polys[i].distance(c)<0.02: print('corridor',idx[i]['at'],'touches staircase')
# unit rooms touching cores
for i,l in idx.items():
    if 'unit' in l:
        for t,c in CORES:
            if polys[i].distance(c)<0.005: print('UNIT ROOM TOUCHES CORE',name(i),l['at'],t)
# units touching other units directly
for i,li in idx.items():
    for j,lj in idx.items():
        if i<j and li.get('unit')!=lj.get('unit') and polys[i].distance(polys[j])<0.005: print('UNITS TOUCH',name(i),li['at'],name(j),lj['at'])
