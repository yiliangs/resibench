import json, math, itertools
from shapely.geometry import Polygon, LineString, MultiLineString, box, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
th = math.atan2(21.67-20.89, 15.28-13.57)
C, S = math.cos(th), math.sin(th)
def st(x, y): return (x*C + y*S, -x*S + y*C)
def xy(a, b): return (round(a*C - b*S, 2), round(a*S + b*C, 2))
outline = Polygon(data['outline'])
ost = Polygon([st(*p) for p in data['outline']])
cores_st = [Polygon([st(*p) for p in c['polygon']]) for c in data['cores']]

FAC = 0.40
Tbot, Ttop = -2.64, 13.37
CB, CT = 4.09, 6.73          # corridor band
U0E = 12.56
B2 = 23.4                    # north-west / north-east boundary
SB = 24.0                    # south-west public node / unit3 start

# ---------------- walls (st frame): list of (path, thickness) ----------------
W = []
def wall(pts, t): W.append((pts, t))
def seg(s0,t0,s1,t1,t): wall([(s0,t0),(s1,t1)], t)

DEM = 0.20   # demising / core-adjacent
PART = 0.12  # internal partition

# Unit 0 east wall (to lobby/stair B notch) s=12.56 full height
seg(U0E, Tbot, U0E, Ttop, DEM)
# stair B north face wall t=6.06 s12.56-17.25 (unit2 pocket south)
seg(12.56, 6.06, 17.25, 6.06, DEM)
# stair B east face wall s=17.25 t-1.53-6.06
seg(17.25, -1.53, 17.25, 6.06, DEM)
# stair B south face t=-1.53 s12.56-17.25
seg(12.56, -1.53, 17.25, -1.53, DEM)
# stair B landing west s=12.56 t-1.53--0.20 already unit0 east wall covers
# elevator enclosure: west s=12.66 t0.07-1.87, north t=1.87 s12.66-14.36, east s=14.36 t0.07-1.87
seg(12.66, 0.07, 12.66, 1.87, DEM)
seg(12.66, 1.87, 14.36, 1.87, DEM)
seg(14.36, 0.07, 14.36, 1.87, DEM)
# lobby north wall t=6.06 s12.56-14.61 (to unit2 pocket) -- same as stair north? pocket south is 6.06
# lobby east = stair flight west face s=14.61 t-0.19-6.06
seg(14.61, -0.19, 14.61, 6.06, DEM)
# corridor south wall t=CB s17.25-33.57 (unit3 north)
seg(17.25, CB, 33.57, CB, DEM)
# corridor north wall t=CT s17.25-33.57 (unit2/4 south)
seg(17.25, CT, 33.57, CT, DEM)
# stair A enclosure (bar part): south t=4.09 s33.57-41.5 ; north t=6.73 s33.57-41.5 ; west landing s=33.57 t4.70-6.09
seg(33.57, 4.09, 41.5, 4.09, DEM)
seg(33.57, 6.73, 41.5, 6.73, DEM)
seg(33.57, 4.70, 33.57, 6.09, DEM)
# unit2 / unit4 boundary s=B2 t CT-Ttop
seg(B2, CT, B2, Ttop, DEM)
# unit3 west wall s=SB t Tbot-CB  (south-west node east face)
seg(SB, Tbot, SB, CB, DEM)
# south-west node north wall = corridor south already (t CB s17.25-33.57) covers s17.25-SB
# south-west node west = stair B east face s17.25 (t-1.53-6.06) covers t-1.53-CB; below -1.53 to Tbot need wall s17.25
seg(17.25, Tbot, 17.25, -1.53, DEM)
# end block west boundary s=41.5 : north t6.73-TtopEB, south tTbotEB-4.09 (unit1 west walls)
EBTtop, EBTbot = 16.51, -5.71
seg(41.5, 6.73, 41.5, EBTtop, DEM)
seg(41.5, EBTbot, 41.5, 4.09, DEM)
# stair A end-block enclosure: north t6.73 s41.5-45.31 ; south t4.09 s41.5-45.31 ; east s45.31 t4.09-6.73
seg(41.5, 6.73, 45.31, 6.73, DEM)
seg(41.5, 4.09, 45.31, 4.09, DEM)
seg(45.31, 4.09, 45.31, 6.73, DEM)
# shafts enclosure (end block east): around each shaft
seg(47.88, 2.38, 47.88, 4.58, DEM); seg(47.88, 4.58, 48.07, 4.58, DEM); seg(47.88, 2.38, 48.07, 2.38, DEM)
seg(47.89, 6.25, 47.89, 8.44, DEM); seg(47.89, 8.44, 48.07, 8.44, DEM); seg(47.89, 6.25, 48.07, 6.25, DEM)

