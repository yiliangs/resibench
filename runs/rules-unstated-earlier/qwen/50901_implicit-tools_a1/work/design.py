import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

INPUT = json.load(open('/home/agent/work/input.json'))
OUTLINE_XY = INPUT['outline']
CORES_XY = [c['polygon'] for c in INPUT['cores']]

t = 0.23155
n = math.hypot(1, t)
eu = (1/n, t/n)
ev = (-t/n, 1/n)
O = (12.17, 0.0)

def to_uv(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*eu[0]+dy*eu[1], dx*ev[0]+dy*ev[1])

def to_xy(p):
    return (O[0]+p[0]*eu[0]+p[1]*ev[0], O[1]+p[0]*eu[1]+p[1]*ev[1])

outline = Polygon([to_uv(p) for p in OUTLINE_XY])
cores = [Polygon([to_uv(p) for p in c]) for c in CORES_XY]
print('plate area', outline.area)
for i,c in enumerate(cores):
    print('core', i, [tuple(round(v,2) for v in pt) for pt in c.exterior.coords])

FACADE = 0.3
inset = outline.buffer(-0.12, join_style=2)   # for clipping wall ends into facade band
usable0 = outline.buffer(-FACADE, join_style=2)

walls = []   # (path_uv, thickness)
def W(path, th, clip=False):
    ls = LineString(path)
    if clip:
        g = ls.intersection(inset)
        if g.is_empty:
            raise RuntimeError('wall outside')
        if g.geom_type == 'MultiLineString':
            for part in g.geoms:
                walls.append((list(part.coords), th))
            return
        ls = g
    walls.append((list(ls.coords), th))

