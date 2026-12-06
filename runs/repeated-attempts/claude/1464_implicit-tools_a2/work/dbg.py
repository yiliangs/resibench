import json
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from frame import tol
d=json.load(open('in.json')); L=json.load(open('layout.json'))
outline=Polygon(d['outline'])
band=outline.difference(outline.buffer(-L['facade'],join_style=2))
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]+[band])
for c in d['cores']:
    p=Polygon(c['polygon']); diff=p.buffer(0.03,join_style=2).difference(p).difference(wb)
    if diff.area>1e-4: print(c['type'],[tol(q) for q in c['polygon']][:2],round(diff.area,4), [tol(q) for q in diff.representative_point().coords])
