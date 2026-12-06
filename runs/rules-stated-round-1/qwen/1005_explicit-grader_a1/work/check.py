import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
LAY = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]
F = LAY['facade']

def band(path, t):
    return LineString(path).buffer(max(t,0.002)/2.0, cap_style=2, join_style=2)

fac = OUT.difference(OUT.buffer(-F))
wb = unary_union([band(w['path'], w['thickness']) for w in LAY['walls']])
free = OUT.difference(fac).difference(wb)
for c in CORES: free = free.difference(c)
parts = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]
rooms = []
for lab in LAY['labels']:
    hit = [i for i,p in enumerate(parts) if p.contains(Point(lab['at']))]
    if len(hit)!=1: print('LABEL PROBLEM', lab, hit); continue
    rooms.append({'poly':parts[hit[0]], 'type':lab['type'], 'unit':lab.get('unit'), 'i':hit[0]})
seen = set(r['i'] for r in rooms)
unused = [p for i,p in enumerate(parts) if i not in seen]
print('rooms', len(rooms), 'unused', [(round(p.area,3), tuple(round(v,2) for v in p.bounds)) for p in unused])

# programme
for prog in DATA['programme']:
    u = prog['unit_index']
    rs = [r for r in rooms if r['unit']==u]
    n = sum(1 for r in rs if r['type'] in ('bedroom','living')) + 0.5*sum(1 for r in rs if r['type']=='kitchen')
    net = sum(r['poly'].area for r in rs if r['type']!='balcony')
    print(f"unit {u}: rooms {n} (want {prog['rooms']}) net {net:.2f} dev {100*(net/prog['net_area']-1):+.1f}%  " +
          ', '.join(f"{r['type']}:{r['poly'].area:.2f}" for r in rs))

def minrect(poly):
    best=None
    hull = poly.convex_hull
    coords = list(hull.exterior.coords)
    for a,b in zip(coords, coords[1:]):
        ang = math.atan2(b[1]-a[1], b[0]-a[0])
        rp = affinity.rotate(poly, -ang, origin=(0,0), use_radians=True)
        x0,y0,x1,y1 = rp.bounds
        w,h = x1-x0, y1-y0
        area = w*h
        if best is None or area<best[0]: best=(area, min(w,h), max(w,h))
    return best

print('\n-- proportions / minima --')
for r in rooms:
    if r['type'] in ('bedroom','living','kitchen','bathroom'):
        a,s,l = minrect(r['poly'])
        fill = r['poly'].area/a
        flag=''
        if r['type'] in ('bedroom','living'):
            if r['poly'].area<10: flag+=' AREA<10'
            if s/l<0.37: flag+=' PROP'
        if r['type']=='kitchen':
            if r['poly'].area<3.2: flag+=' KAREA'
            if fill<0.759: flag+=' KFILL'
            if l>2*s: flag+=' KPROP(long>2short)'
        if r['type']=='bathroom' and r['poly'].area<1.2: flag+=' BAREA'
        print(f"u{r['unit']} {r['type']:9s} A={r['poly'].area:6.2f} short={s:5.2f} long={l:5.2f} ratio={s/l:4.2f} fill={fill:4.2f}{flag}")

# bathroom width per unit, storeroom rule
for prog in DATA['programme']:
    u=prog['unit_index']
    bs=[r for r in rooms if r['unit']==u and r['type']=='bathroom']
    if bs:
        big=max(bs,key=lambda r:r['poly'].area); a,s,l=minrect(big['poly'])
        print(f"unit {u} largest bath short={s:.2f} {'OK' if s>=1.26 else 'FAIL'}")
    sts=[r for r in rooms if r['unit']==u and r['type']=='storeroom']
    beds=[r for r in rooms if r['unit']==u and r['type']=='bedroom']
    if sts and beds:
        lim=0.72*min(b['poly'].area for b in beds)
        print(f"unit {u} storeroom {max(s['poly'].area for s in sts):.2f} limit {lim:.2f}")
    if len(beds)>=3:
        print(f"unit {u} beds={len(beds)} baths={len(bs)} {'OK' if len(bs)>=2 else 'FAIL'}")

# angle regularity
edges=[]
for r in rooms:
    if r['unit'] is None: continue
    for a,b in zip(r['poly'].exterior.coords, list(r['poly'].exterior.coords)[1:]):
        L=math.dist(a,b)
        if L>0.5: edges.append((L, math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90))
main=72.5
def dev(a):
    d=abs(a-main)%90
    return min(d,90-d)
tot=sum(L for L,a in edges); ok=sum(L for L,a in edges if dev(a)<=2)
print(f'\nedge alignment {100*ok/tot:.1f}% (need 73.2)  misaligned {tot-ok:.2f}m of {tot:.2f}m')
for L,a in edges:
    if dev(a)>2: print('   misaligned', round(L,2), round(a,2), round(dev(a),2))

# interior angles < 45
print('\n-- sharp angles --')
for r in rooms:
    if r['type'] not in ('bedroom','living','kitchen'): continue
    cs=list(r['poly'].exterior.coords)[:-1]
    n=len(cs)
    for i in range(n):
        p0,p1,p2=cs[i-1],cs[i],cs[(i+1)%n]
        v1=(p0[0]-p1[0],p0[1]-p1[1]); v2=(p2[0]-p1[0],p2[1]-p1[1])
        a1=math.atan2(v1[1],v1[0]); a2=math.atan2(v2[1],v2[0])
        ang=abs(math.degrees(a2-a1))%360
        ang=min(ang,360-ang)
        if ang<45: print('  SHARP', r['unit'], r['type'], p1, round(ang,1))

# doors: which rooms they connect
print('\n-- doors --')
def room_at(p):
    for r in rooms:
        if r['poly'].contains(Point(p)): return r
    return None
for d in LAY['doors']:
    p=d['at']
    # find wall direction
    best=None
    for w in LAY['walls']:
        ls=LineString(w['path'])
        dd=ls.distance(Point(p))
        if dd<0.06:
            s=ls.project(Point(p)); q=ls.interpolate(s)
            s2=min(s+0.05, ls.length); q0=ls.interpolate(max(s-0.05,0)); q2=ls.interpolate(s2)
            tang=(q2.x-q0.x, q2.y-q0.y); n=math.hypot(*tang)
            if n==0: continue
            nx,ny=-tang[1]/n, tang[0]/n
            off=w['thickness']/2+0.08
            r1=room_at((p[0]+nx*off,p[1]+ny*off)); r2=room_at((p[0]-nx*off,p[1]-ny*off))
            best=(w['thickness'],r1,r2,dd)
            break
    if best is None: print('  DOOR NOT ON WALL', d); continue
    t,r1,r2,dd=best
    n1=(r1['type'],r1['unit']) if r1 else None
    n2=(r2['type'],r2['unit']) if r2 else None
    print(f"  {d['kind']:8s} w={d['width']} at {p} -> {n1} | {n2}")

# public corridor
corr=[r for r in rooms if r['type']=='corridor' and r['unit'] is None]
ca=sum(r['poly'].area for r in corr)
print(f'\npublic corridor {ca:.2f} = {100*ca/DATA["plate_area"]:.2f}% (max 8.7)')
cov=unary_union([fac,wb]+CORES+[r['poly'] for r in rooms])
print(f'coverage {100*cov.area/OUT.area:.2f}%')
print('max wall thickness', max([w['thickness'] for w in LAY['walls']]+[F]))
