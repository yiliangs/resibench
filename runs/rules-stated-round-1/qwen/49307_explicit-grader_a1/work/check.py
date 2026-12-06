import json
from shapely.geometry import Point, box
from shapely.ops import unary_union
import layout_design as L
from build import build, OUT, CORES, FACADE

walls=L.all_walls(); labs=L.full_labels(); doors=L.DOORS
assigned,cells=build(walls,labs,doors,verbose=False)
# group by unit
from collections import defaultdict
units=defaultdict(list)
pub=[]
for lab,c in assigned:
    if c is None:
        print('NO CELL', lab); continue
    if 'unit' in lab: units[lab['unit']].append((lab['type'],c.area,c))
    else: pub.append((lab['type'],c.area))
prog={0:(4.5,104),1:(4.5,105),2:(3.5,87),3:(3.5,87)}
for u in sorted(units):
    rooms=units[u]
    net=sum(a for t,a,c in rooms if t!='balcony')
    nbed=sum(1 for t,a,c in rooms if t=='bedroom')
    nliv=sum(1 for t,a,c in rooms if t=='living')
    nkit=sum(1 for t,a,c in rooms if t=='kitchen')
    nbath=sum(1 for t,a,c in rooms if t=='bathroom')
    rc=nbed+nliv+0.5*nkit
    tgt_rooms,tgt_net=prog[u]
    minbed=min([a for t,a,c in rooms if t=='bedroom']+[999])
    minliv=min([a for t,a,c in rooms if t=='living']+[999])
    maxstore=max([a for t,a,c in rooms if t=='storeroom']+[0])
    print(f'U{u}: net={net:.1f} (tgt {tgt_net}, {100*(net-tgt_net)/tgt_net:+.1f}%) rooms={rc} (tgt {tgt_rooms}) bed={nbed} liv={nliv} kit={nkit} bath={nbath} minbed={minbed:.2f} minliv={minliv:.2f} store={maxstore:.2f} lim={0.72*minbed:.2f}')
    for t,a,c in rooms:
        if t in ('bedroom','living') and a<10: print('   SMALL',t,round(a,2))
print('public corridors total', round(sum(a for t,a in pub),2), 'limit', round(0.087*OUT.area,2))
# entrance count per unit
ent=defaultdict(int)
for dr in doors:
    if dr['kind']=='entrance':
        # find which unit side
        pass
print('entrance doors', sum(1 for d in doors if d['kind']=='entrance'))
# coverage
wu=unary_union([__import__('build').wall_poly(p,t) for p,t in walls if t>0])
claimed=unary_union([c for l,c in assigned if c])
cov=unary_union([claimed,wu,unary_union(CORES),OUT.difference(OUT.buffer(-FACADE))])
print('coverage', round(cov.intersection(OUT).area/OUT.area,4))
