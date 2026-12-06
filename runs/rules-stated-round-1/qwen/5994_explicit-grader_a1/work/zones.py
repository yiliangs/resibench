import json, math
from shapely.geometry import Polygon, box
from shapely.affinity import rotate
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
TH = 26.44
def R(p):
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
def Rinv(p):
    c, s = math.cos(math.radians(-TH)), math.sin(math.radians(-TH))
    return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)

outline = Polygon([R(p) for p in data['outline']])
cores = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        cores.append(Polygon([R(q) for q in p['exterior']], [[R(q) for q in h] for h in p.get('holes', [])]))
    else:
        cores.append(Polygon([R(q) for q in p]))
coreU = unary_union(cores)
free = outline.difference(coreU)
print('free area', free.area)

def zone(x0, y0, x1, y1):
    return free.intersection(box(x0, y0, x1, y1)).area

print('south v<1.7 full:', zone(10, -10, 45, 1.7))
print('south v<1.7 u<33.68:', zone(10, -10, 33.68, 1.7))
print('SE corner u>33.68 v<3.22:', zone(33.68, -10, 45, 3.22))
print('west strip u<25.4 v1.7-23.4:', zone(10, 1.7, 25.4, 23.4))
print('west u<25.4 v1.7-12.5:', zone(10, 1.7, 25.4, 12.5))
print('west u<25.4 v12.5-23.4:', zone(10, 12.5, 25.4, 23.4))
print('east mid u28-45 v6.09-18.38:', zone(28, 6.09, 45, 18.38))
print('east mid u30-45 v6.09-18.38:', zone(30, 6.09, 45, 18.38))
print('north v>23.4:', zone(10, 23.4, 45, 40))
print('north v>21.4 u>29.5:', zone(29.5, 21.4, 45, 40))
print('northwest v>23.4 u<24:', zone(10, 23.4, 24, 40))
print('band v1.7-3.22 u25.4-37:', zone(25.4, 1.7, 37.1, 3.22))
print('strip u27-30.14 v3.22-6.09:', zone(27, 3.22, 30.14, 6.09))
print('strip u27-28.17 v6.09-18.38:', zone(27, 6.09, 28.17, 18.38))
print('east v15.5-19 u28-45:', zone(28, 15.5, 45, 19))