# ---------------- SOUTH ----------------
# unit0 lower (v<9.5) + west block; lobby; unit1 upper (v>13.05)
# demising / public
W([(6.8,8.6),(12.8,8.6)], 0.2, clip=True)          # unit0 / lobby south arm
W([(5.5,8.6),(5.5,12.85)], 0.12)                    # west block east / hall
W([(6.8,8.6),(6.8,12.85)], 0.2)                    # hall / arm+lobby
W([(1.7,13.05),(5.6,13.05)], 0.2, clip=True)
W([(5.5,12.85),(8.3,12.85)], 0.2, clip=True)
W([(5.5,12.85),(5.5,13.05)], 0.2)
W([(6.8,10.37),(8.17,10.37)], 0.0)       # unit0+lobby / unit1
W([(13.9,13.05),(15.5,13.05)], 0.2, clip=True)     # unit1 south east of elevator
W([(0.0,23.26),(15.5,23.26)], 0.25, clip=True)     # south / north demising
# stair1 ring + elevator1 ring + gap wall
st1 = cores[0]; el1 = cores[1]
W(list(st1.buffer(0.1, join_style=2).exterior.coords), 0.2)
W(list(el1.buffer(0.1, join_style=2).exterior.coords), 0.2)
W([(12.53,11.55),(12.53,13.15)], 0.3)
# unit0 internal
W([(5.5,0.0),(5.5,9.1)], 0.12)
W([(6.8,7.8),(6.8,8.6)], 0.0)                     # hall west (lower)
W([(6.8,0.0),(6.8,3.0)], 0.0)                      # hall / dining open
W([(6.8,3.0),(6.8,7.8)], 0.12)                     # hall / living
W([(6.8,7.8),(8.0,7.8)], 0.12)                     # entry nook
W([(8.0,7.8),(8.0,8.6)], 0.12)
W([(6.8,3.0),(10.2,3.0)], 0.0)                     # living / dining open
W([(10.2,0.0),(10.2,3.0)], 0.0)                    # dining / kitchen open
W([(10.2,3.0),(12.7,3.0)], 0.12, clip=True)         # living / kitchen
W([(0.0,1.8),(2.2,1.8)], 0.12, clip=True)
W([(2.2,0.0),(2.2,1.8)], 0.12, clip=True)
W([(0.0,3.81),(5.5,3.81)], 0.12, clip=True)        # bed1 / bed2
W([(-1.0,6.6),(5.5,6.6)], 0.12, clip=True)         # bed2 / bed3
W([(-1.0,8.6),(5.5,8.6)], 0.12, clip=True)         # bed3 / west block
W([(2.3,8.6),(2.3,11.0)], 0.12)                    # bath2 / bath1
W([(-1.0,11.0),(5.5,11.0)], 0.12, clip=True)       # baths / bed4
# unit1 internal
W([(5.6,13.05),(5.6,23.26)], 0.12)       # hall west
W([(6.9,12.85),(6.9,17.0)], 0.12)                  # hall / living
W([(6.9,17.0),(6.9,19.8)], 0.0)                    # hall / dining open
W([(6.9,19.8),(6.9,23.26)], 0.12)        # hall / kitchen
W([(1.7,16.5),(5.6,16.5)], 0.12, clip=True)
W([(1.7,19.9),(5.6,19.9)], 0.12, clip=True)
W([(6.9,17.0),(11.6,17.0)], 0.0)                   # living / dining open
W([(11.6,17.0),(15.5,17.0)], 0.12, clip=True)      # living / baths
W([(11.6,17.0),(11.6,23.26)], 0.12)      # dining,kitchen / bath1,bed1
W([(13.6,17.0),(13.6,19.6)], 0.12)                 # bath1 / bath2
W([(11.6,19.6),(15.5,19.6)], 0.12, clip=True)      # baths / bed1
W([(6.9,20.4),(11.6,20.4)], 0.0)                   # dining / kitchen open
W([(6.9,21.6),(8.6,21.6)], 0.12)                   # store
W([(8.6,21.6),(8.6,23.26)], 0.12)
# ---------------- NORTH ----------------
st2 = cores[3]; el2 = cores[2]
W(list(st2.buffer(0.1, join_style=2).exterior.coords), 0.2)
W(list(el2.buffer(0.1, join_style=2).exterior.coords), 0.2)
W([(10.85,33.07),(10.85,34.5)], 0.3)
# lobby north: u 3.9-6.57 x 33.17-35.81
W([(3.9,33.0),(3.9,35.9)], 0.2, clip=True)         # lobby west
W([(-2.8,33.17),(3.9,33.17)], 0.2, clip=True)
W([(3.9,33.17),(6.7,33.17)], 0.2)                  # lobby / unit2
W([(3.9,35.81),(6.7,35.81)], 0.2)
W([(-2.8,35.81),(1.5,35.81)], 0.12, clip=True)                  # lobby / unit3
# unit2 internal (v 23.26-33.17)
W([(11.0,23.26),(11.0,30.0)], 0.12)                # living / loggia+bath2
W([(10.0,30.0),(13.8,30.0)], 0.12, clip=True)      # living / kitchen
W([(5.4,23.26),(5.4,33.17)], 0.12)                 # hall west
W([(6.7,23.26),(6.7,30.0)], 0.0)                   # hall / living open
W([(6.7,30.0),(6.7,33.17)], 0.12)                  # hall / dining
W([(6.7,30.0),(10.0,30.0)], 0.0)                   # living / dining open
W([(10.0,30.0),(10.0,33.17)], 0.0)                 # dining / kitchen open
W([(0.0,26.7),(5.4,26.7)], 0.12, clip=True)
W([(0.0,30.0),(5.4,30.0)], 0.12, clip=True)
W([(9.5,23.26),(9.5,25.6)], 0.12)                  # bath1
W([(9.5,25.6),(11.3,25.6)], 0.12)
# unit3 internal
W([(-2.8,43.3),(11.1,43.3)], 0.12, clip=True)      # rooms / loggia top
W([(4.6,37.1),(4.6,43.3)], 0.12)
W([(4.6,35.81),(4.6,37.1)], 0.0)
W([(1.5,35.81),(3.9,35.81)], 0.0)                  # hall west
W([(5.9,37.1),(5.9,43.3)], 0.12)                   # hall east
W([(-2.8,37.1),(4.6,37.1)], 0.12, clip=True)       # hall arm north
W([(5.9,37.1),(11.1,37.1)], 0.12, clip=True)        # living / bath2+store
W([(1.5,33.17),(1.5,35.81)], 0.12)                 # bed1 / hall west arm
W([(0.5,35.81),(0.5,37.1)], 0.12)                  # bath1
W([(-2.8,40.4),(4.6,40.4)], 0.12, clip=True)       # bed2 / bed3
W([(5.9,41.0),(11.1,41.0)], 0.0)                   # living / dining,kitchen open
W([(8.6,41.0),(8.6,43.3)], 0.0)                    # dining / kitchen open
W([(5.9,35.81),(5.9,37.1)], 0.12)                  # hall arm / bath2
W([(7.6,35.81),(7.6,37.1)], 0.12)                  # bath2 / store

