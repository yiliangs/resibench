import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
TH = 26.44
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def R(p): return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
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
def A(x0,y0,x1,y1): return free.intersection(box(x0,y0,x1,y1)).area

# north split
for split in [26,27,28,29]:
    nw = A(10,23.4,split,40); ne = A(split,23.4,45,40)
    print('north split u=%d: NW %.1f NE %.1f' % (split, nw, ne))
# north net estimate facade f: perimeter of north zone approx
north = free.intersection(box(10,23.4,45,40))
print('north perimeter', north.length, 'area', north.area)
for f in [0.15,0.2,0.25,0.3]:
    inner = north.buffer(-f)
    print('  facade %.2f -> inner area %.1f' % (f, inner.area))
# west strip
for sp in [23,23.5,24,24.5]:
    w = A(10,1.7,sp,23.4)
    print('west u<%.1f: %.1f' % (sp, w))
# east mid + tails
em = A(25.4,6.09,45,18.38)
lobby = free.intersection(box(25.4,3.22,30.14,6.09)).area
tailB = free.intersection(box(25.4,18.38,29.5,23.4)).area
print('east-mid %.1f elevA-lobby %.1f stairB-west-tail %.1f' % (em, lobby, tailB))
# south
south = free.intersection(box(10,-10,45,1.7))
print('south area %.1f perim %.1f' % (south.area, south.length))
for f in [0.15,0.2,0.25]:
    print('  south facade %.2f inner %.1f' % (f, south.buffer(-f).area))
