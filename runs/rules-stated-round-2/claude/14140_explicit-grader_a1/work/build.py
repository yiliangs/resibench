import json
from geo import *
F=0.35
W=[]  # (pts, t)
def w(pts,t=0.12): W.append((pts,t))
# ---- lower ----
w([(0.15,5.925),(8.3,5.925)],0.14)              # stair A bottom / unit0 hall top
w([(0.15,8.5),(11.95,8.5)],0.38)          # stair A top + shaft
w([(8.3,4.5),(8.3,8.5)])
w([(7.55,8.5),(7.55,17.335)])                 # corridor east / unit0 hall/kitchen / unit1 spine
w([(4.04,0.15),(4.04,5.917)],0.3)            # unit0 bedroom wall over shafts
w([(4.04,4.5),(8.3,4.5)])                   # unit0 hall bottom
w([(6.3,0.15),(6.3,4.5)])                  # unit0 bath/living
w([(8.3,4.5),(11.95,4.5)],0)                # unit0 living/kitchen open
# unit1
w([(4.26,8.494),(4.26,13.01)])               # B1 east
w([(0.15,13.01),(7.55,13.01)])               # B1/B2 top, bath bottom
w([(5.62,10.02),(7.55,10.02)])               # stub top / store bottom
w([(5.62,10.02),(5.62,11.66)])               # store west
w([(5.62,11.66),(7.55,11.66)])               # store top
w([(5.36,13.01),(5.36,17.33)])               # B2/bath
w([(7.55,11.3),(11.95,11.3)],0)              # kitchen/living open
w([(0.15,17.355),(12.9,17.355)],0.45)          # demising lower/upper + shaft
# ---- upper ----
w([(1.1,28.165),(5.41,28.165)],0.45)         # stair B bottom + shaft
w([(5.41,21.21),(5.41,28.384)])              # west band / hall / vestibule west
w([(6.76,22.66),(6.76,28.46)])               # hall east / vestibule east
w([(6.76,17.33),(6.76,21.21)],0)             # living/kitchen open (unit2)
w([(5.41,26.89),(6.76,26.89)])               # vestibule bottom (entrance)
w([(6.70,28.46),(12.85,28.46)],0.22)          # landing bottom + shaft / unit2-unit3
w([(8.575,28.46),(8.575,30.895)])            # landing east
w([(1.1,30.9),(12.85,30.9)],0.38)        # stair B top + shaft / unit3 bottom
w([(1.1,21.21),(13.4,21.21)])                # living top / branch bottom
w([(8.55,17.33),(8.55,21.21)])               # kitchen/B_e1
w([(1.1,24.66),(5.41,24.66)])                # B_w2/B_w3
w([(6.76,22.66),(9.7,22.66)])                # branch top
w([(9.7,21.21),(9.7,25.4)])                  # B_e2 west
w([(6.76,25.4),(12.85,25.4)])                # bath top / B_e2 top
w([(9.0,25.4),(9.0,28.46)])                  # bath2 / loggia
# unit3
w([(5.06,30.895),(5.06,40.25)])              # west band
w([(8.575,30.895),(8.575,40.25)])            # east band
w([(1.1,35.8),(5.06,35.8)])
w([(8.575,35.8),(12.85,35.8)])
w([(6.42,32.42),(8.575,32.42)])              # hall bottom / bath
w([(6.42,32.42),(6.42,36.6)])                # hall vertical / bath
w([(6.42,36.6),(8.575,36.6)])                # bath top / hall top
w([(5.06,38.12),(8.575,38.12)])              # hall top / WC
LB=[]
def lb(p,t,u=None): LB.append((p,t,u))
# unit0
lb((2,3),'bedroom',0); lb((5.0,2.5),'bathroom',0); lb((5.8,5.2),'corridor',0)
lb((9,2.5),'living',0); lb((10,6.5),'kitchen',0); lb((7,7.1),'corridor')
# unit1
lb((2,10.8),'bedroom',1); lb((2.5,15),'bedroom',1); lb((6.4,15),'bathroom',1)
lb((6.5,10.8),'storeroom',1); lb((4.9,9.3),'corridor',1); lb((9.6,14.2),'living',1); lb((9.6,10.2),'kitchen',1)
# unit2
lb((3.5,19.3),'living',2); lb((7.6,19.3),'kitchen',2); lb((10.6,19.3),'bedroom',2)
lb((3.3,22.9),'bedroom',2); lb((3.3,26.2),'bedroom',2); lb((6.08,24),'corridor',2)
lb((11.2,23.3),'bedroom',2); lb((8.2,24),'bathroom',2); lb((7.9,27),'bathroom',2)
lb((10.9,27),'balcony',2); lb((6.08,27.6),'corridor'); lb((7.6,29.6),'corridor')
# unit3
lb((10.6,29.6),'kitchen',3); lb((3.1,33.4),'bedroom',3); lb((3.1,38),'bedroom',3)
lb((10.6,33.4),'living',3); lb((10.6,38),'bedroom',3); lb((7.5,34.5),'bathroom',3)
lb((6.8,39.1),'bathroom',3); lb((5.77,34.5),'corridor',3)
DR=[]
def dr(p,wd,k='room'): DR.append((p,wd,k))
dr((6.6,5.917),1.0,'entrance'); dr((4.04,5.2),0.9); dr((5.2,4.5),0.9); dr((7.0,4.5),0.9)
dr((6.6,8.494),1.0,'entrance'); dr((4.26,11.0),0.9); dr((6.9,10.02),0.9); dr((4.8,13.01),0.9)
dr((6.5,13.01),0.9); dr((7.55,12.35),0.9)
dr((6.085,26.89),0.95,'entrance'); dr((6.085,21.21),0.9); dr((5.41,22.9),0.9); dr((5.41,25.6),0.9)
dr((9.1,21.21),0.9); dr((9.7,21.95),0.9); dr((9.0,22.66),0.9); dr((6.76,26.3),0.9); dr((11.0,25.4),0.9)
dr((7.6,30.895),1.0,'entrance'); dr((5.06,33.5),0.9); dr((8.575,31.7),0.9); dr((6.42,33.8),0.9)
dr((5.06,37.4),0.9); dr((8.575,37.4),0.9); dr((6.8,38.12),0.9); dr((10.6,30.895),0.9)
out={"facade":F,
 "walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=G(p),type=t,**({} if u is None else {"unit":u})) for p,t,u in LB],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in DR]}
json.dump(out,open('layout.json','w'))
