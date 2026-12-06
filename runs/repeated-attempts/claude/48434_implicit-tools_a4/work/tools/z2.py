import sys; sys.path.insert(0,'tools')
from common import *
inner=OUT.buffer(-0.3,join_style=2)
core=unary_union([p for t,p in CORES])
free=inner.difference(core)
for name,b in [('A',box(0,0,16,10.0)),('Sstrip',box(0,10.0,3.25,14.3)),('B',box(0,14.3,16,21.6)),('C',box(0,21.6,16,30.0)),('Cstrip',box(0,30,5.3,34.2)),('D',box(0,34.2,16,44))]:
    print(name, round(free.intersection(b).area,1))
print(list(inner.exterior.coords))
