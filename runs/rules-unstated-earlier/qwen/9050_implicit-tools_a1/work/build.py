import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
ANG = 43.75
F = 0.30
outline_g = Polygon(D['outline'])
ol = affinity.rotate(outline_g, ANG, origin=(0,0))
minx, miny, maxx, maxy = ol.bounds
def L(g): return affinity.translate(affinity.rotate(g, ANG, origin=(0,0)), -minx, -miny)
def G(g): return affinity.rotate(affinity.translate(g, minx, miny), -ANG, origin=(0,0))
outline = L(outline_g)
usable = outline.buffer(-F)
cores=[]
for c in D['cores']:
    p=c['polygon']
    poly=Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append(L(poly))
core_solid=unary_union(cores)

c0,c1 = 8.0,9.34
xL,xR = 7.0,49.0
s1l,s1r = 14.41,18.87
s2l,s2r = 37.15,41.63
LtopR = 12.3
RtopL = 42.0
a,b = 20.6,32.7

walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def Lab(x,y,t,u=None): labels.append((x,y,t,u))
def Door(x,y,w,k): doors.append((x,y,w,k))

W([[xL,c0],[xR,c0]],0.2)
W([[xL,c1],[LtopR,c1]],0.2)
W([[s1r,9.7],[s2l,9.7]],0.2)
W([[RtopL,c1],[xR,c1]],0.2)
W([[xL,c0],[xL,c1]],0.2)
W([[xR,c0],[xR,c1]],0.2)
W([[s1l-0.075,c1],[s1l-0.075,14.39]],0.15)
W([[s1r+0.075,c1],[s1r+0.075,14.39]],0.15)
W([[s2l-0.075,c1],[s2l-0.075,15.39]],0.15)
W([[s2r+0.075,c1],[s2r+0.075,15.39]],0.15)
W([[LtopR,c1],[LtopR,14.39]],0.2)
W([[RtopL,c1],[RtopL,15.39]],0.2)
W([[xL,0.0],[xL,c0]],0.2)
W([[xR,0.0],[xR,c0]],0.2)
W([[a,0.0],[a,c0]],0.2)
W([[b,0.0],[b,c0]],0.2)
Lab(28.0,8.7,'corridor')

def bottom_unit(x0,x1,unit,facade,kitchen_w,bath_w,yA=5.3):
    xs=[x0]
    for wdt,typ in facade: xs.append(xs[-1]+wdt)
    xs[-1]=x1
    for xx in xs[1:-1]: W([[xx,0.0],[xx,yA]],0.1)
    W([[x0,yA],[x1,yA]],0.1)
    kx1=x0+kitchen_w; bx0=x1-bath_w
    W([[kx1,yA],[kx1,c0]],0.1)
    W([[bx0,yA],[bx0,c0]],0.1)
    for i,(wdt,typ) in enumerate(facade):
        cx=(xs[i]+xs[i+1])/2
        Lab(cx,4.2,typ,unit)
        dx=cx
        if typ=='dining': dx=min(cx, bx0-0.4, xs[-2]+0.3)
        Door(dx,yA,0.9 if typ in('living','dining') else 0.8,'room')
    Lab((x0+kx1)/2,6.6,'kitchen',unit)
    Lab((kx1+bx0)/2,6.6,'corridor',unit)
    Lab((bx0+x1)/2,6.6,'bathroom',unit)
    Door((kx1+bx0)/2,c0,1.0,'entrance')
    Door(kx1,6.65,0.8,'room')
    Door(bx0,6.65,0.8,'room')

bottom_unit(7.0,20.6,1,[(6.2,'living'),(3.7,'bedroom'),(3.7,'bedroom')],3.0,2.4)
bottom_unit(20.6,32.7,2,[(3.8,'bedroom'),(8.3,'living')],3.0,2.4)
bottom_unit(32.7,49.0,3,[(4.4,'living'),(5.6,'bedroom'),(3.6,'bedroom'),(2.7,'dining')],3.2,2.0)

# T2 unit5
def top_strip_unit(x0,x1,unit,rooms,strip_d=1.25,base=c1):
    ys=base+strip_d
    W([[x0,ys],[x1,ys]],0.1)
    xx=x0; centers=[]
    for wdt,typ in rooms:
        x1r=xx+wdt
        if xx>x0+0.01: W([[xx,ys],[xx,15.6]],0.1)
        Lab((xx+x1r)/2,(ys+14.6)/2,typ,unit)
        centers.append(((xx+x1r)/2,typ)); xx=x1r
    Lab((x0+x1)/2,base+strip_d/2,'corridor',unit)
    Door((x0+x1)/2,base,1.0,'entrance')
    for cx,typ in centers: Door(cx,ys,0.9 if typ=='living' else 0.8,'room')
top_strip_unit(18.87,37.15,5,[(2.2,'bathroom'),(2.8,'kitchen'),(3.5,'bedroom'),(3.0,'bedroom'),(6.76,'living')],base=9.7)

