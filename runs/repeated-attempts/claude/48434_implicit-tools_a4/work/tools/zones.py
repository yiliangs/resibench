import sys; sys.path.insert(0,'tools')
from common import *
inner=OUT.buffer(-0.3,join_style=2)
print('inner',inner.area)
core=unary_union([p for t,p in CORES])
free=inner.difference(core.buffer(0.1,join_style=2))
for name,b in [('A',box(0,0,16,8.8)),('strip',box(0,8.8,4.76,12.83)),('Bmain',box(0,12.83,16,21)),('C',box(0,21,16,30.11)),('Cstrip',box(0,30.11,6.83,34.2)),('D',box(0,34.2,16,44))]:
    print(name, round(free.intersection(b).area,1))