# ---- internal partitions per unit (added below in room defs) ----
rooms = []  # (unit, type, polygon_st, label_st)
def room(unit, typ, poly, lab): rooms.append((unit, typ, poly, lab))

# UNIT 0  (SW full width s6.17-12.56, t-2.64-13.37) ~89 net
# split: south living+kitchen, north bedrooms, middle hall/bath
u0s0, u0s1 = 6.17, U0E
# vertical partition at s=9.4 separating west(living) east(bedrooms)
seg(9.4, Tbot, 9.4, Ttop, PART)
# west column: living south (t-2.64-5.0), kitchen north (t5.0-13.37)? make living big
seg(u0s0, 5.0, 9.4, 5.0, PART)
room(0,'living', box(u0s0,Tbot,9.4,5.0), (7.8,1.2))
room(0,'kitchen', box(u0s0,5.0,9.4,9.0), (7.8,7.0))
seg(u0s0, 9.0, 9.4, 9.0, PART)
room(0,'bedroom', box(u0s0,9.0,9.4,Ttop), (7.8,11.2))
# east column s9.4-12.56: bedroom south, bath+hall north
seg(9.4, 6.0, u0s1, 6.0, PART)
room(0,'bedroom', box(9.4,Tbot,u0s1,6.0), (11.0,1.7))
seg(9.4, 9.5, u0s1, 9.5, PART)
room(0,'bathroom', box(9.4,6.0,u0s1,9.5), (11.0,7.7))
room(0,'corridor', box(9.4,9.5,u0s1,Ttop), (11.0,11.4))

# UNIT 2 (2.5): pocket s12.56-17.25 t6.06-13.37 + strip s17.25-B2 t6.73-13.37
# living in pocket, bedroom+ kitchen+bath in strip
room(2,'living', box(12.56,6.06,17.25,10.0), (14.9,8.0))
seg(12.56,10.0,17.25,10.0, PART)
room(2,'kitchen', box(12.56,10.0,17.25,Ttop), (14.9,11.7))
# strip: bedroom west, bath+hall east
seg(19.6, CT, 19.6, Ttop, PART)
room(2,'bedroom', box(17.25,CT,19.6,Ttop), (18.4,10.0))
seg(19.6, 10.0, B2, 10.0, PART)
room(2,'bathroom', box(19.6,CT,21.6,10.0), (20.6,8.4))
seg(21.6, CT, 21.6, 10.0, PART)
room(2,'corridor', box(21.6,CT,B2,10.0), (22.5,8.4))
room(2,'storeroom', box(19.6,10.0,B2,Ttop), (21.5,11.7))

# UNIT 4 (3.5): north strip B2-41.5 t6.73-13.37
# rooms along north facade, hall along corridor side
seg(B2, 10.2, 41.5, 10.2, PART)   # facade row depth 6.73-10.2? actually north row t10.2-13.37 (3.17) too shallow
# redo: north row t9.9-13.37 (3.47 deep), south row t6.73-9.9 (hall/kitchen/bath)
rooms = [r for r in rooms if not (r[0]==4)]
W[:] = [w for w in W if not (w[0][0][1]==10.2 and w[0][1][1]==10.2 and w[0][0][0]==B2)]
seg(B2, 9.9, 41.5, 9.9, PART)
# north row partitions
for sx in (28.0, 32.5, 37.0):
    seg(sx, 9.9, sx, Ttop, PART)
room(4,'living', box(B2,9.9,28.0,Ttop), (25.7,11.6))
room(4,'bedroom', box(28.0,9.9,32.5,Ttop), (30.2,11.6))
room(4,'bedroom', box(32.5,9.9,37.0,Ttop), (34.7,11.6))
room(4,'kitchen', box(37.0,9.9,41.5,Ttop), (39.2,11.6))
# south row t6.73-9.9: hall + bath + storage
seg(30.0, CT, 30.0, 9.9, PART)
room(4,'corridor', box(B2,CT,30.0,9.9), (26.7,8.3))
seg(34.0, CT, 34.0, 9.9, PART)
room(4,'bathroom', box(30.0,CT,34.0,9.9), (32.0,8.3))
room(4,'storeroom', box(34.0,CT,41.5,9.9), (37.7,8.3))

