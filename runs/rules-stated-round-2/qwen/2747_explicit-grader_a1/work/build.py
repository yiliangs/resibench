import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from conv import OUT, COREU, CORES, compute, unit_net, to_orig, FAC

# ---- room rectangles: (unit, type, x0,y0,x1,y1) ----
R=[]
def rm(u,t,x0,y0,x1,y1): R.append((u,t,x0,y0,x1,y1))

# UNIT 1 (4.5) LEFT lower x[1.6,10.98] y[0.43,10.4]
rm(1,'living',   5.5,0.43,10.98,5.5)
rm(1,'kitchen',  5.5,5.5,8.6,8.2)     # open to living
rm(1,'bedroom',  1.6,0.43,5.5,4.2)    # master
rm(1,'bedroom',  1.6,4.2,5.0,7.4)
rm(1,'bedroom',  1.6,7.4,5.0,10.4)
rm(1,'bathroom', 8.6,5.5,10.98,8.2)
rm(1,'bathroom', 8.6,8.2,10.98,10.4)
rm(1,'corridor', 5.0,7.4,8.6,10.4)
rm(1,'corridor', 5.0,5.5,5.5,7.4)
# UNIT 0 (1.5) LEFT upper x[1.6,10.98] y[10.4,13.98]
rm(0,'living',   1.6,10.4,6.6,13.98)
rm(0,'kitchen',  6.6,10.4,9.0,13.98)  # open to living
rm(0,'bathroom', 9.0,10.4,10.98,12.3)
rm(0,'corridor', 9.0,12.3,10.98,13.98)
# UNIT 4 (4.5) RIGHT  x[26.3,36.85]
rm(4,'living',   31.0,7.94,36.85,13.98)
rm(4,'bedroom',  26.3,9.6,31.0,13.98)
rm(4,'bedroom',  27.4,6.52,31.0,9.6)
rm(4,'bedroom',  31.0,4.6,36.85,7.94)
rm(4,'kitchen',  26.3,6.52,27.4,9.6)
rm(4,'bathroom', 26.3,9.6,27.4,11.8)
rm(4,'bathroom', 26.3,11.8,27.4,13.98)
rm(4,'corridor', 27.4,9.6,31.0,11.0)
# UNIT 2 (2.5) RIGHT south x[26.3,36.85] y[0.43,6.52]
rm(2,'living',   31.0,0.43,36.85,4.6)
rm(2,'bedroom',  26.3,0.43,31.0,4.6)
rm(2,'kitchen',  31.0,4.6,34.0,6.52)
rm(2,'bathroom', 34.0,4.6,36.85,6.52)
rm(2,'corridor', 26.3,4.6,31.0,6.52)
# UNIT 3 (3.5) N-west x[10.98,21.95] y[7.94,13.98]
rm(3,'living',   16.0,9.7,21.95,13.98)
rm(3,'bedroom',  10.98,9.7,16.0,13.98)
rm(3,'bedroom',  10.98,7.94,14.2,9.7)
rm(3,'kitchen',  16.0,7.94,19.0,9.7)
rm(3,'bathroom', 19.0,7.94,21.95,9.7)
rm(3,'corridor', 14.2,7.94,16.0,9.7)
# UNIT 5 (1.5) N-east wraps elevator x[21.95,27.4]
rm(5,'living',   23.27,9.68,27.4,13.98)
rm(5,'kitchen',  21.95,11.5,23.27,13.98)
rm(5,'bathroom', 21.95,9.68,23.27,11.5)
rm(5,'corridor', 23.27,7.94,27.4,9.68)
# UNIT 6 (3.5) S-wrap x[10.98,27.4] y[0.43,6.52] minus leg
rm(6,'living',   20.43,0.43,27.4,4.0)
rm(6,'bedroom',  10.98,0.43,15.0,4.0)
rm(6,'bedroom',  15.0,0.43,17.94,4.0)
rm(6,'kitchen',  20.43,4.0,24.0,6.52)
rm(6,'bathroom', 24.0,4.0,27.4,6.52)
rm(6,'corridor', 10.98,4.0,17.94,6.52)
rm(6,'corridor', 17.94,0.43,20.43,1.95)
rm(6,'corridor', 20.43,4.0,20.43,6.52)  # placeholder degenerate removed below
R=[r for r in R if r[2]<r[4] and r[3]<r[5]]

