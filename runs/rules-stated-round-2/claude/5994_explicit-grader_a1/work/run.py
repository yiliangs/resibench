import sys; sys.argv=sys.argv
exec(open('build.py').read())
walls=[{'path_c':clipwall(p,F),'t':t} for p,t in WL]
rooms,unl,Wg=simulate(F,walls,LB)
import collections
tot=collections.defaultdict(float)
for lb,g in rooms:
    mr=g.minimum_rotated_rectangle
    import itertools
    c=list(mr.exterior.coords); s=sorted([LineString(c[0:2]).length,LineString(c[1:3]).length])
    print(lb['unit'],lb['type'][:5],round(g.area,1),'w',round(s[0],2),'x',round(s[1],2))
    tot[lb['unit']]+=g.area if lb['type']!='balcony' else 0
print({k:round(v,1) for k,v in tot.items()})
for g in unl:
    if g.area>0.05: print('unl',round(g.area,2),g.representative_point())
cols=[(230,120,120),(120,200,120),(120,120,230),(230,200,90),(200,120,220),(90,200,210),(200,200,200)]
tcol={'living':0,'bedroom':30,'kitchen':-30,'bathroom':60,'corridor':-60,'storeroom':90,'balcony':-90}
L=[(OUT,(60,60,60))]
for lb,g in rooms:
    c=cols[lb['unit']] if lb['unit'] is not None else (240,240,240)
    d=tcol.get(lb['type'],0)
    L.append((g,tuple(max(0,min(255,x+d)) for x in c)))
for t,c in CORES: L.append((c,(0,0,0)))
for d in DR:
    L.append((Point(d['at']).buffer(0.3),(255,0,0) if d['kind']=='entrance' else (255,255,0)))
for lb in LB: L.append((Point(lb['at']).buffer(0.12),(0,0,0)))
png('plan.png',L,scale=22)
