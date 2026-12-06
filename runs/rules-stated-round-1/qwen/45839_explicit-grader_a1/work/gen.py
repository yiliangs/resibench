import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, split
from shapely import affinity

TH = 67.33
OU = 6.22   # u = X - OU
OV = 8.93   # v = Y + OV
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))

def to_orig(u, v):
    X, Y = u + OU, v - OV
    return [round(c*X - s*Y, 2), round(s*X + c*Y, 2)]

def to_uv(p):
    X = c*p[0] + s*p[1]
    Y = -s*p[0] + c*p[1]
    return (X - OU, Y + OV)

outline = [[6.68, 1.31], [6.66, 1.26], [6.16, 1.47], [6.18, 1.53], [4.81, 2.1], [3.67, 2.58], [3.65, 2.54], [3.16, 2.74], [3.31, 3.11], [3.37, 3.09], [3.92, 4.41], [4.17, 5.0], [0.0, 6.74], [0.15, 7.11], [0.16, 7.11], [3.78, 15.77], [8.17, 26.28], [8.54, 26.12], [8.54, 26.11], [16.49, 22.79], [16.49, 22.81], [16.88, 22.65], [16.87, 22.63], [16.9, 22.62], [16.87, 22.56], [17.0, 22.51], [18.72, 21.79], [17.56, 19.02], [17.13, 17.99], [17.2, 17.96], [17.05, 17.59], [17.02, 17.6], [15.01, 12.79], [14.4, 11.32], [10.79, 2.67], [10.81, 2.66], [10.65, 2.29], [10.63, 2.3], [10.62, 2.27], [10.59, 2.29], [10.52, 2.12], [9.8, 0.41], [9.86, 0.39], [9.7, 0.0], [9.18, 0.22], [9.2, 0.26], [8.58, 0.52]]
core = [[12.23, 13.1], [12.22, 13.08], [9.52, 11.98], [10.23, 13.67], [10.29, 13.65], [10.3, 13.63], [10.5, 13.73], [10.49, 13.75], [10.55, 13.88], [10.55, 13.89], [10.47, 14.1], [10.44, 14.09], [10.42, 14.09], [11.12, 15.78]]
cu = [to_uv(p) for p in core]
apex_v = min(p[1] for p in cu)
print('core uv:', [(round(x,3), round(y,3)) for x,y in cu])
print('apex v', round(apex_v,4), 'core u range', round(min(p[0] for p in cu),3), round(max(p[0] for p in cu),3), 'top v', round(max(p[1] for p in cu),3))

FAC = 0.4
B3v = round(apex_v - 0.10, 3)   # corridor south wall centreline, top face at apex

# walls in (u,v)
walls = []
def W(path, t):
    walls.append({'uv': path, 't': t})

# boundary walls
W([(8.0, B3v), (8.0, 11.7)], 0.2)
W([(13.2, -0.2), (13.2, 11.7)], 0.2)
W([(8.0, B3v), (13.2, B3v)], 0.2)
W([(8.0, 7.5), (13.2, 7.5)], 0.2)
# west unit
W([(-2.6, 3.9), (0.35, 3.9), (0.35, 4.35), (8.0, 4.35)], 0.1)
W([(0.35, 5.95), (8.0, 5.95)], 0.1)
W([(0.35, 3.9), (0.35, 7.2)], 0.1)
W([(2.65, -0.2), (2.65, 4.35)], 0.1)
W([(2.65, 2.55), (4.95, 2.55)], 0.1)
W([(4.95, -0.2), (4.95, 4.35)], 0.1)
W([(3.45, 5.95), (3.45, 11.7)], 0.1)
W([(10.05, -0.2), (10.05, B3v)], 0.1)
# east unit
W([(13.2, 4.25), (21.4, 4.25)], 0.1)
W([(13.2, 5.85), (21.4, 5.85)], 0.1)
W([(17.05, 5.85), (17.05, 11.7)], 0.1)
W([(17.05, 7.55), (21.4, 7.55)], 0.1)
W([(15.25, -0.2), (15.25, 4.25)], 0.1)
W([(13.2, 2.35), (15.25, 2.35)], 0.1)
W([(17.7, -0.2), (17.7, 4.25)], 0.1)

