import json,sys,math
from shapely.geometry import LineString, Point
from check import build
L=json.load(open(sys.argv[1]))
o,inner,walls,cores,polys=build(L)
lab={}
for lb in L['labels']:
    for j,p in enumerate(polys):
        if p.contains(Point(lb['at'])): lab[j]=lb
def sp(pt):
    for j,p in enumerate(polys):
        if p.contains(Point(pt)): return j
E=set()
for d in L['doors']:
    pt=Point(d['at'])
    for w in L['walls']:
        if w['thickness']==0: continue
        for a,b in zip(w['path'][:-1],w['path'][1:]):
            if LineString([a,b]).distance(pt)<=w['thickness']/2+1e-6:
                dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy);nx,ny=-dy/n,dx/n;t=w['thickness']
                p1=sp((d['at'][0]+nx*(t/2+0.06),d['at'][1]+ny*(t/2+0.06)));p2=sp((d['at'][0]-nx*(t/2+0.06),d['at'][1]-ny*(t/2+0.06)))
                if p1 is not None and p2 is not None and p1!=p2:
                    E.add((min(p1,p2),max(p1,p2),d['kind']))
for i in lab:
    for j in lab:
        if i<j and polys[i].distance(polys[j])<0.01: E.add((i,j,'open'))
for i,j,k in E:
    ui=lab[i].get('unit');uj=lab[j].get('unit')
    if ui!=uj and k!='entrance': print('CROSS-UNIT',k,lab[i],lab[j])
    if k=='entrance' and not (ui is None or uj is None): print('BAD ENTRANCE',lab[i],lab[j])
    if k=='open': print('open',lab[i]['type'],ui,'<->',lab[j]['type'],uj)
# reach
adj={}
for i,j,k in E: adj.setdefault(i,[]).append(j);adj.setdefault(j,[]).append(i)
pub=[j for j in lab if lab[j].get('unit') is None]
seen=set(pub);st=list(pub)
while st:
    x=st.pop()
    for y in adj.get(x,[]):
        if y not in seen: seen.add(y);st.append(y)
for j in lab:
    if j not in seen: print('UNREACHABLE',lab[j])
for j in lab:
    for c in cores:
        dd=polys[j].distance(c)
        if dd<0.01 and lab[j].get('unit') is not None: print('TOUCHES CORE',lab[j])
for j in pub:
    print('public',[round(polys[j].distance(c),3) for c in cores])
