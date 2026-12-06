import geom
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

interior = geom.outline.buffer(-0.3, join_style=2)
U = interior.difference(geom.core_union)

def ua(g):
    return U.intersection(g).area

def boxes(*bs):
    return unary_union([box(*b) for b in bs])

# candidate regions
corridor = boxes((2.0,11.6,15.7,13.5))
unit0 = boxes((11.5,0.0,22,11.6),(15.6,11.6,22,15.3))   # SE + east strip south
unit1 = boxes((0,0.0,11.5,11.6))                          # SW
unit2 = boxes((0,13.5,9.0,21.0),(0,21.0,11.0,31))         # west strip + NW
unit3 = boxes((9.0,19.3,22,31),(15.6,17.5,22,19.3))       # NE + east strip north

regs={'corridor':corridor,'unit0':unit0,'unit1':unit1,'unit2':unit2,'unit3':unit3}
tot=0
for k,g in regs.items():
    a=ua(g); tot+=a
    print(f'{k:10s} usable={a:7.2f}')
print('sum', round(tot,2), 'of', round(U.area,2))
# overlap check
import itertools
for a,b in itertools.combinations(regs,2):
    ov=regs[a].intersection(regs[b]).area
    if ov>0.01: print('OVERLAP',a,b,round(ov,2))
# uncovered
covered=unary_union(list(regs.values()))
print('uncovered usable', round(U.difference(covered).area,2))
