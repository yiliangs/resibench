import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read()) if False else None

outline_pts = [[3.86,0.09],[3.47,0.0],[0.0,15.16],[0.38,15.25],[0.41,15.12],[4.81,16.13],[5.22,15.87],[5.27,15.67],[7.83,16.26],[9.38,16.62],[12.0,17.21],[12.0,17.22],[11.96,17.41],[12.22,17.81],[16.61,18.82],[16.58,18.98],[16.99,19.07],[20.46,3.92],[20.05,3.82],[20.02,3.93],[15.99,3.01],[15.77,3.14],[15.72,3.17],[14.82,2.96],[8.89,1.61],[8.1,1.42],[8.02,1.31],[7.92,1.15],[3.83,0.21]]
outline = Polygon(outline_pts)
stair = Polygon([[11.43,12.27],[12.26,8.67],[9.63,8.06],[9.63,8.08],[8.69,7.86],[7.87,11.45]])
elev = Polygon([[10.74,9.62],[9.6,9.36],[9.32,10.56],[10.46,10.82]])

# local frame
O = (3.47, 0.0)
eu = (16.58, 3.82); lu = math.hypot(*eu); eu = (eu[0]/lu, eu[1]/lu)
ev = (-3.47, 15.16); lv = math.hypot(*ev); ev = (ev[0]/lv, ev[1]/lv)

def to_global(u, v):
    return (O[0] + u*eu[0] + v*ev[0], O[1] + u*eu[1] + v*ev[1])

def to_local(x, y):
    dx, dy = x-O[0], y-O[1]
    return (dx*eu[0]+dy*eu[1], dx*ev[0]+dy*ev[1])

outline_loc = Polygon([to_local(x,y) for x,y in outline_pts])
print('outline local bounds', outline_loc.bounds)

FAC = 0.3
# walls in local coords: (path, thickness, facade_ends) facade_ends: set of endpoint indices to extend to facade
walls_loc = []
def W(path, t, ends=()):
    walls_loc.append((path, t, ends))

# demising
W([(5.3,-1),(5.3,17)], 0.2, (0,1))
W([(12.1,-1),(12.1,17)], 0.2, (0,1))
# core ring (inner faces on core edges)
W([(6.785,6.415),(10.585,6.415),(10.585,10.265),(6.785,10.265),(6.785,6.415)], 0.15)
# core ring extensions
W([(5.3,6.415),(6.785,6.415)], 0.15)
W([(10.585,6.415),(12.1,6.415)], 0.15)
# unit 0
W([(-1,6.0),(5.3,6.0)], 0.12, (0,))
W([(3.95,6.0),(3.95,13.06)], 0.12)
W([(-1,9.06),(3.95,9.06)], 0.12, (0,))
W([(-1,13.06),(5.3,13.06)], 0.12, (0,))
W([(2.5,13.06),(2.5,17)], 0.12, (1,))
# unit 2
W([(12.1,6.0),(18,6.0)], 0.12, (1,))
W([(13.45,6.0),(13.45,13.06)], 0.12)
W([(13.45,9.06),(18,9.06)], 0.12, (1,))
W([(12.1,13.06),(18,13.06)], 0.12, (1,))
W([(14.7,13.06),(14.7,17)], 0.12, (1,))
# unit 1
W([(9.06,-1),(9.06,3.54)], 0.12, (0,))
W([(9.06,3.54),(9.06,6.415)], 0.0)
W([(9.06,3.54),(12.1,3.54)], 0.12)
W([(10.86,-1),(10.86,3.54)], 0.12, (0,))

# extend facade ends: intersect centreline with outline, pull in 0.1
def extend(path, ends):
    path = list(path)
    if not ends: return path
    a, b = path[0], path[-1]
    line = LineString([a,b])
    inter = outline_loc.intersection(line)
    if inter.is_empty: return path
    # get extreme coords along line direction
    d = (b[0]-a[0], b[1]-a[1]); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
    coords = []
    geoms = inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        coords += list(g.coords)
    ts = [(c[0]-a[0])*d[0]+(c[1]-a[1])*d[1] for c in coords]
    tmin, tmax = min(ts), max(ts)
    if 0 in ends:
        t = tmin + 0.1
        path[0] = (a[0]+t*d[0], a[1]+t*d[1])
    if 1 in ends:
        t = tmax - 0.1
        path[-1] = (a[0]+t*d[0], a[1]+t*d[1])
    return path

walls_out = []
for path, t, ends in walls_loc:
    p = extend(path, ends)
    walls_out.append({"path": [[round(x,2) for x in to_global(u,v)] for u,v in p], "thickness": t})

