import geom, itertools
from shapely.geometry import box
from shapely.ops import unary_union
interior = geom.outline.buffer(-0.3, join_style=2)
U = interior.difference(geom.core_union)
def ua(g): return U.intersection(g).area
def boxes(*bs): return unary_union([box(*b) for b in bs])
unit0=boxes((12.5,0,21,11.6))
unit1=boxes((0,0,12.5,11.6),(0,11.6,7.2,13.0))
unit2=boxes((0,21,11,31),(0,18,7.2,21))
unit3=boxes((11,19.3,21,31),(15.6,15.3,21,19.3))
units={'unit0':unit0,'unit1':unit1,'unit2':unit2,'unit3':unit3}
targets={'unit0':72,'unit1':87,'unit2':87,'unit3':99}
uu=unary_union(list(units.values()))
corridor=U.difference(uu)
for k,g in units.items():
    print(f'{k:8s} usable={ua(g):7.2f} target={targets[k]}')
print('corridor usable',round(corridor.area,2))
print('corridor pieces:')
for p in (corridor.geoms if corridor.geom_type=='MultiPolygon' else [corridor]):
    if p.area>0.05: print('  ',round(p.area,2),tuple(round(v,2) for v in p.bounds))
for a,b in itertools.combinations(units,2):
    ov=units[a].intersection(units[b]).area
    if ov>0.01: print('OVERLAP',a,b,round(ov,2))
