import json
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
lay=json.load(open('/home/agent/work/layout.json'))
for w in lay['walls']:
    if w['thickness']==0: print(w['path'])
