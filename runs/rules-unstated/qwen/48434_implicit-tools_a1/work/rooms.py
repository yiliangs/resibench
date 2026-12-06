import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from checker import PL, COREU, FAC, to_world, build, report
import layout as shell

W = list(shell.W)   # shell walls (cores, demising, corridors, balconies)
D = []
L = []
def w(path,t): W.append({'path':path,'thickness':t})
def room(u,t,rect,lp):
    x0,y0,x1,y1 = rect
    w([[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]],0.08)
    L.append({'at':lp,'type':t,'unit':u})
def pub(t,rect,lp):
    x0,y0,x1,y1 = rect
    w([[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]],0.08)
    L.append({'at':lp,'type':t})
def roompoly(u,t,pts,lp):
    w([list(p) for p in pts]+[list(pts[0])],0.08)
    L.append({'at':lp,'type':t,'unit':u})
def d(at,wd,k): D.append({'at':at,'width':wd,'kind':k})

# ---------------- UNIT 0 (4.5rm, 101) ----------------
room(0,'living',   (-20.16,19.0,-16.0,26.075), (-18.2,23.0))
room(0,'corridor', (-20.16,26.075,-17.925,32.9), (-19.1,29.5))   # wrap hall
room(0,'corridor', (-17.925,27.725,-11.02,29.0), (-14.5,28.35)) # gallery
room(0,'bedroom',  (-17.925,29.0,-14.4,32.9), (-16.2,30.8))
room(0,'bedroom',  (-14.4,29.0,-11.02,32.9), (-12.7,30.8))
room(0,'corridor', (-16.0,24.2,-11.02,26.075), (-13.5,25.1))    # entrance hall
room(0,'bedroom',  (-16.0,19.0,-12.8,23.0), (-14.4,21.0))
room(0,'bathroom', (-16.0,23.0,-14.2,24.2), (-15.1,23.6))       # WC
room(0,'storeroom',(-14.2,23.0,-12.8,24.2), (-13.5,23.6))
room(0,'kitchen',  (-12.8,19.7,-10.2,24.2), (-11.5,22.0))
room(0,'bathroom', (-10.2,22.0,-8.28,24.21), (-9.2,23.1))
room(0,'storeroom',(-10.2,19.7,-8.28,22.0), (-9.2,20.9))
L.append({'at':[-20.6,27.5],'type':'balcony','unit':0})

# ---------------- UNIT 1 (4.5rm, 100) ----------------
room(1,'living',   (16.0,19.6,20.9,24.525), (18.3,22.0))
room(1,'bedroom',  (11.92,18.2,15.0,22.6), (13.4,20.4))
room(1,'storeroom',(15.0,18.2,16.0,22.6), (15.5,20.4))
roompoly(1,'kitchen', [(9.1,18.2),(11.92,18.2),(11.92,24.47),(11.42,24.47),(11.42,22.14),(9.1,22.14)], (10.5,20.2))
room(1,'corridor', (11.92,22.6,16.0,24.525), (13.9,23.6))       # entrance hall
room(1,'corridor', (17.925,24.525,20.9,29.0), (19.4,27.0))      # wrap hall
room(1,'corridor', (11.92,26.475,17.925,27.5), (14.9,27.0))     # gallery
room(1,'bedroom',  (14.9,27.5,17.925,31.4), (16.4,29.4))
room(1,'bedroom',  (11.92,27.5,14.9,31.4), (13.4,29.4))
room(1,'bathroom', (17.925,29.0,19.4,31.4), (18.6,30.2))
room(1,'bathroom', (19.4,29.0,20.9,31.4), (20.1,30.2))          # WC
L.append({'at':[21.4,25.9],'type':'balcony','unit':1})

# ---------------- UNIT 2 (3.5rm, 85) ----------------
room(2,'bedroom',  (-8.08,19.7,-4.5,23.0), (-6.3,21.3))
room(2,'bedroom',  (-8.08,23.0,-4.5,26.275), (-6.3,24.6))
room(2,'corridor', (-4.5,19.7,-3.925,26.275), (-4.2,25.0))      # hall strip
room(2,'kitchen',  (-7.98,27.775,-3.925,31.85), (-6.0,29.7))
room(2,'living',   (-3.925,19.2,0.4,26.275), (-1.8,23.0))
room(2,'corridor', (-3.925,26.275,0.4,28.2), (-1.8,27.2))       # hall
room(2,'bathroom', (-3.925,29.8,-1.5,31.85), (-2.7,30.8))
room(2,'bathroom', (-3.925,28.2,-1.5,29.8), (-2.7,29.0))        # WC
room(2,'storeroom',(-1.5,30.2,0.4,31.85), (-0.5,31.0))
room(2,'corridor', (-1.5,28.2,0.4,30.2), (-0.5,29.2))           # hall2

