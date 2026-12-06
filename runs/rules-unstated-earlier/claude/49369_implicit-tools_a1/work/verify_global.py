# re-check in global coords
import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('input.json')); o=json.load(open('layout.json'))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p['holes'])
    return Polygon(p)
outline=Polygon(d['outline']); coreu=unary_union([poly(c['polygon']) for c in d['cores']])
inner=outline.buffer(-o['facade'],join_style='mitre')
wb=[LineString(w['path']).buffer(w['thickness']/2,cap_style='flat',join_style='mitre') for w in o['walls'] if w['thickness']>0]
zb=[LineString(w['path']).buffer(0.003,cap_style='flat') for w in o['walls'] if w['thickness']==0]
free=inner.difference(unary_union(wb)).difference(coreu).difference(unary_union(zb))
from collections import defaultdict
ua=defaultdict(float)
for pg in free.geoms:
    labs=[l for l in o['labels'] if pg.contains(Point(l['at']))]
    if len(labs)>1: print('multi',labs)
    if len(labs)==1 and 'unit' in labs[0] and labs[0]['type']!='balcony': ua[labs[0]['unit']]+=pg.area
print({k:round(v,1) for k,v in sorted(ua.items())})
