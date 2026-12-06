import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
F = lay['facade']
bands = [outline.difference(outline.buffer(-F)), cores]
for w in lay['walls']:
    t = w['thickness']
    bands.append(LineString(w['path']).buffer(max(t,0.004)/2.0, cap_style=2, join_style=2))
free = outline.difference(unary_union(bands))
polys = [free] if free.geom_type=='Polygon' else list(free.geoms) if free.geom_type=='MultiPolygon' else []
polys = [p for p in polys if p.geom_type=='Polygon']
labels = lay['labels']
unit_area={}; merges=[]; unlabeled=[]
for poly in polys:
    labs=[l for l in labels if poly.contains(Point(l['at']))]
    if len(labs)==0:
        if poly.area>0.2: unlabeled.append(poly)
        continue
    if len(labs)>1:
        merges.append((round(poly.area,2),[ (l['type'],l.get('unit')) for l in labs]))
    u=labs[0].get('unit'); typ=labs[0]['type']
    if typ!='balcony' and u is not None:
        unit_area[u]=unit_area.get(u,0)+poly.area
print('components',len(polys))
print('MERGES (missing walls):')
for m in merges: print('  ',m)
print('UNLABELED:')
for p in unlabeled: print('   area',round(p.area,2),'centroid',[round(c,2) for c in p.centroid.coords[0]])
print('UNIT NET:',{k:round(v,1) for k,v in sorted(unit_area.items())},' targets 0:116 1:98 2:72 3:55')
ua=sum(p.area for p in unlabeled)
print('coverage', round(100*(outline.area-ua)/outline.area,1))
