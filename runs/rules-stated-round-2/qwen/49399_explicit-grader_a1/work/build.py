import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(36.0396)
C, S = math.cos(TH), math.sin(TH)
def to_world(p):
    u,v = p
    return (round(u*C - v*S, 2), round(u*S + v*C, 2))
FACADE = 0.30

R = []
def rect(u0,u1,v0,v1,unit,typ,key):
    R.append((u0,u1,v0,v1,unit,typ,key))

rect(17.95,27.91,1.5,3.5,None,'corridor','pub')
# UNIT 1
rect(8.79,13.76,4.0,9.76,1,'living','u1_liv')
rect(13.76,17.0,4.41,9.76,1,'bedroom','u1_bed1')
rect(8.79,12.0,0.5,4.0,1,'kitchen','u1_kit')
rect(12.0,13.76,-2.0,4.0,1,'corridor','u1_corr')
rect(8.79,12.0,-2.0,0.5,1,'bathroom','u1_b1')
rect(13.76,16.2,0.2,1.85,1,'bathroom','u1_b2')
rect(13.76,16.2,-1.5,0.2,1,'storeroom','u1_store')
rect(8.79,13.76,-5.71,-2.0,1,'bedroom','u1_bed3')
rect(13.76,16.2,-5.71,-1.5,1,'bedroom','u1_bed2')
rect(13.76,14.75,1.85,3.05,1,'corridor','u1_corrN')
# UNIT 2
rect(16.2,20.0,-5.71,-1.6,2,'bedroom','u2_bed1')
rect(20.0,24.0,-5.71,-1.6,2,'bedroom','u2_bed2')
rect(24.0,27.91,-5.71,-0.5,2,'living','u2_liv')
rect(24.0,27.91,-0.5,1.5,2,'kitchen','u2_kit')
rect(16.2,24.0,-1.6,-0.5,2,'corridor','u2_corr')
rect(22.5,24.0,-0.5,1.5,2,'corridor','u2_corrE')
rect(16.2,20.0,-0.5,1.5,2,'bathroom','u2_b1')
rect(20.0,22.5,-0.5,1.5,2,'storeroom','u2_store')
# UNIT 3 (2.5 room: one bedroom)
rect(17.0,22.5,6.0,9.64,3,'living','u3_liv')
rect(22.5,27.91,6.0,9.64,3,'bedroom','u3_bed1')
rect(17.0,21.0,4.5,6.0,3,'kitchen','u3_kit')
rect(21.0,22.5,4.5,6.0,3,'corridor','u3_corrS')
rect(22.5,24.5,4.5,6.0,3,'storeroom','u3_store')
rect(24.5,27.91,3.5,6.0,3,'bathroom','u3_b1')
rect(17.0,24.5,3.5,4.5,3,'corridor','u3_corr')
# UNIT 0
rect(32.02,37.05,-5.71,-0.5,0,'living','u0_liv')
rect(27.91,32.02,-5.71,-2.6,0,'kitchen','u0_kit')
rect(27.91,30.2,-2.6,0.37,0,'bathroom','u0_b1')
rect(30.2,32.02,-2.6,0.37,0,'storeroom','u0_store')
rect(27.91,32.02,0.37,1.85,0,'corridor','u0_corrE')
rect(32.02,33.5,-0.5,5.6,0,'corridor','u0_corrB')
rect(33.5,37.05,-0.5,1.3,0,'bathroom','u0_b2')
rect(33.5,37.05,1.3,5.6,0,'bedroom','u0_bed2')
rect(32.02,37.05,5.6,6.2,0,'corridor','u0_corrC')
rect(32.02,37.05,6.2,9.74,0,'bedroom','u0_bed3')
rect(27.91,32.02,4.38,5.0,0,'corridor','u0_corrD')
rect(27.91,32.02,5.0,9.74,0,'bedroom','u0_bed1')
# balconies
rect(12.94,16.2,-7.09,-5.71,1,'balcony','u1_balc')
rect(16.2,27.91,-7.09,-5.71,2,'balcony','u2_balc')
rect(27.91,32.93,-7.09,-5.71,0,'balcony','u0_balc')

