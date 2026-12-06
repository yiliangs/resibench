from build import *

walls=[]
def W(pts,th): walls.append((pts,th))
def V(x,th,y0=-3,y1=10): W([[x,y0],[x,y1]],th)      # vertical, clipped to facade
def H(y,x0,x1,th): W([[x0,y],[x1,y]],th)

Lx=12.6      # unit0 | left landing
Rx=20.9      # right landing | unit1

# demising at stair faces
V(16.06,0.2); V(18.60,0.2)
# unit | landing
V(Lx,0.2); V(Rx,0.2)

# ---- unit0 ----
V(7.5,0.12)                 # bedroom | kitchen  (north band)
V(10.3,-0.0) if False else None
V(10.3,0.12)                # kitchen | bath / hall column
H(3.4,2,10.3,0.12)          # living | north band (west part)
H(2.2,10.3,Lx,0.12)         # hall | storage
H(4.7,10.3,Lx,0.12)         # hall | bath
# living extends south of north band across to hall column
# bedroom north-west, kitchen north-mid, bath north-east(col), hall mid-east, storage SE

# ---- unit1 ----
cy0,cy1=2.7,4.0
H(cy0,Rx,41,0.12); H(cy1,Rx,41,0.12)
for x in [28.0,32.0,36.0]: V(x,0.12)          # north partitions (clip full) -> but must stop at corridor
# restrict north partitions to north band by using explicit y
walls.pop();walls.pop();walls.pop()
for x in [28.0,32.0,36.0]: W([[x,cy1],[x,10]],0.12)
for x in [25.0,29.2,32.2,36.0]: W([[x,-3],[x,cy0]],0.12)

labels=[]
def L(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
L(14.3,3.3,'corridor')
L(19.75,3.3,'corridor')
# unit0
L(6.0,1.2,'living',0)
L(5.4,5.6,'bedroom',0)
L(8.9,5.6,'kitchen',0)
L(11.4,6.2,'bathroom',0)
L(11.4,3.4,'corridor',0)
L(11.4,0.6,'storeroom',0)
# unit1
L(24.4,6.0,'living',1)
L(30.0,6.0,'bedroom',1)
L(34.0,6.0,'bedroom',1)
L(37.6,6.0,'bedroom',1)
L(22.9,0.9,'kitchen',1)
L(27.1,0.9,'bedroom',1)
L(30.7,0.9,'bathroom',1)
L(34.1,0.9,'bathroom',1)
L(37.6,0.9,'storeroom',1)
L(30.0,3.35,'corridor',1)

doors=[]
def D(x,y,w,k): doors.append({'at':[x,y],'width':w,'kind':k})
D(Lx,3.4,1.0,'entrance'); D(Rx,3.35,1.0,'entrance')
D(16.06,3.3,1.2,'room'); D(18.60,3.3,1.2,'room')
# unit0
D(6.0,3.4,0.8,'room')     # bedroom->living
D(8.9,3.4,0.8,'room')     # kitchen->living
D(10.3,3.4,0.8,'room')    # living->hall
D(11.4,4.7,0.8,'room')    # hall->bath
D(11.4,2.2,0.8,'room')    # hall->storage
# unit1
D(24.4,cy1,0.9,'room'); D(30.0,cy1,0.8,'room'); D(34.0,cy1,0.8,'room'); D(37.6,cy1,0.8,'room')
D(22.9,cy0,0.8,'room'); D(27.1,cy0,0.8,'room'); D(30.7,cy0,0.8,'room'); D(34.1,cy0,0.8,'room'); D(37.6,cy0,0.8,'room')

# shaft rings (frame)
for c in data['cores']:
    if c['type']=='shaft':
        poly=tf(Polygon(c['polygon']))
        ring=[(round(x,3),round(y,3)) for x,y in poly.exterior.coords]
        W(ring,0.1)

ww,ua,cov,unused,comps=build(walls,labels,doors)
print('n comps',len(comps))
print('unused geom type',unused.geom_type)
try:
    for g in unused.geoms:
        print('  unused',round(g.area,2),[round(v,2) for v in g.centroid.coords[0]])
except: print('  unused',round(unused.area,2))
