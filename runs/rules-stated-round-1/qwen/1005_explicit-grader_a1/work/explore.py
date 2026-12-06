import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'len', outline.length)

# edge directions weighted
from collections import defaultdict
edges = list(zip(data['outline'], data['outline'][1:]+data['outline'][:1]))
tot = sum(math.dist(a,b) for a,b in edges)
for a,b in edges:
    L = math.dist(a,b)
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    print(f"{a} -> {b}  L={L:.2f} ang={ang:.2f} ({100*L/tot:.1f}%)")
