import json, math
from shapely.geometry import Polygon, box
from shapely.ops import transform as shtransform
data = json.load(open('/home/agent/work/input.json'))
a = math.atan(0.174); ca, sa = math.cos(a), math.sin(a)
V0=10.2; U0=1.8
def fwd(x,y): return (ca*x-sa*y+U0, sa*x+ca*y-V0)
outline = shtransform(lambda x,y: fwd(x,y), Polygon(data['outline']))
interior = outline.buffer(-0.3)
cores=[]
for c in data['cores']:
    p=c['polygon']; poly=Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append(shtransform(lambda x,y: fwd(x,y), poly))
from shapely.ops import unary_union
coreU=unary_union(cores)
free = interior.difference(coreU)
def net(u0,u1,v0,v1):
    r = free.intersection(box(u0,v0,u1,v1))
    return r.area
print('zoneB south u13.79-27.67 v0-7.75:', round(net(13.79,27.67,0,7.75),1))
print('zoneC west u31.87-38.8 v0-7.75:', round(net(31.87,38.8,0,7.75),1))
print('zoneC east u38.8-45.74 v0-7.75:', round(net(38.8,45.74,0,7.75),1))
print('S1 u9.61-13.79 v0-4.55:', round(net(9.61,13.79,0,4.55),1))
print('S2 u27.67-31.87 v0-4.55:', round(net(27.67,31.87,0,4.55),1))
print('S3 u45.74-49.97 v0-4.49:', round(net(45.74,49.97,0,4.49),1))
print('unit1 full u5-9.61 v0-7.75:', round(net(5.0,9.61,0,7.75),1))
print('unit0 u0.03-5.0 full:', round(net(0.0,5.0,-1,13),1))
print('east block u49.97-59.5 full:', round(net(49.97,59.5,-1,13),1))
print('corridor strip u5-50 v7.75-13:', round(net(5.0,50.0,7.75,13),1))
print('total free interior:', round(free.area,1))
