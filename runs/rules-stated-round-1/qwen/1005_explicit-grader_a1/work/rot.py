import json, math
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

data = json.load(open('/home/agent/work/input.json'))
TH = 17.5
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def fwd(p):
    x,y=p
    return (c*x - s*y, s*x + c*y)
def inv(p):
    u,v=p
    return (c*u + s*v, -s*u + c*v)

out = Polygon([fwd(p) for p in data['outline']])
print('outline uv bounds', out.bounds)
for p in out.exterior.coords:
    print(f"({p[0]:.2f}, {p[1]:.2f})")
print()
for core in data['cores']:
    cp = Polygon([fwd(p) for p in core['polygon']])
    print(core['type'], 'area %.2f'%cp.area, 'bounds', tuple(round(v,2) for v in cp.bounds))
    print('  ', [(round(p[0],2), round(p[1],2)) for p in cp.exterior.coords])