# ---------------- labels (uv seeds) ----------------
labels = [
 # unit0
 ((10.0,6.0),'living',0), ((8.5,1.5),'dining',0), ((11.4,1.5),'kitchen',0),
 ((6.15,5.0),'corridor',0), ((7.4,8.2),'corridor',0),
 ((3.0,2.5),'bedroom',0), ((1.1,0.9),'balcony',0), ((2.5,5.2),'bedroom',0), ((2.5,8.0),'bedroom',0),
 ((2.5,12.0),'bedroom',0), ((3.9,10.2),'bathroom',0), ((0.7,10.2),'bathroom',0),
 # unit1
 ((6.25,18.0),'corridor',1), ((11.0,15.0),'living',1), ((9.0,18.4),'dining',1),
 ((9.5,22.0),'kitchen',1), ((13.5,21.5),'bedroom',1), ((3.7,14.8),'bedroom',1),
 ((3.7,18.2),'bedroom',1), ((3.7,21.6),'bedroom',1), ((12.6,18.3),'bathroom',1),
 ((14.5,18.3),'bathroom',1), ((7.7,22.4),'storeroom',1),
 # public south
 ((7.5,11.7),'corridor',None), ((9.0,9.5),'corridor',None),
 # unit2
 ((6.05,29.0),'corridor',2), ((8.5,27.5),'living',2), ((8.3,31.5),'dining',2),
 ((11.8,31.5),'kitchen',2), ((2.7,25.0),'bedroom',2), ((2.7,28.3),'bedroom',2),
 ((2.7,31.5),'bedroom',2), ((10.4,24.4),'bathroom',2),  ((12.5,26.0),'balcony',2),
 # public north
 ((5.2,34.5),'corridor',None),
 # unit3
 ((5.25,39.0),'corridor',3), ((3.0,36.45),'corridor',3), ((2.7,34.5),'corridor',3),
 ((0.0,34.5),'bedroom',3), ((8.0,39.0),'living',3), ((7.2,42.0),'dining',3),
 ((9.8,42.0),'kitchen',3), ((1.0,38.7),'bedroom',3), ((1.0,41.8),'bedroom',3),
 ((-1.0,36.4),'bathroom',3), ((6.7,36.4),'bathroom',3), ((8.3,36.4),'storeroom',3),
 ((4.0,44.7),'balcony',3),
]

