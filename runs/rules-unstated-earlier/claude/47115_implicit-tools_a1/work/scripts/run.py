import sys; sys.path.insert(0,'/home/agent/work/scripts')
exec(open('/home/agent/work/scripts/layout.py').read())
cells,walls,doors,labels,left=build(P)
area,comps,W=emulate(walls,labels)
tgt={d['unit_index']:d['net_area'] for d in D['programme']}
ua={}
for n,a in area.items():
    if n.startswith('lobby'): print(n,round(a,1)); continue
    u=int(n.split('.')[0]); ua[u]=ua.get(u,0)+a
for u in sorted(ua): print('unit',u,round(ua[u],1),tgt[u],'%+.1f'%(ua[u]-tgt[u]), ' '.join(f"{n.split('.')[1]}={area[n]:.1f}" for n in sorted(area) if n.split('.')[0]==str(u)))
print('total',round(sum(ua.values()),1),'left',round(left.area,2))
from png import render
import random
random.seed(1)
layers=[(INNER,(255,255,255))]
lab={n:(t,un) for (pt,t,un,n) in labels}
colt={'living':(250,210,140),'bedroom':(150,200,250),'kitchen':(250,150,150),'bathroom':(150,230,230),'corridor':(235,235,170),'storeroom':(200,170,220)}
nm={}
for (pt,t,un,n) in labels:
    P_=Point(pt)
    for k,c in enumerate(comps):
        if c.contains(P_): nm[k]=(t,un)
for k,c in enumerate(comps):
    t,un=nm.get(k,('x',None))
    col=colt.get(t,(255,0,255))
    if un is None and t=='corridor': col=(255,255,0)
    if un is not None and un%2: col=tuple(int(v*0.85) for v in col)
    layers.append((c,col))
layers.append((W,(40,40,40)))
layers.append((unary_union(CORES),(90,90,90)))
dl=[]
for (p,w,kind,a,b) in doors: dl.append(Point(p).buffer(0.18 if kind=='room' else 0.28))
layers.append((unary_union(dl),(255,0,0)))
render('/home/agent/work/planW.png',layers,(-6,16.5,31,36),scale=32); render('/home/agent/work/planE.png',layers,(26,16.5,62,31.5),scale=32)
labeled=set(nm.keys())
for k,c in enumerate(comps):
    if k not in labeled: print('unlabeled',round(c.area,4),[round(v,2) for v in c.bounds])
