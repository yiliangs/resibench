import json, re, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'\{"floor_id".*\}', txt)
data = json.loads(m.group(0))
json.dump(data, open('/home/agent/work/input.json','w'))

outline = Polygon(data['outline'])
print('area', outline.area, 'claimed', data['plate_area'])
print('bounds', outline.bounds)
cores = [Polygon(c['polygon']) for c in data['cores']]
for c, p in zip(data['cores'], cores):
    print(c['type'], 'area %.2f'%p.area, 'bounds', tuple(round(v,2) for v in p.bounds))
print('core total %.2f' % sum(p.area for p in cores))
print('net programme total', sum(u['net_area'] for u in data['programme']))

# rotate frame: bar direction approx (1,-0.29)
th = math.atan2(-0.29, 1.0)
c, s = math.cos(-th), math.sin(-th)
def rot(p):
    x, y = p
    return (x*c - y*s, x*s + y*c)
# rotation by -th maps direction th to x-axis
ro = Polygon([rot(p) for p in data['outline']])
print('rotated bounds', tuple(round(v,2) for v in ro.bounds))
for i, p in enumerate(cores):
    rp = Polygon([rot(q) for q in p.exterior.coords])
    print(i, data['cores'][i]['type'], 'rot bounds', tuple(round(v,2) for v in rp.bounds))
