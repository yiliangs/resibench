import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point

D = json.load(open('/home/agent/work/input.json'))
TH = 23.7
FAC = 0.45

def mkframe(origin, deg, flip=False):
    t = math.radians(deg)
    eU = np.array([math.cos(t), math.sin(t)]); eV = np.array([-math.sin(t), math.cos(t)])
    if flip: eV = -eV
    o = np.array(origin, float)
    def back(u,v):
        p = o + u*eU + v*eV
        return [round(float(p[0]),2), round(float(p[1]),2)]
    def fwd(p):
        d = np.array(p,float)-o
        return (float(d@eU), float(d@eV))
    return back, fwd

A, Af = mkframe((14.61,0.0), TH)
B, Bf = mkframe((0.0,37.08), TH, True)

LW=[]
def w(pts,t): LW.append((pts,t))

# ---- corridor shell ----
w([[5.20,7.40],[19.95,7.40]],0.25)      # corridor south
w([[5.20,8.90],[12.20,8.90]],0.20)      # corridor north (west of notch)
w([[5.20,7.40],[5.20,13.30]],0.30)      # unit1 west strip | corridor + unit0
w([[-1.00,13.30],[7.20,13.30]],0.30)    # unit1 | unit0 west
w([[7.20,13.30],[9.85,13.30]],0.20)     # hall | dining
w([[15.60,10.55],[17.60,10.55]],0.20)   # niche south
w([[17.00,7.40],[17.00,10.55]],0.20)     # corridor | unit1 east balcony
w([[14.90,13.75],[17.60,13.75]],0.20)    # niche north
# ---- unit 1 ----
w([[2.55,0.00],[2.55,5.70]],0.20)       # SW balcony | bed1
w([[5.50,0.00],[5.50,5.70]],0.20)       # bed1 | living
w([[-1.00,5.70],[14.25,5.70]],0.15)     # south rooms | hall
w([[3.60,5.70],[3.60,13.30]],0.15)      # west rooms | hall branch
w([[-1.00,9.275],[3.60,9.275]],0.15)    # bed2 | bath1
w([[-1.00,11.825],[3.60,11.825]],0.15)  # bath1 | store
w([[10.70,0.00],[10.70,3.45]],0.0)      # living | dining open
w([[10.70,3.45],[10.70,5.70]],0.15)     # living | kitchen
w([[10.70,3.45],[14.25,3.45]],0.0)      # dining | kitchen open
w([[14.25,0.00],[14.25,7.30]],0.15)     # hall/dining/kitchen | bed3 zone
w([[16.55,2.95],[16.55,5.30]],0.15)     # bath2 east
w([[14.25,5.30],[16.55,5.30]],0.15)     # bath2 north
w([[14.25,2.95],[16.55,2.95]],0.15)     # bath2 south
# ---- unit 0 ----
w([[7.20,8.90],[7.20,13.30]],0.15)    # kitchen/bath | hall
w([[5.20,11.50],[7.20,11.50]],0.20)    # kitchen | bath
w([[8.60,8.90],[8.60,13.30]],0.20)      # hall | store / lift
w([[2.55,13.30],[2.55,'END']],0.20)     # west loggia | rooms
w([[15.00,13.30],[15.00,'END']],0.20)   # rooms | east loggia
w([[2.55,16.30],[8.25,16.30]],0.15)     # bedA | living
w([[8.25,16.30],[8.25,'END']],0.15)     # living | dining branch
w([[9.85,13.30],[9.85,'END']],0.15)     # dining | bedB
w([[6.75,13.30],[6.75,16.30]],0.15)     # bedA | dining

