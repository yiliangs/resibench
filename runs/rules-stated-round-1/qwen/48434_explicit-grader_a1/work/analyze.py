import json, math
from shapely.geometry import Polygon, Point
import numpy as np

data = json.loads(open('/home/agent/work/input.json').read())
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)
verts = data['outline']
n = len(verts)
from collections import defaultdict
dirs = defaultdict(float)
total = 0
for i in range(n):
    x1,y1 = verts[i]; x2,y2 = verts[(i+1)%n]
    L = math.hypot(x2-x1,y2-y1)
    total += L
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90
    dirs[round(a,1)] += L
for a,L in sorted(dirs.items(), key=lambda kv:-kv[1])[:15]:
    print(f'angle mod90 {a}: {L:.1f} ({100*L/total:.1f}%)')
print('total perimeter', total)
for c in data['cores']:
    p = Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon'].get('holes'))
    print(c['type'], 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds), 'centroid', tuple(round(v,2) for v in p.centroid.coords[0]))
    print('  inside outline?', outline.contains(p), 'dist to boundary', round(outline.boundary.distance(p),3))
