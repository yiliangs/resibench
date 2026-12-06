import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, to_global, to_local

out = json.load(open('/home/agent/work/layout.json'))
F = out['facade']
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
fac = outline.difference(outline.buffer(-F))
solids = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
          for w in out['walls'] if w['thickness'] > 0]
free = outline.difference(fac).difference(unary_union(solids)).difference(unary_union(cores))
spaces = list(free.geoms) if hasattr(free, 'geoms') else [free]
rooms = []
for sp in spaces:
    for lb in out['labels']:
        if sp.contains(Point(lb['at'])):
            rooms.append((lb, sp)); break

def mrr(sp):
    r = sp.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    a = math.dist(c[0], c[1]); b = math.dist(c[1], c[2])
    return min(a, b), max(a, b)

for lb, sp in rooms:
    t = lb['type']; un = lb.get('unit')
    if t in ('bedroom', 'living', 'kitchen', 'bathroom'):
        s, l = mrr(sp)
        ratio = s / l
        flag = ''
        if t in ('bedroom', 'living') and ratio < 0.37: flag = ' <<PROPORTION'
        if t == 'kitchen' and sp.area / (s * l) < 0.759: flag = ' <<KITCHENFILL'
        if t == 'kitchen' and l > 2 * s: flag = ' <<KITCHENPROP'
        print('%-9s u%s area=%6.2f mrr=%.2fx%.2f ratio=%.2f%s' % (t, un, sp.area, s, l, ratio, flag))

# living pinch: erode by 0.75 (disc r0.75) -> components >=4m2
print('--- living disc test ---')
for lb, sp in rooms:
    if lb['type'] == 'living':
        opened = sp.buffer(-0.75).buffer(0.75)
        parts = list(opened.geoms) if hasattr(opened, 'geoms') else [opened]
        big = [p.area for p in parts if p.area >= 4.0]
        print('unit', lb.get('unit'), 'components>=4m2:', len(big), [round(x,1) for x in big])

# bathroom largest width per unit
print('--- bathroom width ---')
for un in range(4):
    bs = [(mrr(sp)[0], sp.area) for lb, sp in rooms if lb['type']=='bathroom' and lb.get('unit')==un]
    if bs:
        largest = max(bs, key=lambda x: x[1])
        print('unit', un, 'largest bath short side %.2f area %.2f' % largest)