LL=[
 (1.20,3.00,'balcony','big'),
 (4.00,3.00,'bedroom','big'),
 (8.00,3.00,'living','big'),
 (12.40,1.80,'dining','big'),
 (12.40,4.60,'kitchen','big'),
 (18.00,6.20,'bedroom','big'),
 (15.40,4.10,'bathroom','big'),
 (9.00,6.60,'corridor','big'),
 (1.50,7.50,'bedroom','big'),
 (1.50,10.50,'bathroom','big'),
 (1.50,12.60,'storeroom','big'),
 (7.90,11.00,'corridor','small'),
 (6.20,10.10,'kitchen','small'),
 (6.20,12.40,'bathroom','small'),
 (9.50,9.90,'storeroom','small'),
 (16.40,12.00,'storeroom','small'),
 (18.30,9.00,'balcony','big'),
 (1.20,16.50,'balcony','small'),
 (16.20,16.50,'balcony','small'),
 (4.60,14.80,'bedroom','small'),
 (5.20,18.20,'living','small'),
 (12.40,16.50,'bedroom','small'),
 (8.20,14.80,'dining','small'),
]

LD=[
 (9.00,7.40,1.00,'entrance'),
 (7.90,8.90,1.00,'entrance'),
 (4.50,5.70,0.90,'room'),
 (8.00,5.70,1.20,'room'),
 (12.40,5.70,0.90,'room'),
 (14.25,6.50,0.90,'room'),
 (16.55,4.10,0.80,'room'),
 (3.60,7.50,0.90,'room'),
 (3.60,10.50,0.80,'room'),
 (3.60,12.60,0.80,'room'),
 (2.55,4.50,0.90,'room'),
 (7.20,10.10,0.90,'room'),
 (7.20,12.40,0.80,'room'),
 (8.60,9.90,0.80,'room'),
 (7.90,13.30,0.90,'room'),
 (6.75,14.80,0.90,'room'),
 (8.25,18.20,0.90,'room'),
 (9.85,17.50,0.90,'room'),
 (9.85,14.80,0.90,'room'),
 (7.50,16.30,1.20,'room'),
 (2.55,14.80,0.90,'room'),
 (15.00,16.50,0.90,'room'),
 (16.30,13.75,0.80,'room'),
 (18.30,7.40,0.90,'room'),
]

SPLIT=[[7.43,18.70],[23.54,25.87]]

# core-hugging walls
from shapely.geometry import Polygon as SP
STAIR_EXT = {3:{1:(0.12,0.30),2:(0.30,0.30),3:(0.30,0.30)},
             0:{1:(0.30,0.30),2:(0.30,0.30),3:(0.30,0.12)}}
def core_walls():
    out=[]
    for ci in (1,2):
        poly=SP(D['cores'][ci]['polygon'])
        ring=poly.buffer(0.10, join_style=2).exterior.coords[:-1]
        out.append({'path':[[round(x,2),round(y,2)] for x,y in ring]+[[round(ring[0][0],2),round(ring[0][1],2)]],'thickness':0.20})
    for ci,edges in STAIR_EXT.items():
        poly=D['cores'][ci]['polygon']; n=len(poly)
        cen=np.array(SP(poly).centroid.coords[0])
        for ei,(ea,eb) in edges.items():
            a=np.array(poly[ei],float); b=np.array(poly[(ei+1)%n],float)
            d=b-a; L=np.linalg.norm(d); u=d/L
            nv=np.array([-u[1],u[0]])
            if np.dot(nv,(a+b)/2-cen)<0: nv=-nv
            a2=a+nv*0.10-u*ea; b2=b+nv*0.10+u*eb
            out.append({'path':[[round(float(a2[0]),2),round(float(a2[1]),2)],
                                [round(float(b2[0]),2),round(float(b2[1]),2)]],'thickness':0.20})
    return out

def build():
    walls=[{'path':SPLIT,'thickness':0.30}]+core_walls()
    labels=[]; doors=[]
    for back,bigu,smallu,vend in ((A,1,0,20.15),(B,2,3,19.90)):
        for pts,t in LW:
            walls.append({'path':[back(u,(vend if v=='END' else v)) for u,v in pts],'thickness':t})
        for u,v,ty,role in LL:
            labels.append({'at':back(u,v),'type':ty,'unit':bigu if role=='big' else smallu})
        for u,v,wd,k in LD:
            doors.append({'at':back(u,v),'width':wd,'kind':k})
        labels.append({'at':back(10.0,8.15),'type':'corridor'})
    return {'facade':FAC,'walls':walls,'labels':labels,'doors':doors}

if __name__=='__main__':
    out=build()
    json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
    print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