labels = [
    # west = unit 1
    ((0.3, 2.3), 'bedroom', 1),      # bedroom3 stub+SW
    ((-0.9, 5.5), 'kitchen', 1),
    ((4.0, 5.15), 'corridor', 1),    # hall
    ((1.9, 8.5), 'bedroom', 1),      # bedroom2 NW
    ((5.7, 8.5), 'living', 1),
    ((3.8, 3.4), 'bathroom', 1),     # bath1
    ((3.8, 1.4), 'storeroom', 1),
    ((6.4, 2.3), 'bedroom', 1),      # bedroom1 SE
    ((11.6, 1.4), 'bathroom', 1),    # bath2 wing
    # east = unit 0
    ((10.6, 9.3), 'bedroom', 0),     # wing bedroom
    ((15.1, 8.5), 'living', 0),
    ((18.9, 9.3), 'bedroom', 0),
    ((18.9, 6.7), 'bathroom', 0),
    ((16.5, 5.05), 'corridor', 0),   # spine
    ((14.2, 3.3), 'bathroom', 0),
    ((14.2, 1.3), 'storeroom', 0),
    ((16.5, 2.3), 'kitchen', 0),
    ((19.2, 2.3), 'bedroom', 0),
    # public
    ((10.6, 6.3), 'corridor', None),
]

doors = [
    ((8.0, 5.3), 1.0, 'entrance'),
    ((0.35, 5.1), 0.85, 'room'),
    ((1.5, 4.35), 0.85, 'room'),
    ((3.8, 4.35), 0.8, 'room'),
    ((6.5, 4.35), 0.85, 'room'),
    ((2.0, 5.95), 0.85, 'room'),
    ((5.7, 5.95), 0.9, 'room'),
    ((10.05, 1.2), 0.8, 'room'),
    ((2.65, 1.4), 0.7, 'room'),
    ((13.2, 5.05), 1.0, 'entrance'),
    ((15.0, 5.85), 1.2, 'room'),
    ((13.2, 9.3), 0.85, 'room'),
    ((17.05, 9.3), 0.85, 'room'),
    ((18.9, 5.85), 0.8, 'room'),
    ((14.2, 4.25), 0.8, 'room'),
    ((16.5, 4.25), 0.85, 'room'),
    ((19.3, 4.25), 0.85, 'room'),
    ((15.25, 1.3), 0.7, 'room'),
]

out = {
    'facade': FAC,
    'walls': [{'path': [to_orig(*p) for p in w['uv']], 'thickness': w['t']} for w in walls],
    'labels': [{'at': to_orig(*p), 'type': t, **({'unit': u} if u is not None else {})} for p, t, u in labels],
    'doors': [{'at': to_orig(*p), 'width': wd, 'kind': k} for p, wd, k in doors],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---- self check ----
P = Polygon(outline)
C = Polygon(core)
inner = P.buffer(-FAC)
bands = [P.difference(inner), C]
for w in out['walls']:
    bands.append(LineString(w['path']).buffer(w['thickness']/2.0))
solid = unary_union(bands)
free = P.difference(solid)
polys = list(free.geoms) if hasattr(free, 'geoms') else [free]
print('n faces', len(polys), 'free area', round(free.area,2), 'plate', round(P.area,2))
tot = {}
unlabeled = 0.0
for poly in polys:
    lab = None
    for L in out['labels']:
        if poly.contains(Point(L['at'])):
            lab = L; break
    if lab is None:
        unlabeled += poly.area
        if poly.area > 0.3:
            print('UNLABELED', round(poly.area,3), [round(x,2) for x in to_uv(poly.centroid.coords[0])])
    else:
        key = (lab['type'], lab.get('unit'))
        tot[key] = tot.get(key, 0) + poly.area
        print(lab['type'], lab.get('unit'), round(poly.area,2), [round(x,2) for x in to_uv(poly.centroid.coords[0])])
print('unlabeled total', round(unlabeled,2))
nets = {}
for (t,u),a in tot.items():
    if u is not None:
        nets[u] = nets.get(u,0)+a
print('nets', {k: round(v,2) for k,v in nets.items()})
print('corridor share', round(tot.get(('corridor',None),0)/P.area*100,2))
print('coverage', round((P.area-unlabeled)/P.area*100,2))
