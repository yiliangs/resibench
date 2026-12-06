import json, math
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from geom import U, V, to_local, to_global, OL, ol_poly, core_polys, PLATE

FAC = 0.3
walls = []   # (path_local, thickness)
labels = []  # (at_local, type, unit)
doors = []   # (at_local, width, kind)

def W(path, th):
    walls.append((path, th))
def L(at, typ, unit=None):
    labels.append((at, typ, unit))
def D(at, w, kind):
    doors.append((at, w, kind))

def rect(s0,s1,t0,t1):
    return [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]

# ---------------- PUBLIC CORRIDOR (NW dip around shaft G) ----------------
# band t[2.11,3.41]; dip s[21.5,24.5] down to t0.5; C s[30.7,33.93] t[1.8,3.2]
# corridor NW boundary wall
W([(11.52,2.035),(21.5,2.035),(21.5,0.425),(24.5,0.425),(24.5,2.035),(30.7,2.035),(30.7,1.725),(33.93,1.725)],0.15)
# corridor SE boundary wall
W([(11.52,3.485),(32.0,3.485),(32.0,3.275),(33.93,3.275)],0.15)
# shaft G box (shaft s[22.926,23.097] t[1.873,4.41])
W([(22.855,1.805),(22.855,4.485)],0.15)
W([(23.175,1.805),(23.175,4.485)],0.15)
W([(22.855,1.805),(23.175,1.805)],0.15)
W([(22.855,4.485),(23.175,4.485)],0.15)
L((28.0,2.76),'corridor')
L((22.2,1.1),'corridor')

# ---------------- UNIT 0 (SW, 2.5 room) ----------------
# demising east wall s=11.42 (faces 11.32/11.52), t[-3.36,3.41]
W([(11.42,-3.36),(11.42,3.41)],0.2)
# bedroom/south wall t=0.375 th0.3 embeds shafts A,B
W([(5.85,0.375),(11.32,0.375)],0.3)
# bath+storage / hall+living  s=7.925
W([(7.925,0.525),(7.925,8.15)],0.15)
# hall/living t=1.925
W([(8.0,1.925),(11.32,1.925)],0.15)
# bath/storage t=3.485
W([(5.85,3.485),(7.85,3.485)],0.15)
# storage top t=8.025
W([(5.85,8.025),(7.85,8.025)],0.15)
# living/kitchen-ext open boundary s=11.52 zero thickness t[3.56,8.15]
W([(11.52,3.56),(11.52,8.15)],0.0)
# close living NE corner t=3.485 s[11.32,11.52]
W([(11.32,3.485),(11.52,3.485)],0.15)
# kitchen ext east wall s=14.045 th0.35 t[3.41,8.15]
W([(14.045,3.41),(14.045,8.15)],0.35)
L((8.5,-1.6),'bedroom',0)          # bedroom s[5.85,11.32] t[-3.36,0.225]
L((9.7,5.0),'living',0)            # living s[8.0,11.52] t[2.0,8.15]
L((12.7,5.8),'kitchen',0)          # kitchen ext s[11.52,13.87] t[3.56,8.15]
L((9.7,1.2),'corridor',0)          # hall s[8.0,11.32] t[0.525,1.85]
L((6.8,2.0),'bathroom',0)          # bath s[5.85,7.85] t[0.525,3.41]
L((6.8,5.7),'storeroom',0)         # storage s[5.85,7.85] t[3.56,7.95]
D((11.42,2.76),0.95,'entrance')
D((10.9,1.925),0.9,'room')         # hall-living
D((10.5,0.375),0.9,'room')         # hall-bedroom
D((7.925,1.2),0.8,'room')          # hall-bath
D((7.925,5.5),0.8,'room')          # living-storage

