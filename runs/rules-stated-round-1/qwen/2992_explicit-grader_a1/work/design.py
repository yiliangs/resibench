import json, math
from collections import defaultdict
from geom import *

# ---- unit 0 cells (u0,v0,u1,v1,type) ----
# box u[3.0,16.062] v[-2.0,8.5]; extremes are facade
U0 = [
 (3.0,-2.0,7.0,8.5,'balcony'),
 (7.0,-2.0,13.0,3.0,'living'),
 (13.0,-2.0,16.062,1.5,'dining'),
 (13.0,1.5,16.062,6.5,'corridor'),
 (13.0,6.5,16.062,8.5,'storeroom'),
 (7.0,3.0,10.0,8.5,'bedroom'),
 (10.0,3.0,13.0,5.5,'kitchen'),
 (10.0,5.5,13.0,8.5,'bathroom'),
]
# ---- unit 1 cells ----
U1 = [
 (18.603,2.7,21.29,8.5,'living'),
 (21.29,2.7,33.0,4.1,'corridor'),
 (21.29,4.1,24.05,5.83,'kitchen'),
 (21.29,5.91,24.05,7.84,'bathroom'),
 (24.05,4.1,28.5,8.5,'bedroom'),
 (28.5,4.1,33.0,8.5,'bedroom'),
 (18.603,-2.0,24.0,2.7,'bedroom'),
 (24.0,-2.0,28.5,2.7,'bedroom'),
 (28.5,-2.0,35.5,2.7,'dining'),
 (33.0,2.7,35.5,4.1,'corridor'),
 (33.0,4.1,35.5,6.5,'bathroom'),
 (33.0,6.5,35.5,8.5,'storeroom'),
 (35.5,-2.0,39.8,8.5,'balcony'),
]

def gen_walls(cells, unit, facade_lines, core_lines):
    # facade_lines: set of ('u',val) or ('v',val) that are facade (skip)
    # core_lines: dict coord->thickness for stair faces
    segs = {}
    for (u0,v0,u1,v1,typ) in cells:
        edges = [
            ('v',v0,u0,u1), ('v',v1,u0,u1),
            ('u',u0,v0,v1), ('u',u1,v0,v1),
        ]
        for orient, c, a, b in edges:
            key = (orient, round(c,3))
            if key in facade_lines:
                continue
            t = core_lines.get(key, 0.15)
            # segment along orient at coord c from a to b
            seg = (orient, round(c,3), round(min(a,b),3), round(max(a,b),3), t)
            segs[seg] = t
    # merge collinear overlapping segments per (orient,coord,thickness)
    groups = defaultdict(list)
    for (orient,c,a,b,t) in segs:
        groups[(orient,c,t)].append((a,b))
    walls = []
    for (orient,c,t), ivs in groups.items():
        ivs.sort()
        merged = []
        for a,b in ivs:
            if merged and a <= merged[-1][1]+1e-6:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a,b])
        for a,b in merged:
            if orient=='v':
                path = [[a,c],[b,c]]
            else:
                path = [[c,a],[c,b]]
            walls.append((path,t))
    return walls

fac0 = {('u',3.0),('v',-2.0),('v',8.5)}
core0 = {('u',16.062):0.2}
fac1 = {('u',39.8),('v',-2.0),('v',8.5)}
core1 = {('u',18.603):0.2}

walls = []
walls += gen_walls(U0,0,fac0,core0)
walls += gen_walls(U1,1,fac1,core1)

# shaft rings (enclose internal shafts so rooms don't touch core)
shaft_rings = [
 [[10.84,13.67],[11.0,13.76],[11.19,13.35],[11.02,13.27],[10.84,13.67]],  # S3 in unit0 bath (xy)
]
# convert shaft polygons to uv rings
for c in CORES:
    if c['type']!='shaft': continue
    ring = [xy2uv(p) for p in c['polygon']]
    ring.append(ring[0])
    walls.append((ring,0.2))

# labels (uv points)
labels = []
for (u0,v0,u1,v1,typ) in U0:
    labels.append((( (u0+u1)/2,(v0+v1)/2 ),typ,0))
for (u0,v0,u1,v1,typ) in U1:
    labels.append((( (u0+u1)/2,(v0+v1)/2 ),typ,1))

# doors (uv point, width, kind)
doors = [
 ((16.062,4.0),1.0,'entrance'),   # unit0 entrance on stair face
 ((18.603,3.4),1.0,'entrance'),   # unit1 entrance on stair face
 # unit0 internal
 ((13.0,2.2),0.9,'room'),   # living<->hall (u13 wall, v2.2 within hall1.5-6.5 & living<3)
 ((13.0,0.5),0.9,'room'),   # living<->dining (u13 wall)
 ((8.5,3.0),0.9,'room'),    # bedroom<->living (v3 wall)
 ((11.5,3.0),0.9,'room'),   # kitchen<->living (v3 wall u10-13)
 ((13.0,4.5),0.9,'room'),   # kitchen<->hall (u13 wall v3-5.5)
 ((13.0,6.0),0.9,'room'),   # bath<->hall (u13 wall v5.5-6.5)
 ((14.5,6.5),0.9,'room'),   # storeroom<->hall (v6.5 wall)
 ((14.5,1.5),0.9,'room'),   # dining<->hall (v1.5 wall)
 ((7.0,4.0),0.9,'room'),    # balcony<->bedroom (u7.0 wall)
 ((7.0,1.0),0.9,'room'),    # balcony<->living
 # unit1 internal
 ((21.29,3.4),1.2,'room'),  # living<->hall opening (u21.29 v2.7-4.1)
 ((22.5,4.1),0.9,'room'),   # kitchen<->hall
 ((21.29,6.8),0.9,'room'),  # bath1<->living (u21.29 v5.91-7.84)
 ((26.0,4.1),0.9,'room'),   # BR2<->hall
 ((30.5,4.1),0.9,'room'),   # BR3<->hall
 ((21.5,2.7),0.9,'room'),   # BR4<->hall
 ((26.0,2.7),0.9,'room'),   # BR5<->hall
 ((30.5,2.7),0.9,'room'),   # dining<->hall
 ((33.0,3.4),1.2,'room'),   # hall<->corridor ext (u33 v2.7-4.1)
 ((34.0,4.1),0.9,'room'),   # bath2<->corridor
 ((34.0,6.5),0.9,'room'),   # storeroom<->bath2
 ((35.5,1.0),0.9,'room'),   # dining<->balcony
 ((35.5,5.0),0.9,'room'),   # bath2<->balcony? bath2 u33-35.5 v4.1-6.5, balcony u>35.5 -> at u35.5 v5
]

rooms, ua, unl, avail = predict(0.30, walls, labels, doors, verbose=True)
emit(0.30, walls, labels, doors)
print('wrote layout.json; walls', len(walls), 'labels', len(labels), 'doors', len(doors))