doors = [
 # south public
 ((7.5,8.6),0.95,'entrance',(1,0)),   # unit0 entry from lobby arm
 ((7.5,12.85),0.95,'entrance',(1,0)), # unit1 entry from lobby
 ((10.0,10.27),0.9,'room',(1,0)),     # stair1 door
 ((12.53,12.35),0.9,'room',(1,0)),    # elevator1 -> stair1
 # unit0 rooms
 ((5.5,2.0),0.8,'room',(0,1)),
 ((1.1,1.8),0.8,'room',(1,0)),
 ((5.5,5.2),0.8,'room',(0,1)),
 ((5.5,8.0),0.8,'room',(0,1)),
 ((5.5,12.0),0.8,'room',(0,1)),
 ((5.5,10.25),0.8,'room',(0,1)),
 ((1.0,8.6),0.8,'room',(1,0)),
 ((6.8,6.0),0.9,'room',(0,1)),
 ((6.8,1.5),0.8,'room',(0,1)),
 # unit1 rooms
 ((5.6,14.8),0.8,'room',(0,1)),
 ((5.6,18.2),0.8,'room',(0,1)),
 ((5.6,21.6),0.8,'room',(0,1)),
 ((6.9,15.0),0.9,'room',(0,1)),
 ((6.9,21.0),0.8,'room',(0,1)),
 ((11.6,18.4),0.8,'room',(0,1)),
 ((11.6,20.0),0.8,'room',(0,1)),
 ((14.4,19.6),0.8,'room',(1,0)),
 ((7.7,21.6),0.7,'room',(1,0)),
 # north public
 ((6.0,33.17),0.95,'entrance',(1,0)),
 ((5.2,35.81),0.95,'entrance',(1,0)),
 ((6.45,34.5),0.9,'room',(1,0)),
 ((10.85,33.8),0.9,'room',(1,0)),
 # unit2 rooms
 ((5.4,25.8),0.8,'room',(0,1)),
 ((5.4,28.3),0.8,'room',(0,1)),
 ((5.4,31.5),0.8,'room',(0,1)),
 ((6.7,31.5),0.8,'room',(0,1)),
 ((9.5,24.4),0.8,'room',(0,1)),
  ((11.0,26.5),0.9,'room',(0,1)),
 # unit3 rooms
 ((1.5,34.5),0.8,'room',(0,1)),
 ((0.5,36.4),0.8,'room',(0,1)),
 ((4.6,38.7),0.8,'room',(0,1)),
 ((4.6,41.8),0.8,'room',(0,1)),
 ((5.9,39.0),0.9,'room',(0,1)),
 ((5.9,36.4),0.7,'room',(0,1)),
 ((8.3,37.1),0.7,'room',(1,0)),
 ((4.0,43.3),0.9,'room',(1,0)),
 ]

# ---------------- compute cells ----------------
bands = [LineString(p).buffer(th/2, cap_style=2, join_style=2) for p,th in walls if th>0]
cuts  = [LineString(p) for p,th in walls if th==0]
usable = usable0
for c in cores: usable = usable.difference(c)
for b in bands: usable = usable.difference(b)
for p,th in walls:
    if th==0:
        usable = usable.difference(LineString(p).buffer(0.002, cap_style=2))
cells = list(usable.geoms) if usable.geom_type=='MultiPolygon' else [usable]
print('n cells', len(cells))

def cell_at(p):
    pt = Point(p)
    for i,c in enumerate(cells):
        if c.covers(pt): return i
    return None

unit_area = {}
assigned = {}
for p,typ,unit in labels:
    i = cell_at(p)
    if i is None:
        print('LABEL MISSED', p, typ, unit); continue
    if i in assigned: print('DUP LABEL cell', i, p, typ)
    assigned[i] = (typ,unit)
    if unit is not None and typ!='balcony':
        unit_area[unit] = unit_area.get(unit,0)+cells[i].area
print('--- unit net areas ---')
for u in sorted(unit_area): print(u, round(unit_area[u],2), 'target', INPUT['programme'][u]['net_area'])
print('--- unused cells ---')
for i,c in enumerate(cells):
    if i not in assigned and c.area>0.05:
        print(i, round(c.area,2), tuple(round(v,2) for v in c.centroid.coords[0]))
print('--- small assigned cells ---')
for i,(typ,u) in assigned.items():
    if cells[i].area < 2.0: print(typ,u,round(cells[i].area,2))
print('--- doors ---')
for p,w,kind,dirv in doors:
    # find wall direction: use given normal hint dirv=(dx,dy) along wall
    d = dirv; nn = (-d[1], d[0])
    a = cell_at((p[0]+nn[0]*0.25, p[1]+nn[1]*0.25))
    b = cell_at((p[0]-nn[0]*0.25, p[1]-nn[1]*0.25))
    ta = assigned.get(a); tb = assigned.get(b)
    print(p, kind, ta, tb)

# ---------------- export ----------------
def r2(p): return [round(p[0],2), round(p[1],2)]
out = {'facade': FACADE,
 'walls': [{'path':[r2(to_xy(p)) for p in path], 'thickness':th} for path,th in walls],
 'labels': [{'at':r2(to_xy(p)), 'type':typ, **({'unit':unit} if unit is not None else {})} for p,typ,unit in labels],
 'doors': [{'at':r2(to_xy(p)), 'width':w, 'kind':kind} for p,w,kind,_ in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