# L unit0 top block
W([[0.0,10.6],[12.3,10.6]],0.1)
W([[5.0,10.6],[5.0,14.39]],0.1)
W([[8.2,10.6],[8.2,14.39]],0.1)
Lab(4.1,12.5,'kitchen',0)
Lab(6.6,12.5,'bedroom',0)
Lab(10.25,12.5,'living',0)
Lab(6.0,10.0,'corridor',0)
Door(9.5,c1,1.0,'entrance')
Door(4.1,10.6,0.8,'room'); Door(6.6,10.6,0.8,'room'); Door(10.25,10.6,0.9,'room')
# L bottom block
W([[3.15,4.6],[7.0,4.6]],0.1)
W([[5.1,4.6],[5.1,7.0]],0.1)
W([[5.1,7.0],[7.0,7.0]],0.1)
W([[0.0,8.0],[7.0,8.0]],0.1)
Lab(5.0,2.5,'bedroom',0)
Lab(6.0,5.8,'bathroom',0)
Lab(4.0,7.5,'corridor',0)
Door(5.0,4.6,0.8,'room'); Door(5.1,5.8,0.8,'room')
Door(3.5,8.0,0.9,'room')

# R unit4 top block : kitchen + 3 bedrooms
W([[42.0,10.6],[53.06,10.6]],0.1)
for xx in [44.6,47.4,50.2]: W([[xx,10.6],[xx,15.39]],0.1)
Lab(43.3,13.0,'kitchen',4)
Lab(46.0,13.0,'bedroom',4)
Lab(48.8,13.0,'bedroom',4)
Lab(51.6,13.0,'bedroom',4)
Lab(47.0,10.0,'corridor',4)
Door(47.0,c1,1.0,'entrance')
for cx in [43.3,46.0,48.8,51.6]: Door(cx,10.6,0.8,'room')
# R bottom block : living + bath + hall
W([[49.0,5.6],[53.06,5.6]],0.1)
W([[49.0,8.0],[53.06,8.0]],0.1)
W([[51.0,5.6],[51.0,8.0]],0.1)
Lab(51.0,3.0,'living',4)
Lab(50.0,6.9,'bathroom',4)
Lab(52.0,6.9,'corridor',4)
Door(52.0,5.6,0.9,'room'); Door(50.0,5.6,0.8,'room')
Door(52.0,8.0,0.9,'room')
# protrusion dining room
W([[53.06,6.49],[53.06,11.86]],0.15)
Lab(54.6,9.0,'dining',4)
Door(53.06,7.0,0.9,'room')

def wall_union(ws):
    polys=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in ws if t>0]
    return unary_union(polys) if polys else Polygon()
def room_polys(ws):
    free=usable.difference(unary_union([wall_union(ws),core_solid]))
    ps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    return [p for p in ps if p.area>0.02]

rs=room_polys(walls)
net={}
for p in rs:
    c=p.representative_point(); match=None
    for lx,ly,t,u in labels:
        if p.contains(Point(lx,ly)): match=(t,u); break
    if match:
        t,u=match
        if u is not None: net[u]=net.get(u,0)+p.area
        print(f'{p.area:6.2f} {t:10s} u{u} at {c.x:.2f},{c.y:.2f}')
    else:
        print(f'{p.area:6.2f} UNLABELED at {c.x:.2f},{c.y:.2f}')
print('NET', {k:round(v,2) for k,v in sorted(net.items())})
print('targets', {p['unit_index']:p['net_area'] for p in D['programme']})

# connectivity check
def room_at(x,y):
    pt=Point(x,y)
    for i,p in enumerate(rs):
        if p.contains(pt): return i
    return None
adj={i:set() for i in range(len(rs))}
for dx,dy,w,k in doors:
    found=set()
    for ox,oy in [(0.3,0),(-0.3,0),(0,0.3),(0,-0.3)]:
        r=room_at(dx+ox,dy+oy)
        if r is not None: found.add(r)
    found=list(found)
    if len(found)<2:
        print('  DOOR no-link', dx,dy,w,k, found)
    for i in range(len(found)):
        for j in range(i+1,len(found)):
            adj[found[i]].add(found[j]); adj[found[j]].add(found[i])
# find corridor room
corr=None
for i,p in enumerate(rs):
    if p.contains(Point(28.0,8.7)): corr=i
seen={corr}; stack=[corr]
while stack:
    n=stack.pop()
    for m in adj[n]:
        if m not in seen: seen.add(m); stack.append(m)
print('corridor room', corr, 'reachable', len(seen), 'of', len(rs))
for i,p in enumerate(rs):
    if i not in seen:
        c=p.representative_point()
        print('  UNREACHABLE', round(p.area,2), f'{c.x:.2f},{c.y:.2f}')

# ---- emit global JSON ----
def r2(v): return round(v,2)
def gp(pt):
    q=G(Point(pt[0],pt[1])); return [r2(q.x),r2(q.y)]
out={'facade':F,'walls':[],'labels':[],'doors':[]}
for path,t in walls:
    out['walls'].append({'path':[gp(p) for p in path],'thickness':t})
for lx,ly,t,u in labels:
    d={'at':gp([lx,ly]),'type':t}
    if u is not None: d['unit']=u
    out['labels'].append(d)
for dx,dy,w,k in doors:
    out['doors'].append({'at':gp([dx,dy]),'width':w,'kind':k})
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')

