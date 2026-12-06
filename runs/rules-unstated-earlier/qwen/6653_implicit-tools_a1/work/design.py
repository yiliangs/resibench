import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
outline_xy = Polygon(data['outline'])
d = np.array([6.16-8.25, 11.14-6.75]); d = d/np.linalg.norm(d)
e_v = d; e_u = np.array([d[1], -d[0]])
R = np.array([e_u, e_v])
def to_xy(q):
    q = np.asarray(q, float)
    return q @ R   # rows of R are e_u,e_v ; q@R gives xy
def r2(p): return [round(float(p[0]),2), round(float(p[1]),2)]

F = 0.30  # facade

# ---- parametric layout in uv ----
P = dict(
    dem0_v=6.65,      # unit0 / (stair+corridor) demising centerline (stair south face 6.751)
    dem1_v=11.24,     # unit1 / (stair+corridor) (stair north face 11.134)
    corr_w=14.75,     # corridor west wall (stair east face 14.649)
    # unit0
    u0_split=14.0,    # bedA|bedB
    u0_south_wall=-0.9,
    u0_store=17.0,    # store|bedB  (store east = notch facade 18.35)
    u0_hallN=0.40,    # hall H1 north wall
    u0_hallE=14.76,   # hall H1 east / living west
    u0_h2E=15.96,     # hall H2 east / living+kitchen west
    u0_h3S=5.0,       # bath/WC south wall (hall H3 north)
    u0_h1W=12.3,      # hall H1 west wall (pocket unused west)
    u0_livN=4.0,      # living north / kitchen south
    u0_bedC_e=14.76,  # bedC east (= hall H2 west)
    u0_bedC_n=3.9,    # bedC north
    u0_bath_e=13.0,   # bath|WC
    # unit1
    u1_hallN=12.5,
    u1_bed_e=13.3,
    u1_bed_n=16.9,
    u1_bath_e=15.3,
    u1_kit_s=15.0,
    u1_liv_s=15.0,
    u1_balc_w=14.6,
    u1_balc_s=19.5,
)

walls_uv = []
def W(pts, t): walls_uv.append((pts, t))

# demising unit0
W([(9.50,P['dem0_v']),(21.80,P['dem0_v'])], 0.20)
# demising unit1
W([(9.50,P['dem1_v']),(21.80,P['dem1_v'])], 0.20)
# corridor west wall along stair east
W([(P['corr_w'],P['dem0_v']),(P['corr_w'],P['dem1_v'])], 0.20)

# ---- unit0 ----
W([(P['u0_split'],-5.20),(P['u0_split'],P['u0_south_wall'])],0.12)         # bedA|bedB
W([(9.50,P['u0_south_wall']),(21.80,P['u0_south_wall'])],0.12)             # south bedrooms + balcony north
W([(P['u0_store'],-5.20),(P['u0_store'],P['u0_south_wall'])],0.12)         # store|bedB
W([(9.50,P['u0_hallN']),(P['u0_hallE'],P['u0_hallN'])],0.12)               # H1 north (west part)
W([(P['u0_h1W'],P['u0_south_wall']),(P['u0_h1W'],P['u0_hallN'])],0.12)     # H1 west (pocket)
W([(P['u0_h2E'],P['u0_south_wall']),(P['u0_h2E'],P['dem0_v'])],0.12)       # H2 east / living,kitchen west
W([(P['u0_h2E'],P['u0_livN']),(21.80,P['u0_livN'])],0.12)                 # living north / kitchen south
W([(P['u0_bedC_e'],P['u0_hallN']),(P['u0_bedC_e'],P['u0_bedC_n'])],0.12)   # bedC east
W([(P['u0_bedC_e'],P['u0_h3S']),(P['u0_bedC_e'],P['dem0_v'])],0.12)        # WC east (gap = hall H3)
W([(9.50,P['u0_bedC_n']),(P['u0_hallE'],P['u0_bedC_n'])],0.12)             # bedC north / hall H3 south
W([(9.50,P['u0_h3S']),(P['u0_hallE'],P['u0_h3S'])],0.12)                  # bath/WC south (off H3)
W([(P['u0_bath_e'],P['u0_h3S']),(P['u0_bath_e'],P['dem0_v'])],0.12)        # bath|WC

# ---- unit1 ----
# shaft enclosure (shaft u10.70-11.36 v11.51-12.31)
W([(11.46,11.13),(11.46,12.41),(9.50,12.41)],0.20)
W([(11.46,11.41),(9.50,11.41)],0.20)
W([(P['u1_bed_e'],P['u1_hallN']),(P['u1_bed_e'],P['u1_bed_n'])],0.12)      # bedroom east
W([(9.50,P['u1_hallN']),(21.80,P['u1_hallN'])],0.12)                       # hall north
W([(9.50,P['u1_bed_n']),(P['u1_bed_e'],P['u1_bed_n'])],0.12)               # bedroom north
W([(P['u1_bath_e'],P['u1_hallN']),(P['u1_bath_e'],P['u1_kit_s'])],0.12)    # bath|kitchen
W([(P['u1_bed_e'],P['u1_kit_s']),(21.80,P['u1_kit_s'])],0.12)              # bath,kitchen north / living south
W([(P['u1_bed_e'],P['u1_liv_s']),(P['u1_bed_e'],P['u1_bed_n'])],0.12)      # living west
W([(9.50,P['u1_balc_s']),(21.80,P['u1_balc_s'])],0.12)                    # living north / balcony south (full cap)

