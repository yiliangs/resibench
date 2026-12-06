import json
from shapely.geometry import Point
from shapely.ops import unary_union
from convert import build, door_rect, wall_poly, OUTLINE, CORES

spec=json.load(open('/home/agent/work/draft.json'))
# doors on walls?
for d in spec['doors']:
    r=door_rect(d, spec['walls'])
    if r is None: print('DOOR NOT ON WALL', d)
# connectivity with doors cut
polys, interior, wu = build(spec, cut_doors=True)
# assign labels to cut polygons
from collections import defaultdict
unit_polys=defaultdict(set)
lab_poly={}
for i,poly in enumerate(polys):
    for lab in spec['labels']:
        if poly.contains(Point(lab['at'])):
            lab_poly[lab['type']+str(lab.get('unit'))+str(lab['at'])]=i
            u=lab.get('unit')
            if u is not None: unit_polys[u].add(i)
for u,s in sorted(unit_polys.items()):
    print('unit',u,'components after doors:',len(s), '(1 = fully connected)')
# public corridor component
for lab in spec['labels']:
    if lab.get('unit') is None:
        for i,poly in enumerate(polys):
            if poly.contains(Point(lab['at'])):
                print('corridor component area', round(poly.area,2))
# check each label still maps (no label inside wall)
res_missing=[lab for lab in spec['labels'] if not any(poly.contains(Point(lab['at'])) for poly in polys)]
print('labels not in any space:', res_missing)
