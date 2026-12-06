import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
dvec = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); dvec /= np.linalg.norm(dvec)
nvec = np.array([-dvec[1], dvec[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@dvec), float(q@nvec))
def to_xy(p):
    q = o + p[0]*dvec + p[1]*nvec; return [round(float(q[0]),2), round(float(q[1]),2)]
outline_uv = Polygon([to_uv(p) for p in data['outline']])
inner = outline_uv.buffer(-0.3, join_style=2)
cores_uv = [Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']]
cores = unary_union(cores_uv)

W=[]; LAB=[]; DOOR=[]
def wall(pts,t): W.append((pts,t))
def lab(uv,typ,unit=None):
    d={'at':uv,'type':typ}
    if unit is not None: d['unit']=unit
    LAB.append(d)
def door(uv,w,kind): DOOR.append({'at':uv,'width':w,'kind':kind})

# ================= envelope walls =================
wall([(3.66,4.50),(25.39,4.50)],0.12)
wall([(3.66,5.88),(14.0,5.88)],0.12)
wall([(14.0,5.89),(25.39,5.89)],0.12)
wall([(3.66,4.50),(3.66,5.88)],0.20)
wall([(25.39,4.50),(25.39,5.89)],0.20)
wall([(3.56,7.22),(9.20,7.22)],0.20)
wall([(9.20,7.22),(9.20,5.88)],0.20)
wall([(10.86,5.88),(10.86,9.53)],0.20)
wall([(3.56,9.53),(10.86,9.53)],0.20)
wall([(3.56,7.22),(3.56,9.53)],0.20)
wall([(20.01,7.23),(25.49,7.23)],0.20)
wall([(20.01,5.89),(20.01,7.23)],0.20)
wall([(18.21,5.89),(18.21,9.54)],0.20)
wall([(18.21,9.54),(25.49,9.54)],0.20)
wall([(25.49,7.23),(25.49,9.54)],0.20)
wall([(21.85,4.12),(21.85,4.50)],0.20)
wall([(23.70,4.12),(23.70,4.50)],0.20)
wall([(21.85,4.12),(23.70,4.12)],0.20)
wall([(-3.9,5.80),(3.66,5.80)],0.20)
wall([(8.30,4.50),(8.30,-0.2)],0.20)
wall([(6.50,9.53),(6.50,14.2)],0.20)
wall([(25.39,4.50),(25.39,-0.2)],0.20)
wall([(25.39,7.23),(25.39,7.80),(33.2,7.80)],0.20)
wall([(18.31,9.54),(18.31,14.2)],0.20)

T=0.10  # internal wall thickness
# ================= WL unit2 (2.5) =================
# living u[-3.56,-0.1] v[0.3,5.7]; bedroom u[0.0,3.56] v[0.3,3.4];
# hall west u[0.0,3.56] v[3.5,5.7]; kitchen u[3.76,8.2] v[0.3,2.6];
# hall east u[3.76,5.7] v[2.7,4.44]; bath u[5.8,8.2] v[2.7,4.44]
wall([(-0.05,0.3),(-0.05,5.7)],T)            # living | bedroom/hall
wall([(0.0,3.45),(3.56,3.45)],T)             # bedroom | hall west
wall([(3.60,0.3),(3.60,3.45)],T)             # bedroom | gap(hall)
wall([(3.60,3.5),(3.60,5.7)],T)              # hall west | gap  (keep open? use door) -> actually hall west east edge open to gap; remove
wall([(0.0,2.65),(8.2,2.65)],T)              # kitchen north / bedroom? spans u0..8.2 at v2.65
wall([(5.75,2.7),(5.75,4.44)],T)             # hall east | bath
lab((-1.8,3.0),'living',2)
lab((1.8,1.8),'bedroom',2)
lab((6.0,1.4),'kitchen',2)
lab((7.0,3.6),'bathroom',2)
lab((4.6,3.6),'corridor',2)
lab((1.8,4.6),'corridor',2)
door((4.7,4.50),1.0,'entrance')
door((-0.05,4.6),0.85,'room')   # living-hall west
door((1.8,3.45),0.85,'room')    # bedroom-hall west
door((4.7,2.65),0.85,'room')    # kitchen-hall east
door((5.75,3.6),0.8,'room')     # bath-hall east

# ================= WU unit1 (3.5) =================
wall([(-0.05,5.9),(-0.05,13.67)],T)          # living/bed1 | east rooms
wall([(0.0,8.55),(3.56,8.55)],T)             # bed1/hall | bath/living?
wall([(0.7,5.9),(0.7,8.5)],T)                # hall west edge
wall([(1.45,8.6),(1.45,13.67)],T)            # hall ext | bath/kitchen
wall([(1.5,10.95),(3.56,10.95)],T)           # bath | kitchen
wall([(3.60,9.63),(3.60,13.67)],T)           # kitchen | bed2 gap wall (door)
wall([(3.66,9.95),(6.4,9.95)],T)             # bed2 | storage
lab((-1.8,11.0),'living',1)
lab((-1.8,7.2),'bedroom',1)
lab((5.0,12.0),'bedroom',1)
lab((2.6,12.3),'kitchen',1)
lab((2.6,9.8),'bathroom',1)
lab((2.0,7.0),'corridor',1)
lab((6.0,6.5),'corridor',1)
lab((1.05,11.5),'corridor',1)
lab((5.0,9.75),'storeroom',1)
door((9.20,6.5),1.0,'entrance')   # strip1 -> stair1 landing
door((-0.05,7.2),0.85,'room')     # bed1 - hall
door((-0.05,9.5),0.85,'room')     # living - hall ext
door((1.45,9.7),0.8,'room')       # bath - hall ext
door((1.45,12.0),0.85,'room')     # kitchen - hall ext
door((3.60,12.0),0.85,'room')     # bed2 - kitchen
door((5.0,9.95),0.8,'room')       # storage - bed2

# ================= ML unit0 (3.5) =================
# envelope u[8.4,25.29] v[0.32,4.44]; shaft u[21.95,23.6] v[4.22,4.44]
# living u[8.4,13.0] v[0.32,4.44]; bed1 u[13.1,16.6] v[0.32,2.6];
# kitchen u[13.1,16.6] v[2.7,4.44]; bed2 u[16.7,20.0] v[0.32,2.6];
# hall u[16.7,20.0] v[2.7,4.44]; bath u[20.1,21.7] v[2.7,4.0]; storage u[20.1,21.7] v[0.32,2.6]
wall([(13.05,0.32),(13.05,4.44)],T)
wall([(16.65,0.32),(16.65,4.44)],T)
wall([(13.1,2.65),(20.0,2.65)],T)
wall([(20.05,0.32),(20.05,4.0)],T)
wall([(20.1,2.65),(21.7,2.65)],T)
lab((10.7,2.3),'living',0)
lab((14.8,1.4),'bedroom',0)
lab((14.8,3.6),'kitchen',0)
lab((18.3,1.4),'bedroom',0)
lab((18.3,3.6),'corridor',0)
lab((20.9,3.4),'bathroom',0)
lab((20.9,1.4),'storeroom',0)
door((18.3,4.50),1.0,'entrance')
door((13.05,3.6),0.85,'room')   # living - kitchen/hall
door((14.8,2.65),0.85,'room')   # bed1 - kitchen
door((18.3,2.65),0.85,'room')   # bed2 - hall
door((20.05,3.4),0.8,'room')    # bath - hall
door((20.05,1.4),0.8,'room')    # storage - bed2

# ================= MU unit3 (3.5) =================
# envelope u[6.6,18.21] v[5.94,13.69] (above st1 east + gap1 upper)
# living u[10.96,15.0] v[9.6,13.69]; bed1 u[15.1,18.21] v[9.6,13.69];
# bed2 u[6.6,10.0] v[9.63,13.67]; kitchen u[10.96,13.0] v[5.94,9.5];
# hall u[13.1,18.21] v[5.94,9.5]; bath u[6.6,8.6] v[5.94,9.5]; storage u[8.7,10.0] v[5.94,9.5]
wall([(10.05,9.6),(10.05,13.69)],T)
wall([(15.05,9.6),(15.05,13.69)],T)
wall([(6.6,9.55),(18.21,9.55)],T)
wall([(13.05,5.94),(13.05,9.5)],T)
wall([(8.65,5.94),(8.65,9.5)],T)
wall([(8.7,7.6),(10.0,7.6)],T)
lab((12.9,11.6),'living',3)
lab((16.6,11.6),'bedroom',3)
lab((8.3,11.6),'bedroom',3)
lab((11.9,7.6),'kitchen',3)
lab((15.6,7.6),'corridor',3)
lab((7.6,7.6),'bathroom',3)
lab((9.35,6.7),'storeroom',3)
door((15.6,5.88),1.0,'entrance')
door((13.05,7.6),0.85,'room')  # kitchen - hall
door((12.9,9.55),0.9,'room')   # living - hall/kitchen
door((16.6,9.55),0.85,'room')  # bed1 - hall
door((8.3,9.55),0.85,'room')   # bed2 - bath/storage? -> bed2 south faces bath/storage
door((8.65,7.6),0.8,'room')    # bath - storage
door((9.35,7.6),0.8,'room')    # storage - kitchen

# ================= EL unit4 (2.5) =================
# envelope u[20.11,32.62] v[0.35,7.7] (east lower + strip2)
# living u[28.0,32.62] v[0.35,7.7]; bed1 u[25.5,27.9] v[0.35,4.0];
# kitchen u[20.11,25.4] v[0.35,3.0]; hall u[20.11,25.4] v[3.1,5.8]+strip2; bath u[25.5,27.9] v[4.1,7.7]
wall([(27.95,0.35),(27.95,7.7)],T)
wall([(25.45,0.35),(25.45,5.8)],T)
wall([(25.5,4.05),(27.9,4.05)],T)
wall([(20.11,3.05),(25.4,3.05)],T)
lab((30.3,4.0),'living',4)
lab((26.7,2.0),'bedroom',4)
lab((22.7,1.6),'kitchen',4)
lab((22.7,4.5),'corridor',4)
lab((26.7,6.0),'bathroom',4)
lab((22.7,6.5),'corridor',4)
door((25.39,5.1),1.0,'entrance')
door((27.95,5.0),0.85,'room')  # living - hall/bath
door((26.7,4.05),0.85,'room')  # bed1 - bath? bed1 north faces bath
door((22.7,3.05),0.85,'room')  # kitchen - hall
door((25.45,4.5),0.8,'room')   # bath - hall

# ================= EU unit5 (3.5) =================
# envelope u[18.41,32.61] v[7.9,13.71] (east upper + above st2)
# living u[28.0,32.61] v[7.9,13.71]; bed1 u[25.0,27.9] v[10.4,13.71];
# bed2 u[18.41,21.6] v[9.64,13.71]; kitchen u[25.0,27.9] v[7.9,10.3];
# hall u[21.7,24.9] v[7.9,13.71]; bath u[21.7,24.9] v[11.0,13.71]? 
wall([(27.95,7.9),(27.95,13.71)],T)
wall([(24.95,7.9),(24.95,13.71)],T)
wall([(21.65,9.64),(21.65,13.71)],T)
wall([(25.0,10.35),(27.9,10.35)],T)
wall([(21.7,10.9),(24.9,10.9)],T)
lab((30.3,10.8),'living',5)
lab((26.4,12.0),'bedroom',5)
lab((20.0,11.6),'bedroom',5)
lab((26.4,9.0),'kitchen',5)
lab((23.3,9.3),'corridor',5)
lab((23.3,12.3),'bathroom',5)
door((20.01,6.6),1.0,'entrance')  # strip2 -> stair2 landing (EL? no EU) 
door((27.95,9.0),0.85,'room')   # living - kitchen
door((26.4,10.35),0.85,'room')  # bed1 - kitchen
door((24.95,9.3),0.85,'room')   # hall - kitchen
door((23.3,10.9),0.8,'room')    # bath - hall
door((21.65,11.6),0.85,'room')  # bed2 - hall

# ================= labels/doors for corridor =================
lab((14.5,5.2),'corridor')
door((10.0,5.88),1.1,'room')   # corridor -> stair1 landing
door((19.1,5.89),1.1,'room')   # corridor -> stair2 landing

# ---- transform & emit ----
def conv():
    walls=[{'path':[to_xy(p) for p in pts],'thickness':t} for pts,t in W]
    labels=[{'at':to_xy(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in LAB]
    doors=[{'at':to_xy(dd['at']),'width':dd['width'],'kind':dd['kind']} for dd in DOOR]
    return {'facade':0.3,'walls':walls,'labels':labels,'doors':doors}

if __name__=='__main__':
    out=conv()
    json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
    print('walls',len(W),'labels',len(LAB),'doors',len(DOOR))