# ---- labels (uv) ----
labels_uv = [
    ((12.2,-2.8),'bedroom',0),       # bedA
    ((15.4,-2.8),'bedroom',0),       # bedB
    ((15.4,3.0),'corridor',0),       # hall (L-shaped H1+H2)
    ((11.5,2.2),'bedroom',0),        # bedC
    ((11.7,6.0),'bathroom',0),       # bath
    ((13.9,6.0),'bathroom',0),       # WC
    ((18.5,1.5),'living',0),         # living
    ((17.4,5.4),'kitchen',0),        # kitchen
    ((20.35,-2.8),'balcony',0),      # prong balcony
    ((16.6,8.9),'corridor',None),    # public corridor
    ((13.5,11.8),'corridor',1),      # unit1 hall
    ((11.5,14.3),'bedroom',1),       # bedroom
    ((14.3,13.5),'bathroom',1),      # bath
    ((16.8,13.5),'kitchen',1),       # kitchen
    ((15.8,16.8),'living',1),        # living
    ((15.0,20.0),'balcony',1),       # balcony (north cap)
]

# ---- doors (uv) ----
doors_uv = [
    ((15.4,P['dem0_v']),1.0,'entrance'),   # unit0 -> corridor
    ((16.0,P['dem1_v']),1.0,'entrance'),   # unit1 -> corridor
    ((P['corr_w'],8.9),1.0,'room'),        # corridor -> stair
    ((12.7,P['u0_south_wall']),0.85,'room'),  # bedA
    ((15.2,P['u0_south_wall']),0.85,'room'),  # bedB
    ((P['u0_h2E'],2.2),0.9,'room'),           # living
    ((P['u0_h2E'],5.4),0.85,'room'),          # kitchen
    ((P['u0_bedC_e'],2.2),0.85,'room'),       # bedC -> H2
    ((11.7,P['u0_h3S']),0.8,'room'),       # bath
    ((13.9,P['u0_h3S']),0.8,'room'),       # WC
    ((20.35,P['u0_south_wall']),0.9,'room'),  # balcony prong
    ((11.9,P['u1_hallN']),0.85,'room'),       # bedroom1
    ((14.3,P['u1_hallN']),0.8,'room'),        # bath1
    ((16.8,P['u1_hallN']),0.85,'room'),       # kitchen1
    ((15.8,P['u1_kit_s']),0.9,'room'),        # living1
    ((15.0,P['u1_balc_s']),0.9,'room'),       # balcony1
]

# ---- build output in xy ----
walls = [{"path":[r2(to_xy(p)) for p in pts], "thickness":t} for pts,t in walls_uv]
labels = []
for q,ty,u in labels_uv:
    e = {"at":r2(to_xy(q)), "type":ty}
    if u is not None: e["unit"]=u
    labels.append(e)
doors = [{"at":r2(to_xy(q)), "width":w, "kind":k} for q,w,k in doors_uv]
out = {"facade":F, "walls":walls, "labels":labels, "doors":doors}
json.dump(out, open('/home/agent/work/layout.json','w'))

# ---- verify in xy ----
O = outline_xy
inner = O.buffer(-F, join_style=2)
cores=[]
for c in data['cores']:
    p=c['polygon']
    cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
C = unary_union(cores)
bands=[]
for w in out['walls']:
    ls = LineString(w['path'])
    if w['thickness']>0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
WB = unary_union(bands) if bands else Polygon()
free = inner.difference(C).difference(WB)
spaces = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
print('num spaces', len(spaces))
# assign labels
from collections import defaultdict
unit_area=defaultdict(float); room_count=defaultdict(float)
assigned=[]
for lab in out['labels']:
    pt=Point(lab['at'])
    hit=[s for s in spaces if s.contains(pt)]
    if not hit:
        print('LABEL NOT IN ANY SPACE:', lab); continue
    s=max(hit,key=lambda g:g.area)
    assigned.append((lab,s))
    u=lab.get('unit')
    if u is not None and lab['type']!='balcony':
        unit_area[u]+=s.area
    if lab['type'] in ('living','bedroom'): room_count[u]+=1
    if lab['type']=='kitchen': room_count[u]+=0.5
# detect duplicate spaces labeled twice
seen={}
for lab,s in assigned:
    key=s.centroid.x*1000+s.centroid.y
    seen.setdefault(id(s),[]).append(lab['type'])
for k,v in seen.items():
    if len(v)>1: print('SPACE WITH MULTIPLE LABELS:', v)
print('unit net areas:', {k:round(v,2) for k,v in unit_area.items()})
print('room counts:', dict(room_count))
Rinv=np.linalg.inv(R)
for lab,s in sorted(assigned,key=lambda x:(str(x[0].get('unit')),x[0]['type'])):
    b=np.array(s.bounds).reshape(2,2)@Rinv.T
    print('  u%s %-9s %6.2f  uv[%.2f,%.2f - %.2f,%.2f]'%(lab.get('unit'),lab['type'],s.area,b[0,0],b[0,1],b[1,0],b[1,1]))
# unlabeled spaces
lab_ids={id(s) for _,s in assigned}
for s in spaces:
    if id(s) not in lab_ids:
        print('UNLABELED space area %.2f bounds %s'%(s.area, tuple(round(b,2) for b in s.bounds)))
# door checks: each door point should lie on a wall band and connect two free spaces
for dr in out['doors']:
    pt=Point(dr['at'])
    onwall = WB.contains(pt) or WB.boundary.distance(pt)<0.02
    print('door', dr['kind'], dr['at'], 'onwall', onwall)