# ---------------- UNIT 3 (3.5rm, 85) ----------------
room(3,'bedroom',  (5.5,18.2,9.0,21.6), (7.2,19.9))
room(3,'bedroom',  (5.5,21.6,9.0,24.975), (7.2,23.3))
room(3,'corridor', (5.075,18.2,5.5,24.975), (5.3,24.0))         # hall strip
room(3,'kitchen',  (5.075,26.325,9.1,30.4), (7.0,28.3))
room(3,'living',   (0.6,17.7,5.075,24.975), (2.8,21.5))
room(3,'corridor', (0.6,24.975,5.075,27.0), (2.8,26.0))         # hall
room(3,'bathroom', (0.6,28.5,2.6,30.4), (1.6,29.4))
room(3,'bathroom', (0.6,27.0,2.6,28.5), (1.6,27.7))             # WC
room(3,'storeroom',(2.6,28.5,5.075,30.4), (3.8,29.4))
room(3,'corridor', (2.6,27.0,5.075,28.5), (3.8,27.7))           # hall2

# ---------------- DOORS ----------------
# unit 0
d([-13.5,26.0],1.0,'entrance')
d([-16.0,25.2],0.9,'room')
d([-11.6,24.2],0.8,'room')
d([-15.1,24.2],0.7,'room')
d([-13.6,24.2],0.7,'room')
d([-16.0,21.0],0.8,'room')
d([-19.0,26.075],0.9,'room')
d([-17.925,28.4],0.9,'room')
d([-16.2,29.0],0.8,'room')
d([-12.7,29.0],0.8,'room')
d([-10.2,23.1],0.7,'room')
d([-10.2,20.9],0.7,'room')
d([-20.16,27.5],0.8,'room')
# unit 1
d([13.9,24.6],1.0,'entrance')
d([16.0,23.6],0.9,'room')
d([13.4,22.6],0.8,'room')
d([15.5,22.6],0.7,'room')
d([11.92,23.6],0.8,'room')
d([19.4,24.525],0.9,'room')
d([17.925,27.0],0.9,'room')
d([16.4,27.5],0.8,'room')
d([13.4,27.5],0.8,'room')
d([18.6,29.0],0.7,'room')
d([20.1,29.0],0.7,'room')
d([20.9,26.0],0.8,'room')
# unit 2
d([-4.2,26.2],1.0,'entrance')
d([-4.5,21.3],0.8,'room')
d([-4.5,24.6],0.8,'room')
d([-3.925,23.0],0.9,'room')
d([-1.8,26.275],0.9,'room')
d([-3.925,28.0],0.8,'room')
d([-2.7,28.2],0.7,'room')
d([-0.5,28.2],0.8,'room')
d([-1.5,30.0],0.7,'room')
d([-0.5,30.2],0.7,'room')
# unit 3
d([5.3,24.9],1.0,'entrance')
d([5.5,19.9],0.8,'room')
d([5.5,23.3],0.8,'room')
d([5.075,22.0],0.9,'room')
d([2.8,24.975],0.9,'room')
d([1.6,27.0],0.7,'room')
d([3.8,27.0],0.8,'room')
d([5.075,27.7],0.8,'room')
d([3.8,28.5],0.7,'room')
d([1.6,28.5],0.7,'room')
# cores / public
d([-10.92,26.9],1.0,'room')
d([-8.08,26.95],1.0,'room')
d([-9.69,26.06],0.9,'room')
d([9.0,25.65],1.0,'room')
d([11.82,25.5],1.0,'room')
d([10.43,24.545],0.9,'room')

# public corridor labels
L.append({'at':[-14.5,26.9],'type':'corridor'})
L.append({'at':[-6.0,26.95],'type':'corridor'})
L.append({'at':[7.0,25.65],'type':'corridor'})
L.append({'at':[14.9,25.5],'type':'corridor'})

if __name__=='__main__':
    polys, spaces = report(W,D,L)
    print('n spaces', len(polys))
    for i,p in enumerate(polys):
        c=p.representative_point()
        print(i, round(p.area,2), round(c.x,2), round(c.y,2))
