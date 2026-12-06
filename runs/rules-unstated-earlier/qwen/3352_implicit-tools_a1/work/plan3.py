import geom, itertools
from shapely.geometry import box
from shapely.ops import unary_union
interior = geom.outline.buffer(-0.3, join_style=2)
U = interior.difference(geom.core_union)
def ua(g): return U.intersection(g).area
def boxes(*bs): return unary_union([box(*b) for b in bs])

C1=(9.0,11.6,15.7,13.5); C2=(7.2,11.6,9.0,21.0); C3=(9.0,19.3,11.0,21.0); C4=(15.7,11.6,21.0,15.3)
corridor=boxes(C1,C2,C3,C4)
unit0=boxes((12.5,0,21,11.6))
unit1=boxes((0,0,12.5,11.6),(0,11.6,7.2,13.5))
unit2=boxes((0,13.5,7.2,21.0),(0,21.0,11.0,31))
unit3=boxes((11.0,19.3,21,31),(15.6,15.3,21,19.3))
regs={'corridor':corridor,'unit0':unit0,'unit1':unit1,'unit2':unit2,'unit3':unit3}
targets={'unit0':72,'unit1':87,'unit2':87,'unit3':99}
tot=0
for k,g in regs.items():
    a=ua(g); tot+=a
    t=targets.get(k,'')
    print(f'{k:10s} usable={a:7.2f}  target={t}')
print('sum',round(tot,2),'of',round(U.area,2))
for a,b in itertools.combinations(regs,2):
    ov=regs[a].intersection(regs[b]).area
    if ov>0.01: print('OVERLAP',a,b,round(ov,2))
covered=unary_union(list(regs.values()))
unc=U.difference(covered)
print('uncovered usable',round(unc.area,2))
if unc.area>0.01:
    for p in (unc.geoms if unc.geom_type=='MultiPolygon' else [unc]):
        if p.area>0.05: print('  uncovered piece',round(p.area,2),tuple(round(v,2) for v in p.bounds))
