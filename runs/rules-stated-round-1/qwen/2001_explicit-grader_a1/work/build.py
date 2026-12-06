import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely import affinity
from shapely.ops import unary_union, polygonize

data = json.load(open('input.json'))
TH = 6.34
def rot(p): return affinity.rotate(p, TH, origin=(0,0))
def inv(p): return affinity.rotate(p, -TH, origin=(0,0))
outline = rot(Polygon(data['outline']))
cores = [rot(Polygon(c['polygon'])) for c in data['cores']]
coreU = unary_union(cores)
FAC = 0.3
inner = outline.buffer(-FAC, join_style=2)

# walls in rotated frame: (path, thickness)
W = []
def w(path, t): W.append((path, t))

# global / demising
w([[1.0,12.15],[13.0,12.15]], 0.2)          # corridor south (unit1)
w([[13.0,12.15],[13.0,13.57]], 0.2)         # corridor east
w([[0.4,13.57],[6.0,13.57]], 0.2)           # corridor north west seg (unit2 hall)
w([[8.42,13.57],[8.42,28.4]], 0.2)          # unit2/unit0 + stair west
w([[9.69,16.13],[13.1,16.13]], 0.2)         # unit0 / stair north
w([[9.74,16.03],[9.74,17.24]], 0.2)         # unit0 / stair strip east
w([[8.42,17.24],[9.84,17.24]], 0.2)         # unit0 / stair strip north
w([[6.0,13.57],[6.0,16.0]], 0.2)            # lift lobby west (unit2 hall)
w([[6.0,16.0],[8.42,16.0]], 0.2)            # lift lobby north (unit2 bath)
# shaft rings
w([[5.99,19.56],[8.32,19.56]], 0.1)         # shaft1 closet south
w([[5.99,19.56],[5.99,20.0]], 0.1)          # shaft1 closet west
w([[6.06,11.22],[7.12,11.22],[7.12,11.48],[6.06,11.48],[6.06,11.22]], 0.1)  # shaft2
w([[8.98,22.94],[9.25,22.94],[9.25,23.48],[8.98,23.48],[8.98,22.94]], 0.1)  # shaft3
w([[8.94,6.15],[9.18,6.15],[9.18,6.65],[8.94,6.65],[8.94,6.15]], 0.1)       # shaft4

# unit 1 internal
w([[4.9,8.0],[4.9,12.15]], 0.12)            # hall west (bedA)
w([[6.0,8.0],[6.0,12.15]], 0.12)            # hall east (bath1/store)
w([[6.0,8.0],[9.5,8.0]], 0.12)              # living north (store/bedC)
w([[4.9,8.0],[6.0,8.0]], 0.0)               # hall/living open
w([[9.5,8.0],[13.7,8.0]], 0.12)             # bedC/kitchen
w([[13.0,12.15],[13.7,12.15]], 0.12)        # bath2 north / bedC sliver
w([[6.0,10.0],[8.0,10.0]], 0.12)            # store/bath1
w([[8.0,8.0],[8.0,12.15]], 0.12)            # bedC west (store/bath1)
w([[9.5,2.8],[9.5,8.0]], 0.0)               # kitchen/living open
w([[11.8,10.3],[13.7,10.3]], 0.12)          # bath2 south
w([[11.8,10.3],[11.8,12.2]], 0.12)          # bath2 west
w([[13.64,10.3],[13.64,12.2]], 0.12)        # bath2 east
w([[2.0,8.0],[4.9,8.0]], 0.12)              # bedA/bedB
w([[4.9,3.0],[4.9,8.0]], 0.12)              # bedB east (living)

# unit 2 internal
w([[4.4,13.57],[4.4,20.0]], 0.12)           # hall west (living/bed1)
w([[6.0,16.0],[6.0,20.0]], 0.12)            # hall east (bath1/kitchen)
w([[6.0,17.6],[8.32,17.6]], 0.12)           # bath1/kitchen
w([[4.4,20.0],[8.32,20.0]], 0.12)           # bed2 south (hall/kitchen)
w([[1.0,20.0],[4.4,20.0]], 0.12)            # living/bed1
w([[4.4,20.0],[4.4,26.7]], 0.12)            # bed1 east (bed2)

# unit 0 internal
w([[10.3,16.23],[10.3,20.0]], 0.0)          # kitchen/living open
w([[10.3,20.8],[10.3,22.5]], 0.12)          # hall east (bath)
w([[10.3,20.0],[10.3,20.8]], 0.0)           # hall/living open
w([[8.52,20.0],[10.3,20.0]], 0.12)          # kitchen/hall
w([[10.3,20.8],[12.0,20.8]], 0.12)          # living/bath
w([[12.0,20.8],[12.0,22.5]], 0.12)          # bath/living east strip
w([[8.52,22.5],[13.7,22.5]], 0.12)          # bedroom south
w([[8.42,27.0],[9.3,27.0]], 0.12)           # bedroom NW chamfer (avoid acute peak corner)