# ---------------- UNIT 1 (NW middle, 3.5 room) ----------------
# west wall s=14.045 th0.35 t[-3.36,2.11] embeds shaft C
W([(14.045,-3.36),(14.045,2.11)],0.35)
# east wall s=33.715 th0.45 t[-2.43,1.8] embeds shaft D
W([(33.715,-2.43),(33.715,1.8)],0.45)
# bed1 full depth s[14.22,17.5]; bed2 s[17.65,21.35] t[-3.36,0.66]; hallW t[0.81,1.96]
W([(17.575,-3.36),(17.575,1.96)],0.15)   # bed1/bed2+hallW
W([(17.65,0.735),(21.35,0.735)],0.15)    # bed2/hallW
W([(21.425,-3.36),(21.425,0.735)],0.15)  # bed2 east / dip  (bed2 ends 21.35)
# hallW/hallDip connector wall t=0.55 s[21.35,21.5]
W([(21.35,0.55),(21.5,0.55)],0.15)
# bath dip NW s[21.65,23.4] t[-3.36,-0.65]; hallDip t[-0.5,0.475]
W([(21.65,-0.575),(23.4,-0.575)],0.15)   # bath/hallDip
W([(21.65,-3.36),(21.65,-0.575)],0.15)   # bath west
W([(23.4,-3.36),(23.4,-0.575)],0.15)     # bath east
# hallDip east / living  s=24.575 (dip east wall already at 24.5 corridor side)
W([(24.575,-2.43),(24.575,0.475)],0.15)
# living s[24.65,30.65] t[-2.43,1.65]; kitchen open s[30.8,33.49]
W([(30.725,-2.43),(30.725,1.65)],0.0)    # living/kitchen open
L((15.8,-0.7),'bedroom',1)         # bed1 s[14.22,17.5] t[-3.36,1.96]
L((19.5,-1.3),'bedroom',1)         # bed2 s[17.65,21.35] t[-3.36,0.66]
L((19.5,1.4),'corridor',1)         # hallW s[17.65,21.35] t[0.81,1.96]
L((22.5,-1.9),'bathroom',1)        # bath s[21.65,23.4] t[-3.36,-0.65]
L((23.0,0.0),'corridor',1)         # hallDip s[21.5,24.5] t[-0.5,0.475]
L((27.5,-0.4),'living',1)          # living s[24.65,30.65] t[-2.43,1.65]
L((32.1,-0.4),'kitchen',1)         # kitchen s[30.8,33.49] t[-2.43,1.65]
D((15.0,2.035),0.95,'entrance')    # entrance into bed1?? -> must be public; fix below
D((17.575,1.3),0.9,'room')         # hallW-bed1
D((19.5,0.735),0.9,'room')         # hallW-bed2
D((21.425,0.0),0.9,'room')         # hallW-hallDip (via t gap) approx
D((22.5,-0.575),0.8,'room')        # hallDip-bath
D((24.575,0.0),0.9,'room')         # hallDip-living
D((32.0,1.725),0.95,'entrance')    # placeholder

