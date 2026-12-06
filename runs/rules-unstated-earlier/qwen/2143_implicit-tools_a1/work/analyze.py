import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None
# extract json from prompt.md
txt = open('/home/agent/work/prompt.md').read()
s = txt.index('{"floor_id"')
e = txt.index('\n', s)
data = json.loads(txt[s:e])
json.dump(data, open('/home/agent/work/input.json','w'))

outline = Polygon(data['outline'])
print('area', outline.area, 'valid', outline.is_valid)
mrr = outline.minimum_rotated_rectangle
print('mrr', list(mrr.exterior.coords))
xs = [p[0] for p in mrr.exterior.coords]
ys = [p[1] for p in mrr.exterior.coords]
# angle from first edge
c = list(mrr.exterior.coords)
import numpy as np
e0 = (c[1][0]-c[0][0], c[1][1]-c[0][1])
e1 = (c[2][0]-c[1][0], c[2][1]-c[1][1])
print('edges', e0, e1)
ang = math.degrees(math.atan2(e0[1], e0[0]))
print('angle', ang)
