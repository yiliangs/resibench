import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
corepoly = Polygon(data['cores'][0]['polygon'])

p0 = np.array([6.62,10.64]); p1 = np.array([9.67,11.84])
u = (p1-p0)/np.linalg.norm(p1-p0)
v = np.array([u[1],-u[0]])
R = np.array([u,v])  # rows
def to_world(s,t):
    w = R.T @ np.array([s,t])
    return [round(float(w[0]),2), round(float(w[1]),2)]
def to_loc(p):
    p=np.array(p); q=R@p; return (float(q[0]),float(q[1]))

FAC=0.3
walls=[]   # (path_local, th)
labels=[]  # (s,t,type,unit)
doors=[]   # (s,t,width,kind, dir)  dir 'h' wall along s (const t), 'v' wall along t (const s)

def W(pts, th): walls.append((pts,th))
def L(s,t,ty,un=None): labels.append((s,t,ty,un))
def D(s,t,w,k,dr): doors.append((s,t,w,k,dr))

# ---------- UNIT 0 (south) ----------
# north demising t=-4.97
W([(8.0,-4.97),(20.9,-4.97)],0.2)
# loggia / bed1
W([(6.13,-2.27),(6.13,1.9)],0.15)
# bed1 / living
W([(9.8,-2.27),(9.8,1.9)],0.12)
# living / dining open
W([(14.6,-2.27),(14.6,0.75)],0.0)
# south loggia (unit0) s[12,17] t[0.75,1.85]
W([(12.0,0.75),(17.0,0.75)],0.15)
W([(12.0,0.75),(12.0,1.9)],0.15)
L(14.5,1.3,'balcony',0)
D(13.0,0.75,0.9,'room','h')   # living -> loggia
# dining / bed2
W([(17.0,-2.27),(17.0,1.9)],0.12)
# kitchen north wall (bed1 side) t=-2.27 s[8.15,9.8]
W([(8.0,-2.27),(9.8,-2.27)],0.12)
# bed1 NW extension / kitchen  s=8.15 t[-3.05,-2.27]
W([(8.15,-3.05),(8.15,-2.27)],0.12)
# kitchen/living open t=-2.27 s[9.8,11.6]
W([(9.8,-2.27),(11.6,-2.27)],0.0)
# hall/living t=-2.27 s[11.6,14.6]
W([(11.6,-2.27),(14.6,-2.27)],0.12)
# bath north t=-2.27 s[14.6,17.2]
W([(14.6,-2.27),(17.2,-2.27)],0.12)
# bed2 north t=-2.27 s[17.0,20.9]
W([(17.0,-2.27),(20.9,-2.27)],0.12)
# kitchen/hall s=11.6
W([(11.6,-4.97),(11.6,-2.27)],0.12)
# hall/bath s=14.6
W([(14.6,-4.97),(14.6,-2.27)],0.12)
# bath/store s=17.2
W([(17.2,-4.97),(17.2,-2.27)],0.12)

L(5.2,-0.2,'balcony',0)
L(7.9,0.0,'bedroom',0)
L(12.2,0.0,'living',0)
L(15.8,0.0,'dining',0)
L(18.9,0.0,'bedroom',0)
L(9.9,-3.6,'kitchen',0)
L(13.1,-3.6,'corridor',0)
L(15.9,-3.6,'bathroom',0)
L(19.0,-3.6,'storeroom',0)

D(6.13,-0.2,0.9,'room','v')     # loggia from bed1
D(9.8,-1.0,0.8,'room','v')      # bed1 from living
D(17.0,-1.0,0.8,'room','v')     # bed2 from dining
D(13.0,-2.27,0.9,'room','h')    # hall->living
D(14.6,-3.6,0.8,'room','v')     # hall->bath
D(17.2,-3.6,0.8,'room','v')     # bath->store
D(14.0,-4.97,1.0,'entrance','h')# unit0 entrance (opens to public corridor east of core)

# ---------- CORE walls ----------
W([(10.05,-7.6),(10.05,-4.85)],0.25)   # west (bridges facade)
W([(10.05,-7.48),(13.34,-7.48)],0.2)   # north
# south covered by unit0 north wall; east open to corridor

# ---------- PUBLIC CORRIDOR ----------
# corridor s[13.34,21.94] t[-6.77,-4.97]
W([(13.34,-6.77),(21.95,-6.77)],0.2)   # north wall (unit1 side)
L(17.5,-5.87,'corridor')