walls=[]
def V(u,v0,v1,t): walls.append(([(u,v0),(u,v1)],t))
def H(v,u0,u1,t): walls.append(([(u0,v),(u1,v)],t))
# unit1
V(13.76,-5.71,9.76,0.12)
V(16.2,-5.71,1.85,0.2)
V(17.0,4.41,9.76,0.2)
V(12.0,-2.0,4.0,0.12)
H(4.0,8.79,12.0,0.0); H(4.0,12.0,13.76,0.12)
H(0.5,8.79,12.0,0.12)
H(-2.0,8.79,13.76,0.12)
H(-1.5,13.76,16.2,0.12)
H(0.2,13.76,16.2,0.12)
H(1.85,13.76,16.2,0.12)
H(3.05,13.76,14.75,0.12)
V(14.75,1.85,3.05,0.12)
# unit2/3 | unit0
V(27.91,-5.71,9.64,0.2)
# unit0
V(32.02,-5.71,-2.6,0.0)
V(32.02,-2.6,-0.5,0.12)
V(32.02,-0.5,1.85,0.0)
V(32.02,4.38,5.0,0.0)
V(32.02,5.0,9.74,0.12)
V(30.2,-2.6,0.37,0.12)
V(33.5,-0.5,5.6,0.12)
H(-2.6,27.91,32.02,0.12)
H(0.37,29.34,32.02,0.12)
H(-0.5,32.02,37.05,0.12)
H(1.3,33.5,37.05,0.12)
H(5.6,32.02,33.5,0.0); H(5.6,33.5,37.05,0.12)
H(6.2,32.02,37.05,0.12)
H(5.0,27.91,32.02,0.12)
# unit2
V(20.0,-5.71,-1.6,0.12); V(20.0,-0.5,1.5,0.12)
V(24.0,-5.71,1.5,0.12)
V(22.5,-0.5,1.5,0.12)
H(-1.6,16.2,24.0,0.12)
H(-0.5,16.2,22.5,0.12); H(-0.5,22.5,24.0,0.0)
H(-0.5,24.0,27.91,0.0)
H(1.5,16.2,27.91,0.2)
# unit3
V(22.5,4.5,9.64,0.12)
V(21.0,4.5,6.0,0.12)
V(24.5,3.5,6.0,0.12)
H(6.0,17.0,21.0,0.0); H(6.0,21.0,22.5,0.12); H(6.0,22.5,27.91,0.12)
H(4.5,17.0,21.0,0.12); H(4.5,21.0,22.5,0.0); H(4.5,22.5,24.5,0.12)
H(3.5,17.0,27.91,0.2)
# public corridor
H(1.5,17.95,27.91,0.2)
H(3.5,17.95,27.91,0.2)
# balconies
H(-5.71,12.94,32.93,0.15)
V(16.2,-7.09,-5.71,0.15)
V(27.91,-7.09,-5.71,0.15)

labels=[(((r[0]+r[1])/2,(r[2]+r[3])/2),r[5],r[4]) for r in R]

doors=[]
def D(u,v,w,k): doors.append(((u,v),w,k))
# unit1
D(13.76,3.6,1.0,'entrance')
D(12.0,2.0,0.9,'room')
D(12.0,-1.0,0.8,'room')
D(12.6,-2.0,0.8,'room')
D(13.76,-2.0,0.8,'room')
D(13.76,-0.6,0.8,'room')
D(13.76,1.0,0.8,'room')   # corr->bath2
D(13.76,2.4,0.8,'room')   # corr->notch
D(13.76,7.0,0.9,'room')
D(12.6,4.0,0.9,'room')
# unit2
D(23.2,1.5,1.0,'entrance')
D(18.0,-1.6,0.8,'room')
D(22.0,-1.6,0.8,'room')
D(18.0,-0.5,0.8,'room')
D(21.2,-0.5,0.8,'room')
D(24.0,0.5,0.9,'room')
D(24.0,-1.0,0.9,'room')  # living->corr1
# unit3
D(20.0,3.5,1.0,'entrance')
D(19.0,4.5,0.9,'room')   # corr->kitchen
D(21.75,6.0,0.9,'room')  # living->corrS
D(23.5,4.5,0.8,'room')   # corr->store
D(24.5,4.0,0.8,'room')   # corr->bath
D(22.5,8.0,0.9,'room')   # living->bedroom
# unit0
D(32.02,3.0,1.0,'entrance')
D(29.8,0.37,0.8,'room')  # bathmain->corrE
D(31.0,0.37,0.8,'room')  # store->corrE
D(33.5,0.4,0.8,'room')
D(33.5,3.0,0.8,'room')
D(34.5,6.2,0.8,'room')
D(30.0,5.0,0.8,'room')
D(32.5,-0.5,0.9,'room')
D(32.02,5.3,0.8,'room')  # corrB->bed1
# balcony doors
D(15.0,-5.71,0.9,'room')
D(18.0,-5.71,0.9,'room'); D(26.0,-5.71,0.9,'room')
D(30.0,-5.71,0.9,'room'); D(32.5,-5.71,0.9,'room')

out_walls=[{'path':[to_world(p) for p in path],'thickness':t} for path,t in walls]
# core rings in WORLD coords (no rotation)
for c in data['cores']:
    p=c['polygon']
    out_walls.append({'path':[list(q) for q in p]+[list(p[0])],'thickness':0.15})
out_labels=[{'at':to_world(at),'type':typ,**({'unit':u} if u is not None else {})} for at,typ,u in labels]
out_doors=[{'at':to_world(at),'width':w,'kind':k} for at,w,k in doors]
json.dump({'facade':FACADE,'walls':out_walls,'labels':out_labels,'doors':out_doors},
          open('/home/agent/work/layout.json','w'))
print('walls',len(out_walls),'labels',len(out_labels),'doors',len(out_doors))