# ---------------- UNIT 3 (SE middle, 4.5 room) ----------------
# west wall s=14.045 th0.35 t[3.41,8.15] shared with unit0 ext (already drawn)
# east wall s=33.83 th0.2 t[3.35,9.07]
W([(33.83,3.35),(33.83,9.07)],0.2)
# hall NW t[3.56,4.75]; bedrooms SE t[4.9,..]
W([(15.0,4.825),(28.0,4.825)],0.15)      # hall/bedrooms
W([(15.0,3.56),(15.0,4.825)],0.15)       # hall west end
W([(28.0,3.56),(28.0,4.825)],0.15)       # hall east end
W([(19.075,4.9),(19.075,8.15)],0.15)     # bed1/bed2
W([(23.075,4.9),(23.075,8.61)],0.15)     # bed2/bed3
W([(26.425,4.9),(26.425,9.09)],0.15)     # bed3/living
# living east; kitchen open; baths
W([(26.5,7.425),(29.0,7.425)],0.0)       # living/kitchen open
W([(29.0,7.425),(29.0,9.09)],0.15)       # kitchen east
W([(31.325,4.9),(31.325,8.2)],0.15)      # living/baths
W([(31.4,6.775),(33.73,6.775)],0.15)     # bath1/bath2
L((16.6,6.5),'bedroom',3)          # bed1 s[14.22,19.0] t[4.9,8.15]
L((21.0,6.7),'bedroom',3)          # bed2 s[19.15,23.0] t[4.9,8.61]
L((24.7,7.0),'bedroom',3)          # bed3 s[23.15,26.35] t[4.9,9.09]
L((21.0,4.15),'corridor',3)        # hall s[15,28] t[3.56,4.75]
L((28.5,6.0),'living',3)           # living
L((27.7,8.3),'kitchen',3)          # kitchen s[26.5,29.0] t[7.5,9.09]
L((32.5,5.8),'bathroom',3)         # bath1 s[31.4,33.73] t[4.9,6.7]
L((32.5,7.5),'bathroom',3)         # bath2 s[31.4,33.73] t[6.85,8.2]
D((27.5,3.485),0.95,'entrance')    # entrance into hall
D((16.6,4.825),0.9,'room')         # hall-bed1
D((21.0,4.825),0.9,'room')         # hall-bed2
D((24.7,4.825),0.9,'room')         # hall-bed3
D((26.425,6.0),0.9,'room')         # hall-living (approx)
D((31.325,5.8),0.8,'room')         # living-bath1
D((31.325,7.5),0.8,'room')         # living-bath2

# ---------------- UNIT 2 (NE end, 5.5 room) ----------------
# west wall s=36.48 th0.4 t[-2.43,3.04] embeds shaft E
W([(36.48,-2.43),(36.48,3.04)],0.4)
# SE strip north wall t=3.14 th0.2 s[33.93,36.28]
W([(33.93,3.14),(36.28,3.14)],0.2)
# SE strip west wall s=34.005 th0.3 t[3.24,4.9] embeds shaft F
W([(34.005,3.24),(34.005,4.9)],0.3)
W([(34.005,4.9),(36.48,4.9)],0.15)      # strip north rooms
W([(36.48,3.04),(36.48,9.07)],0.2)      # main west upper
# internal: living NE corner, bedrooms, kitchen, 2 baths
W([(40.0,-2.43),(40.0,9.07)],0.15)      # split west bedrooms / east living
W([(40.0,3.0),(45.65,3.0)],0.15)        # living/kitchen+beds
W([(42.8,3.0),(42.8,9.07)],0.15)
W([(40.0,6.0),(42.8,6.0)],0.15)
W([(36.68,3.0),(40.0,3.0)],0.15)
W([(38.3,-2.43),(38.3,3.0)],0.15)
L((43.5,6.0),'living',2)
L((44.0,1.0),'bedroom',2)
L((41.3,7.5),'bedroom',2)
L((41.3,4.5),'kitchen',2)
L((38.3,6.0),'bedroom',2)
L((37.4,1.0),'bathroom',2)
L((39.1,1.0),'bathroom',2)
L((37.4,4.0),'corridor',2)
D((35.0,3.14),0.95,'entrance')

# ---------------- emit ----------------
def emit():
    out = {'facade':FAC,'walls':[],'labels':[],'doors':[]}
    for path,th in walls:
        gp = [list(map(lambda v:round(v,2), to_global(p))) for p in path]
        out['walls'].append({'path':gp,'thickness':th})
    for at,typ,unit in labels:
        g = list(map(lambda v:round(v,2), to_global(at)))
        d = {'at':g,'type':typ}
        if unit is not None: d['unit']=unit
        out['labels'].append(d)
    for at,w,kind in doors:
        g = list(map(lambda v:round(v,2), to_global(at)))
        out['doors'].append({'at':g,'width':w,'kind':kind})
    return out

if __name__=='__main__':
    out = emit()
    json.dump(out, open('/home/agent/work/layout.json','w'))
    print('walls',len(walls),'labels',len(labels),'doors',len(doors))
