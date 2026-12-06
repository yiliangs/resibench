import json, math
from shapely.geometry import Polygon
from shapely.ops import transform as sh_transform

data = json.load(open('/home/agent/work/input.json'))
th = math.radians(22.90)
c,s = math.cos(th), math.sin(th)
# origin at outline vertex (4.79, 0.0)
ox,oy = 4.79,0.0
def fwd(p):
    x,y = p[0]-ox, p[1]-oy
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
def inv(p):
    a,b=p
    return (round(ox+a*c-b*s,2), round(oy+a*s+b*c,2))

print('OUTLINE rotated:')
print([fwd(p) for p in data['outline']])
print()
for core in data['cores']:
    p=core['polygon']
    if isinstance(p,dict):
        print(core['type'],'ext',[fwd(q) for q in p['exterior']])
    else:
        print(core['type'],[fwd(q) for q in p])
