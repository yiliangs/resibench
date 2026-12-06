import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
LAY = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]
F = LAY['facade']
def band(path,t): return LineString(path).buffer(max(t,0.002)/2.0, cap_style=2, join_style=2)
fac = OUT.difference(OUT.buffer(-F))
wb = unary_union([band(w['path'],w['thickness']) for w in LAY['walls']])
free = OUT.difference(fac).difference(wb)
for c in CORES: free = free.difference(c)
parts=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]
rooms=[]
for lab in LAY['labels']:
    hit=[i for i,p in enumerate(parts) if p.contains(Point(lab['at']))]
    rooms.append({'poly':parts[hit[0]],'type':lab['type'],'unit':lab.get('unit')})

print('-- demising distances (must be > 0) --')
worst=[]
for i,a in enumerate(rooms):
    for b in rooms[i+1:]:
        if a['unit']!=b['unit']:
            d=a['poly'].distance(b['poly'])
            worst.append((d,a['type'],a['unit'],b['type'],b['unit']))
worst.sort()
for w in worst[:6]: print('  ',round(w[0],4),w[1:])
from shapely.ops import nearest_points
for i,a in enumerate(rooms):
    for b in rooms[i+1:]:
        if a['unit']!=b['unit'] and a['poly'].distance(b['poly'])<0.15:
            p,q=nearest_points(a['poly'],b['poly']); print('   near',a['type'],a['unit'],b['type'],b['unit'],round(p.x,3),round(p.y,3),round(q.x,3),round(q.y,3))
for a in rooms:
    if a['unit'] is None: continue
    for j,c in enumerate(CORES):
        if a['poly'].distance(c)<0.05:
            p,q=nearest_points(a['poly'],c); print('   core-touch',a['type'],a['unit'],DATA['cores'][j]['type'],round(p.x,3),round(p.y,3),round(q.x,3),round(q.y,3))
print('-- unit vs core distances --')
wc=[]
for a in rooms:
    if a['unit'] is None: continue
    for j,c in enumerate(CORES):
        wc.append((a['poly'].distance(c),a['type'],a['unit'],DATA['cores'][j]['type']))
wc.sort()
for w in wc[:6]: print('  ',round(w[0],4),w[1:])

print('-- corridor 1.2m disc --')
corr=[r for r in rooms if r['type']=='corridor' and r['unit'] is None][0]['poly']
er=corr.buffer(-0.6)
print('  eroded parts:', len(er.geoms) if hasattr(er,'geoms') else (1 if not er.is_empty else 0), 'area %.2f'%er.area)
stair=CORES[2]
print('  disc region touches stair:', er.distance(stair)<1e-6, ' dist %.3f'%er.distance(stair))
for d in LAY['doors']:
    if d['kind']=='entrance':
        print('  entrance',d['at'],'dist to disc region %.3f'%er.distance(Point(d['at'])))

print('-- facade / daylight --')
ob = OUT.boundary
def facade_edges(poly):
    segs=[]
    for a,b in zip(poly.exterior.coords, list(poly.exterior.coords)[1:]):
        ls=LineString([a,b])
        if ls.length<0.05: continue
        # fraction of segment lying within facade band
        n=max(2,int(ls.length/0.1))
        pts=[ls.interpolate(i/n,normalized=True) for i in range(n+1)]
        inside=sum(1 for p in pts if ob.distance(p)<=F+0.02)
        if inside/len(pts)>0.8: segs.append((a,b))
    return segs
for r in rooms:
    if r['type'] not in ('bedroom','living'): continue
    segs=facade_edges(r['poly'])
    fl=sum(math.dist(a,b) for a,b in segs)
    poly=r['poly']
    x0,y0,x1,y1=poly.bounds
    step=0.25
    tot=0; lit=0
    fp=[]
    for a,b in segs:
        L=math.dist(a,b); n=max(1,int(L/0.25))
        fp += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    for x in np.arange(x0+step/2,x1,step):
        for y in np.arange(y0+step/2,y1,step):
            p=Point(x,y)
            if not poly.contains(p): continue
            tot+=1
            for q in fp:
                if math.dist((x,y),q)<=6.0 and poly.covers(LineString([(x,y),q])):
                    lit+=1; break
    ok = fl*1.4 >= poly.area/10
    ok2 = lit >= tot/2
    print(f"  u{r['unit']} {r['type']:8s} A={poly.area:6.2f} facade={fl:5.2f} glazing {'OK' if ok else 'FAIL'}  daylight {100*lit/max(tot,1):5.1f}% {'OK' if ok2 else 'FAIL'}")
    if fl<1.0: print('    WINDOW WALL FAIL')

print('-- living pinch (disc 1.5) --')
for r in rooms:
    if r['type']!='living': continue
    c=r['poly'].buffer(-0.75)
    comps=list(c.geoms) if hasattr(c,'geoms') else ([c] if not c.is_empty else [])
    big=[]
    for g in comps:
        sweep=g.buffer(0.75).intersection(r['poly'])
        if sweep.area>=4: big.append(sweep.area)
    print(f"  u{r['unit']} living parts>=4m2: {len(big)} {[round(a,1) for a in big]}")
