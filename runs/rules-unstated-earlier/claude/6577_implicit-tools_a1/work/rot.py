from data import D
import math
from shapely.geometry import Polygon
th=math.atan2(17.58,4.36)  # axis angle
a=math.pi/2-th
c,s=math.cos(a),math.sin(a)
def R(p): x,y=p; return (round(c*x-s*y,2), round(s*x+c*y,2))
print(math.degrees(a))
for p in D['outline']: print(p, R(p))
for co in D['cores']:
    pg=co['polygon']; ex=pg['exterior'] if isinstance(pg,dict) else pg
    print(co['type'],[R(p) for p in ex])
print()
for co in D['cores']:
    pg=co['polygon']
    for h in pg['holes']: print([R(p) for p in h])
