import sys; sys.path.insert(0,'s')
from tool import *
J=json.load(open('layout.json'))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): res=check(J,'/tmp/x.png')
sp=[(s,l) for s,l in res if l]
def name(l): return f"{l['type']}{l.get('unit','P')}@{l['at'][0]:.0f},{l['at'][1]:.0f}"
def which(p):
    for s,l in sp:
        if s.contains(Point(p)): return name(l)
    return None
edges=[]
P=Polygon(D['outline'])
for d in J['doors']:
    p=Point(d['at']); best=None
    for w in J['walls']:
        ls=LineString(w['path']); dist=ls.distance(p)
        if dist<=w['thickness']/2+0.01 and (best is None or dist<best[0]): best=(dist,w,ls)
    if best is None: print('door not in wall',d); continue
    _,w,ls=best
    # direction at nearest point
    t=ls.project(p); a=ls.interpolate(max(t-0.05,0)); b=ls.interpolate(min(t+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.08
    sides=[]
    for k in (-d['width']/2+0.05,0,d['width']/2-0.05):
        cx,cy=p.x+dx/n*k,p.y+dy/n*k
        sides.append((which((cx+nx*off,cy+ny*off)),which((cx-nx*off,cy-ny*off))))
    print(d['kind'],sides[1], 'OK' if len(set(sides))==1 else 'EDGE '+str(sides))
    edges.append(sides[1])
# zero-wall adjacency
for s1,l1 in sp:
    for s2,l2 in sp:
        if id(s1)<id(s2) and s1.distance(s2)<0.01 and s1.buffer(0.01).intersection(s2).area>0.005:
            edges.append((name(l1),name(l2))); print('open',name(l1),name(l2))
# reachability
G={}
for a,b in edges:
    G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
st=[name(l) for s,l in sp if 'unit' not in l]; seen=set(st)
while st:
    x=st.pop()
    for y in G.get(x,()):
        if y and y not in seen: seen.add(y); st.append(y)
print('unreached',[name(l) for s,l in sp if name(l) not in seen])