labels_loc = [
    (2.7,3.0,'living',0), (1.9,7.5,'kitchen',0), (1.9,11.0,'bedroom',0),
    (4.6,9.5,'corridor',0), (1.3,14.1,'storeroom',0), (3.9,14.1,'bathroom',0),
    (14.7,3.0,'living',2), (15.3,7.5,'kitchen',2), (15.3,11.0,'bedroom',2),
    (12.8,9.5,'corridor',2), (15.9,14.1,'storeroom',2), (13.4,14.1,'bathroom',2),
    (7.0,3.5,'living',1), (10.5,5.0,'kitchen',1), (9.9,2.0,'bathroom',1), (11.45,2.0,'storeroom',1),
    (6.05,12.5,'corridor',None),
]
labels_out = []
for u,v,typ,unit in labels_loc:
    g = to_global(u,v)
    lab = {"at":[round(g[0],2),round(g[1],2)],"type":typ}
    if unit is not None: lab["unit"]=unit
    labels_out.append(lab)

doors_loc = [
    (5.3,12.2,1.0,'entrance'), (4.6,6.0,0.85,'room'), (3.95,7.5,0.85,'room'),
    (3.95,11.0,0.85,'room'), (4.6,13.06,0.8,'room'), (1.4,13.06,0.8,'room'),
    (12.1,12.2,1.0,'entrance'), (12.8,6.0,0.85,'room'), (13.45,7.5,0.85,'room'),
    (13.45,11.0,0.85,'room'), (12.8,13.06,0.8,'room'), (15.9,13.06,0.8,'room'),
    (6.0,6.415,1.0,'entrance'), (9.9,3.54,0.8,'room'), (11.45,3.54,0.8,'room'),
    (6.785,8.3,0.9,'room'),
]
doors_out = []
for u,v,w,k in doors_loc:
    g = to_global(u,v)
    doors_out.append({"at":[round(g[0],2),round(g[1],2)],"width":w,"kind":k})

layout = {"facade": FAC, "walls": walls_out, "labels": labels_out, "doors": doors_out}

# ---------- verification in local frame ----------
interior = outline_loc.buffer(-FAC)
core_loc = Polygon([to_local(x,y) for x,y in stair.exterior.coords])
wall_polys = []
zero_lines = []
for path,t,ends in walls_loc:
    p = extend(path,t and ends or ends)
    ls = LineString(p)
    if t>0:
        wall_polys.append(ls.buffer(t/2, cap_style=2, join_style=2))
    else:
        zero_lines.append(ls)
walls_u = unary_union(wall_polys)
region = interior.difference(core_loc).difference(walls_u)
# split by zero lines
if zero_lines:
    from shapely.ops import split
    for zl in zero_lines:
        region = split(region, zl)
faces = [g for g in (region.geoms if hasattr(region,'geoms') else [region]) if g.area>1e-6]
print('num faces', len(faces))
assigned = {}
for i,(u,v,typ,unit) in enumerate(labels_loc):
    pt = Point(u,v)
    hit = [j for j,f in enumerate(faces) if f.contains(pt)]
    if len(hit)!=1:
        print('LABEL PROBLEM', typ, unit, (u,v), hit)
    else:
        assigned[hit[0]] = (typ,unit)
unl = [(j,round(f.area,2)) for j,f in enumerate(faces) if j not in assigned]
print('unlabeled faces:', unl)
tot = {}
for j,f in enumerate(faces):
    if j in assigned:
        typ,unit = assigned[j]
        key = ('corridor-public' if unit is None else f'unit{unit}')
        tot[key] = tot.get(key,0)+f.area
        print(f'{typ:10s} unit={unit} area={f.area:.2f}')
print('totals', {k:round(v,2) for k,v in tot.items()})
covered = sum(f.area for j,f in enumerate(faces) if j in assigned) + walls_u.intersection(interior).area + core_loc.area + (outline.area-interior.area)
print('coverage', covered/outline.area)
# door checks: on a wall centreline?
for (u,v,w,k) in doors_loc:
    ok=False
    for path,t,ends in walls_loc:
        p=extend(path,ends)
        if LineString(p).distance(Point(u,v))<0.02: ok=True
    if not ok: print('DOOR not on wall', u,v,k)
# label clear of walls
for u,v,typ,unit in labels_loc:
    if walls_u.contains(Point(u,v)) or outline_loc.buffer(-FAC).contains(Point(u,v))==False:
        print('LABEL in wall/outside', typ, unit)

json.dump(layout, open('/home/agent/work/layout.json','w'))
print('written')
