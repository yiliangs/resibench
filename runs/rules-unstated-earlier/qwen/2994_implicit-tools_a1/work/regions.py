import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
ang = 25.0
R = lambda g: affinity.rotate(g, -ang, origin=(0,0))
out = R(Polygon(data['outline']))
cores = [R(Polygon(c['polygon'])) for c in data['cores']]
core_u = unary_union(cores)
free = out.difference(core_u)
print('free', free.area)
sw = free.intersection(box(-10,-10,15.04,20))
ne = free.intersection(box(17.62,-10,50,20))
print('SW gross', sw.area, 'NE gross', ne.area)
for f in (0.2,0.25,0.3):
    inner = out.buffer(-f, join_style=2)
    print('facade',f,'inner area',inner.difference(core_u).area,
          'SW', inner.difference(core_u).intersection(box(-10,-10,15.04,20)).area,
          'NE', inner.difference(core_u).intersection(box(17.62,-10,50,20)).area)
print('SW bounds', sw.bounds, 'NE bounds', ne.bounds)
