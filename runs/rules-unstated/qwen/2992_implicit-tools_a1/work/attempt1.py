from build import *

# frame coords (25 deg). stair west face x=16.06, east face x=18.60
walls=[]
def W(pts,th): walls.append((pts,th))

# ---- landings / demising ----
Lx=12.9      # unit0 | left landing
Rx=20.2      # right landing | unit1
# stair demising walls (with opening to landing handled by door)
W([[16.06,-0.83],[16.06,7.99]],0.2)   # left landing | stair
W([[18.60,-0.83],[18.60,7.99]],0.2)   # stair | right landing
# unit | landing walls
W([[Lx,-0.83],[Lx,7.99]],0.2)
W([[Rx,-0.83],[Rx,7.99]],0.2)

# ---- unit0 (x 3.53..Lx) ----
W([[7.0,3.6],[7.0,8.3]],0.12)       # bedroom|kitchen
W([[10.9,-1.6],[10.9,8.3]],0.12)    # living|hall/bath/storage
W([[3.53,3.6],[10.9,3.6]],0.12)     # living|bedroom/kitchen
W([[10.9,2.4],[Lx,2.4]],0.12)       # hall|storage
W([[10.9,4.8],[Lx,4.8]],0.12)       # hall|bath

# ---- unit1 (x Rx..39.27) ----
# corridor y2.6..4.0
W([[Rx,2.6],[39.27,2.6]],0.12)
W([[Rx,4.0],[39.27,4.0]],0.12)
# north band
for x in [26.5,30.5,34.5,36.9]:
    W([[x,4.0],[x,8.3]],0.12)
# south band
for x in [24.0,28.0,32.0,35.5]:
    W([[x,-1.2],[x,2.6]],0.12)

labels=[]
def L(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
# public landings
L(14.5,3.3,'corridor')
L(19.4,3.3,'corridor')
# unit0
L(6.5,1.5,'living',0)
L(5.2,6.0,'bedroom',0)
L(9.0,6.0,'kitchen',0)
L(11.9,6.3,'bathroom',0)
L(11.9,3.6,'corridor',0)
L(11.9,0.5,'storeroom',0)
# unit1
L(23.3,6.0,'living',1)
L(28.5,6.0,'bedroom',1)
L(32.5,6.0,'bedroom',1)
L(35.7,6.0,'bathroom',1)
L(38.1,6.0,'storeroom',1)
L(22.0,0.8,'kitchen',1)
L(26.0,0.8,'bedroom',1)
L(30.0,0.8,'bedroom',1)
L(33.7,0.8,'bathroom',1)
L(37.4,0.8,'storeroom',1)
L(30.0,3.3,'corridor',1)

doors=[]
def D(x,y,w,k): doors.append({'at':[x,y],'width':w,'kind':k})
# entrances
D(Lx,3.6,1.0,'entrance')
D(Rx,3.3,1.0,'entrance')
# landing->stair openings
D(16.06,3.3,1.2,'room')
D(18.60,3.3,1.2,'room')
# unit0 internal
D(7.0,3.6,0.8,'room')   # bedroom? no bedroom door should be on its wall
D(6.0,3.6,0.8,'room')   # bedroom->living
D(9.0,3.6,0.8,'room')   # kitchen->living
D(10.9,3.6,0.8,'room')  # living->hall
D(11.9,4.8,0.8,'room')  # hall->bath
D(11.9,2.4,0.8,'room')  # hall->storage
# unit1 internal (doors from corridor)
D(23.3,4.0,0.9,'room')  # living
D(28.5,4.0,0.8,'room')
D(32.5,4.0,0.8,'room')
D(35.7,4.0,0.8,'room')
D(38.1,4.0,0.8,'room')
D(22.0,2.6,0.8,'room')
D(26.0,2.6,0.8,'room')
D(30.0,2.6,0.8,'room')
D(33.7,2.6,0.8,'room')
D(37.4,2.6,0.8,'room')

ww,ua,cov,unused,comps=build(walls,labels,doors)
print('n comps',len(comps))
for c in comps:
    print('  comp area',round(c.area,2),'centroid',[round(v,2) for v in c.centroid.coords[0]])