# ---- walls ----
W=[]
def w(path,t): W.append({'path':path,'thickness':t})
# demising L | middle
w([[10.98,0.43],[10.98,13.98]],0.2)
# L unit1|unit0
w([[1.6,10.4],[10.98,10.4]],0.2)
# R boundary (stair east face at x27.4 y6.52-7.94 is core wall)
w([[26.3,0.43],[26.3,6.52]],0.2)
w([[27.4,6.52],[27.4,13.98]],0.2)
w([[26.3,6.52],[27.4,6.52]],0.2)
# R unit4|unit2
w([[26.3,6.52],[36.85,6.52]],0.2)
# S-wrap north = stair south face + leg
w([[10.98,6.52],[17.94,6.52]],0.2)
w([[20.43,6.52],[27.4,6.52]],0.2)
w([[17.94,1.95],[17.94,6.52]],0.2)
w([[20.43,1.95],[20.43,6.52]],0.2)
w([[17.94,1.95],[20.43,1.95]],0.2)
# N south = stair north face
w([[10.98,7.94],[21.95,7.94]],0.2)
w([[23.27,7.94],[27.4,7.94]],0.2)
# elevator walls (north/east/west faces; south face touches stair gap)
w([[21.95,8.07],[21.95,9.68]],0.15)
w([[23.27,8.07],[23.27,9.68]],0.15)
w([[21.95,9.68],[23.27,9.68]],0.15)
w([[21.95,8.07],[23.27,8.07]],0.15)
# N-west | N-east
w([[21.95,9.68],[21.95,13.98]],0.2)

# internal walls unit1
w([[5.5,0.43],[5.5,5.5]],0.1)
w([[1.6,4.2],[5.5,4.2]],0.1)
w([[1.6,7.4],[5.0,7.4]],0.1)
w([[5.0,5.5],[5.0,10.4]],0.1)
w([[5.5,5.5],[10.98,5.5]],0.0)   # kitchen open to living
w([[8.6,5.5],[8.6,10.4]],0.1)
w([[8.6,8.2],[10.98,8.2]],0.1)
w([[5.0,8.2],[8.6,8.2]],0.1)
w([[5.5,8.2],[8.6,8.2]],0.0)   # kitchen open to corridor
# internal unit0
w([[6.6,10.4],[6.6,13.98]],0.0)  # kitchen open
w([[9.0,10.4],[9.0,13.98]],0.1)
w([[9.0,12.3],[10.98,12.3]],0.1)
# internal unit4
w([[31.0,7.94],[31.0,13.98]],0.1)
w([[26.3,9.6],[31.0,9.6]],0.1)
w([[27.4,6.52],[27.4,9.6]],0.1)
w([[31.0,4.6],[36.85,4.6]],0.1)
w([[26.3,9.6],[26.3,13.98]],0.1)
w([[26.3,11.8],[27.4,11.8]],0.1)
w([[27.4,9.6],[31.0,9.6]],0.1)
w([[27.4,11.0],[31.0,11.0]],0.1)
w([[31.0,7.94],[36.85,7.94]],0.0) # living open? no - bedroom3 below; make wall
# internal unit2
w([[31.0,0.43],[31.0,6.52]],0.1)
w([[26.3,4.6],[36.85,4.6]],0.1)
w([[34.0,4.6],[34.0,6.52]],0.1)
w([[31.0,4.6],[34.0,4.6]],0.0)  # kitchen open to living
# internal unit3
w([[16.0,9.7],[21.95,9.7]],0.1)
w([[10.98,9.7],[16.0,9.7]],0.1)
w([[16.0,7.94],[16.0,13.98]],0.1)
w([[14.2,7.94],[14.2,9.7]],0.1)
w([[19.0,7.94],[19.0,9.7]],0.1)
w([[16.0,9.7],[19.0,9.7]],0.0)  # kitchen open to living
# internal unit5
w([[23.27,9.68],[23.27,13.98]],0.1)
w([[21.95,11.5],[23.27,11.5]],0.1)
w([[23.27,9.68],[27.4,9.68]],0.1)
w([[23.27,11.5],[23.27,13.98]],0.0) # kitchen open to living
# internal unit6
w([[10.98,4.0],[17.94,4.0]],0.1)
w([[15.0,0.43],[15.0,4.0]],0.1)
w([[20.43,4.0],[27.4,4.0]],0.1)
w([[24.0,4.0],[24.0,6.52]],0.1)
w([[20.43,0.43],[20.43,4.0]],0.1)
w([[17.94,1.95],[20.43,1.95]],0.0)
w([[20.43,4.0],[24.0,4.0]],0.0)  # kitchen open to living

labels=[{'at':[(r[2]+r[4])/2,(r[3]+r[5])/2],'type':r[1],'unit':r[0]} for r in R]
# balconies
labels += [
 {'at':[0.7,3.46],'type':'balcony','unit':1},
 {'at':[10.25,14.77],'type':'balcony','unit':1},
 {'at':[19.2,14.77],'type':'balcony','unit':3},
 {'at':[28.1,14.77],'type':'balcony','unit':4},
 {'at':[37.77,3.48],'type':'balcony','unit':2},
]
doors=[]
res,polys,cov=compute(W,labels,doors)
print('coverage',round(cov,4))
for lab,p,a in res:
    print(lab.get('unit'),lab['type'],round(a,2), 'OK' if p else 'NOLABEL')
print('unit net', {k:round(v,1) for k,v in sorted(unit_net(res).items())})
print('targets', {0:27,1:87,2:45,3:65,4:82,5:27,6:65})
