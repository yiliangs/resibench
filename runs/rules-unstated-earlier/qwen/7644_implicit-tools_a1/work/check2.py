import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
data = json.load(open('input.json')); lay = json.load(open('layout.json'))
outline = Polygon(data['outline']); FAC = lay['facade']
interior = outline.difference(outline.boundary.buffer(FAC))
cores = [Polygon(c['polygon']) for c in data['cores']]
bands = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2) for w in lay['walls'] if w['thickness']>0]
solid = interior.difference(unary_union(bands)).difference(unary_union(cores))
faces = [f for f in polygonize(unary_union([solid.boundary]+[LineString(w['path']) for w in lay['walls'] if w['thickness']==0])) if f.area>0.3]
for l in lay['labels']:
    p = Point(l['at']); hit=[f for f in faces if f.contains(p)]
    if not hit: print('MISS', l); continue
    f=hit[0]; d=f.distance(outline.boundary)
    day = d <= FAC+0.02
    flag=''
    if l['type'] in ('living','bedroom','kitchen') and not day: flag='  <-- NO DAYLIGHT'
    if l['type']=='bedroom' and f.area<10: flag+='  <-- bedroom<10'
    if l['type']=='living' and f.area<14: flag+='  <-- living<14'
    if l['type']=='bathroom' and f.area<3: flag+='  <-- bath<3'
    print(f"{l['type']:9s} u={l.get('unit')} area={f.area:6.2f} facade_dist={d:4.2f}{flag}")
# door widths / placement sanity
for d in lay['doors']:
    if d['kind']=='room' and d['width']<0.8: print('narrow room door', d)
# unused faces
labpts=[Point(l['at']) for l in lay['labels']]
un=[f for f in faces if not any(f.contains(p) for p in labpts)]
print('unused faces', [(round(f.area,2), tuple(round(q,1) for q in f.centroid.coords[0])) for f in un])
