from build import *
walls=[]
def W(pts,th): walls.append((pts,th))
def V(x,th,y0=-3,y1=10): W([[x,y0],[x,y1]],th)
def H(y,x0,x1,th): W([[x0,y],[x1,y]],th)

Lx=12.6; Rx=20.9
V(16.06,0.2); V(18.60,0.2)      # stair enclosure
V(Lx,0.2); V(Rx,0.2)            # unit|landing

# unit0
W([[7.5,3.4],[7.5,10]],0.12)    # bedroom|kitchen (north only)
V(10.3,0.12)                    # living | east column
H(3.4,2,10.3,0.12)              # living | north band
H(2.2,10.3,Lx,0.12)             # hall|storage
H(4.7,10.3,Lx,0.12)             # hall|bath

# unit1
cy0,cy1=2.7,4.0
H(cy0,Rx,41,0.12); H(cy1,Rx,41,0.12)
for x in [24.6,28.6,32.6,34.6]: W([[x,cy1],[x,10]],0.12)   # north
for x in [27.5,31.5,34.5]: W([[x,-3],[x,cy0]],0.12)        # south

labels=[]
def L(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
L(14.3,3.3,'corridor'); L(19.75,3.3,'corridor')
L(6.5,1.2,'living',0); L(5.4,5.6,'bedroom',0); L(8.9,5.6,'kitchen',0)
L(11.4,6.2,'bathroom',0); L(11.4,3.4,'corridor',0); L(11.4,0.6,'storeroom',0)
L(22.5,4.8,'kitchen',1); L(26.6,6.0,'bedroom',1); L(30.6,6.0,'bedroom',1)
L(33.6,5.5,'bathroom',1); L(36.9,6.0,'bedroom',1)
L(24.0,0.9,'living',1); L(29.5,0.9,'bedroom',1); L(33.0,0.9,'bathroom',1); L(36.9,0.9,'storeroom',1)
L(30.0,3.35,'corridor',1)

doors=[]
def D(x,y,w,k): doors.append({'at':[x,y],'width':w,'kind':k})
D(Lx,3.4,1.0,'entrance'); D(Rx,3.35,1.0,'entrance')
D(16.06,3.3,1.2,'room'); D(18.60,3.3,1.2,'room')
D(6.0,3.4,0.8,'room'); D(8.9,3.4,0.8,'room'); D(10.3,3.4,0.8,'room')
D(11.4,4.7,0.8,'room'); D(11.4,2.2,0.8,'room')
D(22.5,cy1,0.8,'room'); D(26.6,cy1,0.8,'room'); D(30.6,cy1,0.8,'room'); D(33.6,cy1,0.8,'room'); D(36.9,cy1,0.8,'room')
D(24.0,cy0,0.9,'room'); D(29.5,cy0,0.8,'room'); D(33.0,cy0,0.8,'room'); D(36.9,cy0,0.8,'room')

for c in data['cores']:
    if c['type']=='shaft':
        poly=tf(Polygon(c['polygon']))
        W([(round(x,3),round(y,3)) for x,y in poly.exterior.coords],0.1)

ww,ua,cov,unused,comps=build(walls,labels,doors)
print('n comps',len(comps))
try:
    for g in unused.geoms:
        if g.area>0.3: print('  unused',round(g.area,2),[round(v,2) for v in g.centroid.coords[0]])
except: print('  unused',round(unused.area,2))
