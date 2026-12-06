import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
from shapely.ops import unary_union
from checker import PL, COREU, FAC, to_local, to_world, band, build, report

W=[]; D=[]; L=[]
def w(path,t): W.append({'path':path,'thickness':t})
def d(at,wd,k): D.append({'at':at,'width':wd,'kind':k})
def lab(at,t,u=None):
    o={'at':at,'type':t}
    if u is not None: o['unit']=u
    L.append(o)

# ---- core walls ----
# west stair
w([[-10.92,24.41],[-10.92,31.11]],0.2)
w([[-8.08,26.14],[-8.08,31.11]],0.2)
w([[-10.82,26.06],[-8.18,26.06]],0.16)
w([[-10.82,31.21],[-8.18,31.21]],0.2)
# west lift
w([[-10.655,24.41],[-10.655,25.98]],0.33)
w([[-8.79,24.41],[-8.79,25.98]],0.2)
w([[-10.49,24.31],[-8.89,24.31]],0.2)
# east stair
w([[9.0,24.62],[9.0,29.55]],0.2)
w([[11.82,24.47],[11.82,29.55]],0.2)
w([[9.1,24.545],[11.72,24.545]],0.15)
w([[9.1,29.65],[11.72,29.65]],0.2)
# east lift
w([[9.74,22.83],[9.74,24.47]],0.2)
w([[11.32,22.83],[11.32,24.47]],0.2)
w([[9.64,22.755],[11.22,22.755]],0.15)
# east shaft
w([[9.4,22.34],[9.4,22.68]],0.2)
w([[11.47,22.34],[11.47,22.68]],0.2)
w([[9.5,22.24],[11.37,22.24]],0.2)
# small shaft (unit1) ring
w([[17.4,25.62],[17.4,26.29]],0.2)
w([[17.81,25.62],[17.81,26.29]],0.2)
w([[17.4,25.62],[17.81,25.62]],0.2)
w([[17.4,26.29],[17.81,26.29]],0.2)

# ---- demising ----
w([[-8.18,19.85],[-8.18,26.14]],0.2)   # U0/U2
w([[0.5,19.8],[0.5,31.72]],0.2)        # U2/U3
w([[9.1,18.33],[9.1,24.62]],0.2)       # U1/U3

# ---- corridors ----
WE_A=-18.0   # west corridor A (unit0) west end
EE_D=18.0    # east corridor D (unit1) east end
WE_B=-4.0    # west corridor B (unit2) east end
EE_C=5.0     # east corridor C (unit3) west end
# corridor A (unit0 side of west stair)
w([[WE_A,26.0],[-10.92,26.0]],0.15)
w([[WE_A,27.8],[-10.92,27.8]],0.15)
w([[WE_A,26.0],[WE_A,27.8]],0.15)
# corridor B (unit2 side)
w([[-8.08,26.2],[WE_B,26.2]],0.15)
w([[-8.08,27.7],[WE_B,27.7]],0.15)
w([[WE_B,26.2],[WE_B,27.7]],0.15)
# corridor C (unit3 side of east stair)
w([[EE_C,24.9],[9.0,24.9]],0.15)
w([[EE_C,26.4],[9.0,26.4]],0.15)
w([[EE_C,24.9],[EE_C,26.4]],0.15)
# corridor D (unit1 side)
w([[11.82,24.6],[EE_D,24.6]],0.15)
w([[11.82,26.4],[EE_D,26.4]],0.15)
w([[EE_D,24.6],[EE_D,26.4]],0.15)

# balconies at end projections
w([[-20.16,25.74],[-20.16,29.38]],0.15)   # west balcony wall
w([[20.9,24.08],[20.9,27.73]],0.15)       # east balcony wall

# provisional whole-unit labels
lab([-15,24],'living',0)
lab([-5,23],'living',2)
lab([5,22],'living',3)
lab([16,24],'living',1)
lab([-14,26.95],'corridor')
lab([-5,26.95],'corridor')
lab([6,25.65],'corridor')
lab([15,26.95],'corridor')
lab([-20.6,27.5],'balcony',0)
lab([21.4,25.9],'balcony',1)

if __name__=='__main__':
    polys, spaces = report(W,D,L)
    print('n spaces', len(polys))
    for i,p in enumerate(polys):
        c=p.representative_point()
        print(i, round(p.area,2), round(c.x,2), round(c.y,2))