# UNIT 3 (3.5): south strip SB-41.5 t-2.64-4.09
seg(SB, 0.9, 41.5, 0.9, PART)  # south facade row t-2.64-0.9 (3.54), north row t0.9-4.09 (hall etc)
for sx in (29.0, 33.5, 37.5):
    seg(sx, Tbot, sx, 0.9, PART)
room(3,'living', box(SB,Tbot,29.0,0.9), (26.5,-0.9))
room(3,'bedroom', box(29.0,Tbot,33.5,0.9), (31.2,-0.9))
room(3,'bedroom', box(33.5,Tbot,37.5,0.9), (35.5,-0.9))
room(3,'kitchen', box(37.5,Tbot,41.5,0.9), (39.5,-0.9))
seg(31.0, 0.9, 31.0, CB, PART)
room(3,'corridor', box(SB,0.9,31.0,CB), (27.5,2.5))
seg(35.0, 0.9, 35.0, CB, PART)
room(3,'bathroom', box(31.0,0.9,35.0,CB), (33.0,2.5))
room(3,'storeroom', box(35.0,0.9,41.5,CB), (38.2,2.5))

# UNIT 1 (4.5): end block minus stair A. north wing, south wing, east strip
# north wing t6.73-16.51 s41.5-48.42 ; south wing t-5.71-4.09 ; east s45.31-48.42 t4.09-6.73
# hall around stair A east end
room(1,'corridor', box(45.31,4.09,47.88,6.73), (46.6,5.4))
# north wing: living NE corner, bedrooms
seg(41.5, 11.6, 48.42, 11.6, PART)
room(1,'living', box(41.5,11.6,48.42,EBTtop), (45.0,14.0))
seg(45.0, 6.73, 45.0, 11.6, PART)
room(1,'bedroom', box(41.5,6.73,45.0,11.6), (43.2,9.2))
room(1,'kitchen', box(45.0,6.73,48.42,11.6), (46.7,9.2))
# south wing
seg(41.5, -0.9, 48.42, -0.9, PART)
room(1,'bedroom', box(41.5,Tbot if False else -5.71,45.0,-0.9), (43.2,-3.3))
seg(45.0, -5.71, 45.0, -0.9, PART)
room(1,'bedroom', box(45.0,-5.71,48.42,-0.9), (46.7,-3.3))
seg(44.0, -0.9, 44.0, 4.09, PART)
room(1,'bathroom', box(41.5,-0.9,44.0,4.09), (42.7,1.6))
room(1,'dining', box(44.0,-0.9,48.42,4.09), (46.2,1.6))

# public spaces
room(None,'corridor', box(12.56,1.87,14.61,6.06), (13.6,4.0))   # lobby
room(None,'corridor', box(17.25,CB,33.57,CT), (25.0,5.4))       # main corridor
room(None,'corridor', box(17.25,Tbot,SB,CB), (20.5,1.0))        # south-west node

# ---------------- build output ----------------
walls_out = [{'path':[xy(*p) for p in pts], 'thickness':t} for pts,t in W]
labels_out = [{'at':xy(*lab), 'type':typ, **({'unit':u} if u is not None else {})} for u,typ,poly,lab in rooms]

# ---------------- verify: reconstruct rooms ----------------
# arrangement lines: wall centerlines + facade inner boundary + core boundaries
lines = []
for pts,t in W:
    if t>0: lines.append(LineString(pts))
inner = ost.buffer(-FAC, join_style=2)
lines.append(inner.boundary)
for c in cores_st:
    lines.append(c.boundary)
# also outline boundary to clip
mls = unary_union(lines)
polys = list(polygonize(mls))
# keep polys inside outline
polys = [p for p in polys if ost.contains(p.representative_point())]
print('reconstructed %d cells, total area %.1f'%(len(polys), sum(p.area for p in polys)))
# assign labels
from collections import defaultdict
unit_area = defaultdict(float)
unlabeled = 0
for p in polys:
    lab = None
    for u,typ,poly,l in rooms:
        if p.contains(Point(l)):
            lab=(u,typ); break
    if lab is None:
        unlabeled += p.area
    else:
        u,typ=lab
        if u is not None: unit_area[u]+=p.area
print('unlabeled area %.1f (%.1f%%)'%(unlabeled, 100*unlabeled/ost.area))
for u in sorted(unit_area): print('unit',u,'net %.1f'%unit_area[u], 'target', data['programme'][u]['net_area'])
cov = sum(p.area for p in polys)/ost.area
print('cell coverage %.1f%%'%(100*cov))

json.dump({'facade':FAC,'walls':walls_out,'labels':labels_out,'doors':[]}, open('/home/agent/work/layout_nodoors.json','w'))
