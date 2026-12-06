import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'perimeter', outline.length)
cores = [Polygon(c['polygon']) for c in data['cores']]
core_u = unary_union(cores)
print('core area', core_u.area)
for i,c in enumerate(data['cores']):
    p = Polygon(c['polygon'])
    print(i, c['type'], 'area %.3f'%p.area, 'dist to outline edge %.3f'%p.exterior.distance(outline.exterior), 'bounds', [round(v,2) for v in p.bounds])

for f in (0.2,0.25,0.3):
    inner = outline.buffer(-f, join_style=2)
    print('facade', f, 'band area %.2f'%(outline.area-inner.area), 'inner area %.2f'%inner.area,
          'usable (inner-cores) %.2f'%(inner.difference(core_u).area))

# edge directions
print('\noutline edges (len, angle mod 180):')
cs = list(outline.exterior.coords)
tot = outline.length
for a,b in zip(cs[:-1],cs[1:]):
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    if L < 0.05: continue
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    print('  (%.2f,%.2f)-(%.2f,%.2f) len %.2f (%.1f%%) ang %.2f' % (a[0],a[1],b[0],b[1],L,100*L/tot,ang))