# ---------- UNIT 1 (north) ----------
# south demising t=-6.77 done above (corridor north wall)
# core north wall done
# spine hall t[-12.6,-11.1]
W([(8.0,-12.6),(18.4,-12.6)],0.12)     # spine north
W([(8.0,-11.1),(13.34,-11.1)],0.12)    # spine south west (baths)
W([(14.84,-11.1),(18.4,-11.1)],0.12)   # spine south east (living)
# bedroom partitions
W([(9.0,-16.4),(9.0,-12.6)],0.12)
W([(13.0,-16.4),(13.0,-12.6)],0.12)
W([(17.0,-16.4),(17.0,-12.6)],0.12)
# north loggia (unit1) s[17,21.94] t[-16.36,-15.56]
W([(17.0,-15.56),(21.95,-15.56)],0.15)
L(19.5,-15.95,'balcony',1)
D(19.0,-15.56,0.9,'room','h')  # bed1 -> loggia
# kitchen north t=-12.6 s[18.4,21.94]
W([(18.4,-12.6),(21.95,-12.6)],0.12)
# kitchen west s=18.4
W([(18.4,-12.6),(18.4,-9.5)],0.12)
# kitchen/living open t=-9.5
W([(18.4,-9.5),(21.95,-9.5)],0.0)
# bath2 / bath1+store s=10.5
W([(10.5,-11.1),(10.5,-7.48)],0.12)
# bath1/store t=-9.3
W([(10.5,-9.3),(13.34,-9.3)],0.12)
# store+ bath1 / entrance hall s=13.34
W([(13.34,-11.1),(13.34,-7.48)],0.12)
# entrance hall / living s=14.84
W([(14.84,-11.1),(14.84,-6.77)],0.12)
# unit1 south-west wall t=-7.48 s[8.15,10.05] (faces notch) - facade handles; add small
W([(8.0,-7.48),(10.05,-7.48)],0.2)

L(7.6,-14.5,'bedroom',1)   # bed4
L(11.0,-14.5,'bedroom',1)  # bed3
L(15.0,-14.5,'bedroom',1)  # bed2
L(19.5,-14.5,'bedroom',1)  # bed1
L(12.0,-11.85,'corridor',1)# spine + entrance hall (one open circulation space)
L(9.3,-9.3,'bathroom',1)   # bath2
L(11.9,-10.2,'bathroom',1) # bath1
L(11.9,-8.4,'storeroom',1) # store
L(17.5,-8.2,'living',1)
L(20.2,-11.0,'kitchen',1)

D(14.1,-6.77,1.0,'entrance','h')  # unit1 entrance
D(8.6,-12.6,0.8,'room','h')   # bed4
D(11.0,-12.6,0.8,'room','h')  # bed3
D(15.0,-12.6,0.8,'room','h')  # bed2
D(17.7,-12.6,0.8,'room','h')  # bed1
D(9.3,-11.1,0.8,'room','h')   # bath2
D(11.9,-11.1,0.8,'room','h')  # bath1
D(13.34,-8.4,0.8,'room','v')  # store from hall
D(14.84,-8.5,0.9,'room','v')  # living from hall
D(16.5,-11.1,0.9,'room','h')  # living from spine

# bed4 extension / spine  s=8.15 t[-12.6,-11.06]
W([(8.15,-12.6),(8.15,-11.06)],0.12)

# ---------------- build output ----------------
def extend(pts, e=0.15):
    pts=[np.array(p,float) for p in pts]
    if len(pts)>=2:
        d0=pts[0]-pts[1]; d0=d0/np.linalg.norm(d0); pts[0]=pts[0]+d0*e
        dn=pts[-1]-pts[-2]; dn=dn/np.linalg.norm(dn); pts[-1]=pts[-1]+dn*e
    return [tuple(p) for p in pts]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for pts,th in walls:
    pts=extend(pts)
    out['walls'].append({'path':[to_world(s,t) for s,t in pts],'thickness':th})
for s,t,ty,un in labels:
    d={'at':to_world(s,t),'type':ty}
    if un is not None: d['unit']=un
    out['labels'].append(d)
for s,t,w,k,dr in doors:
    out['doors'].append({'at':to_world(s,t),'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json', len(walls),'walls',len(labels),'labels',len(doors),'doors')