# labels (rotated frame)
L = [
 (5.45,10.0,'corridor',1),
 (3.4,10.2,'bedroom',1),
 (3.0,6.3,'bedroom',1),
 (7.0,5.5,'living',1),
 (11.5,5.5,'kitchen',1),
 (10.5,9.5,'bedroom',1),
 (7.5,11.8,'bathroom',1),
 (12.7,11.3,'bathroom',1),
 (7.0,9.0,'storeroom',1),
 (3.0,12.86,'corridor',None),
 (5.0,17.0,'corridor',2),
 (2.6,16.5,'living',2),
 (2.8,22.0,'bedroom',2),
 (6.0,23.5,'bedroom',2),
 (7.0,18.8,'kitchen',2),
 (7.0,16.8,'bathroom',2),
 (11.8,18.5,'living',0),
 (9.3,18.5,'kitchen',0),
 (9.3,21.2,'corridor',0),
 (11.0,21.6,'bathroom',0),
 (11.0,24.5,'bedroom',0),
]
# doors (rotated frame): (x,y,width,kind,orientation 'h'=wall horizontal/seg along u, 'v'=along v)
D = [
 (5.45,12.15,0.95,'entrance','h'),
 (4.9,10.5,0.8,'room','v'),
 (4.9,6.5,0.8,'room','v'),
 (8.7,8.0,0.8,'room','h'),
 (6.0,11.0,0.8,'room','v'),
 (12.7,10.3,0.8,'room','h'),
 (6.0,9.0,0.8,'room','v'),
 (5.0,13.57,0.95,'entrance','h'),
 (4.4,16.5,0.9,'room','v'),
 (3.0,20.0,0.8,'room','h'),
 (5.0,20.0,0.8,'room','h'),
 (6.0,18.8,0.8,'room','v'),
 (6.0,16.8,0.8,'room','v'),
 (11.5,16.13,0.95,'entrance','h'),
 (12.8,22.5,0.8,'room','h'),
 (10.3,21.6,0.8,'room','v'),
]

# ---- simulate converter: rooms = components of inner - cores - walls ----
wallpolys = []
for path,t in W:
    ls = LineString(path)
    wallpolys.append(ls.buffer(max(t,0.002)/2, cap_style=1, join_style=1))
wallU = unary_union(wallpolys)
doorpolys=[]
for x,y,wd,k,o in D:
    if o=='h': seg=LineString([(x-wd/2,y),(x+wd/2,y)])
    else: seg=LineString([(x,y-wd/2),(x,y+wd/2)])
    doorpolys.append(seg.buffer(0.003,cap_style=2))
doorU=unary_union(doorpolys)
free = inner.difference(coreU).difference(wallU).difference(doorU)
for tp in [(8.37,23),(8.37,18),(6.0,11.0),(8.0,10.0),(4.9,6.5)]:
    print('wall covers',tp, wallU.contains(Point(tp)))
from shapely.ops import unary_union as uu
parts = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
print('num components', len(parts))
rooms=[]
for x,y,typ,unit in L:
    p=Point(x,y)
    comp=[g for g in parts if g.contains(p)]
    if not comp:
        print('LABEL NOT IN FREE', x,y,typ,unit); continue
    g=max(comp,key=lambda g:g.area)
    rooms.append((typ,unit,g.area,g))
    print(f'{typ:10s} u{unit} area={g.area:6.2f} bounds={[round(v,1) for v in g.bounds]}')
# net per unit
for u in [0,1,2]:
    net=sum(a for t,uu2,a,g in rooms if uu2==u and t!='balcony')
    print('unit',u,'net',round(net,2))
pub=sum(a for t,uu2,a,g in rooms if uu2 is None)
print('public corridor', round(pub,2), 'share', round(pub/data['plate_area']*100,2))
covered = uu([g for t,uu2,a,g in rooms]+[coreU,wallU,outline.difference(inner)]).area
print('coverage', round(covered/outline.area*100,2))

# ---- emit JSON in original frame ----
def back(pt):
    q = inv(Point(pt))
    return [round(q.x,2), round(q.y,2)]
out={'facade':FAC,
 'walls':[{'path':[back(p) for p in path],'thickness':t} for path,t in W],
 'labels':[{'at':back((x,y)),'type':t,**({'unit':u} if u is not None else {})} for x,y,t,u in L],
 'doors':[{'at':back((x,y)),'width':wd,'kind':k} for x,y,wd,k,o in D]}
json.dump(out, open('layout.json','w'), indent=1)
print('wrote layout.json')
