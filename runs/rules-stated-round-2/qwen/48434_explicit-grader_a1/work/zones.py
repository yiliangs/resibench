import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.affinity import rotate, translate

inp = json.load(open('/home/agent/work/input.json'))
theta = json.load(open('/home/agent/work/frame.json'))['theta']
poly = Polygon(inp['outline'])
lp = rotate(poly, -math.degrees(theta), origin=(0,0))
lp = translate(lp, xoff=21.15, yoff=-17.58)
cores = []
for c in inp['cores']:
    cp = rotate(Polygon(c['polygon']), -math.degrees(theta), origin=(0,0))
    cp = translate(cp, xoff=21.15, yoff=-17.58)
    cores.append((c['type'], cp))
print('local bounds', [round(v,3) for v in lp.bounds])

def area_between(u0,u1,v0,v1, subtract_cores=True):
    b = box(u0,v0,u1,v1).intersection(lp)
    if subtract_cores:
        for t,cp in cores:
            b = b.difference(cp)
    return b.area

# vertical strips
for u0,u1 in [(0,10.34),(10.34,12.98),(12.98,22.25),(22.25,30.26),(30.26,32.89),(32.89,43.1)]:
    print(f'u {u0}..{u1}: total {area_between(u0,u1,-1,16):.1f}')
print()
# middle zone split by horizontal corridor candidates
for v0,v1 in [(8.7,10.1),(6.9,8.3),(4.6,6.0)]:
    print(f'corridor v {v0}..{v1} u12.98..30.26: {area_between(12.98,30.26,v0,v1):.1f}')
    print(f'  north of it: {area_between(12.98,30.26,v1,16):.1f}')
    print(f'  south of it: {area_between(12.98,30.26,-1,v0):.1f}')
print()
# west zone detail
print('west u0..10.34 v-1..16:', area_between(0,10.34,-1,16))
print('west south strip u10.34..12.98 v-1..6.83:', area_between(10.34,12.98,-1,6.83))
print('east u32.89..43.1:', area_between(32.89,43.1,-1,16))
print('east south strip u30.26..32.89 v-1..4.76:', area_between(30.26,32.89,-1,4.76))
# save local outline and cores for later
json.dump({'outline':[[round(x,3),round(y,3)] for x,y in lp.exterior.coords],
           'cores':[[t,[[round(x,3),round(y,3)] for x,y in cp.exterior.coords]] for t,cp in cores],
           'theta':theta}, open('/home/agent/work/local.json','w'))
