import json,math
from shapely.geometry import Polygon,box,LineString,Point,MultiLineString
from shapely.ops import unary_union,linemerge
from geo import *

# rooms: name -> (unit, type, [rects (u0,u1,v0,v1)])
R_={}
def room(name,unit,typ,*rects): R_[name]=(unit,typ,list(rects))
Wf,S_,Ef=2.21,1.15,16.07
# ---- A unit
room('A_liv','A','living',(Wf,6.6,S_,5.9))
room('A_kit','A','kitchen',(6.6,8.8,S_,4.6))
room('A_bed2','A','bedroom',(8.8,12.0,S_,4.6))
room('A_bedSE','A','bedroom',(12.0,Ef,S_,4.6))
room('A_corr','A','corridor',(6.6,13.6,4.6,5.9),(10.4,12.4,5.9,9.02),(10.4,13.84,9.02,11.6))
room('A_bedE','A','bedroom',(12.4,Ef,5.9,9.02),(13.6,Ef,4.6,5.9))
room('A_bath','A','bathroom',(7.6,10.4,5.9,8.4))
room('A_wc','A','bathroom',(7.6,10.4,8.4,10.2))
room('B_store','B','storeroom',(7.6,10.4,10.2,11.6))
# ---- B
room('B_bed1','B','bedroom',(Wf,6.25,5.9,8.95))
room('B_bed2','B','bedroom',(Wf,6.25,8.95,12.0))
room('B_liv','B','living',(Wf,6.25,12.0,15.8))
room('B_corr','B','corridor',(6.25,7.6,5.9,13.8),(7.6,13.84,11.6,13.8))
room('B_kit','B','kitchen',(6.25,10.6,13.8,16.55))
room('B_bath','B','bathroom',(10.6,13.84,13.8,16.55))
room('P0','P','corridor',(13.84,14.93,12.73,16.81))
# ---- C
room('C_liv','C','living',(Wf,6.25,15.8,18.9),(6.25,7.6,16.55,18.9))
room('C_bed1','C','bedroom',(Wf,6.25,18.9,21.75))
room('C_bed2','C','bedroom',(Wf,6.25,21.75,24.66))
room('C_corr','C','corridor',(6.25,7.6,18.9,24.66),(7.6,12.0,20.53,21.9))
room('C_din','C','dining',(7.6,10.8,16.55,20.53))
room('C_kit','C','kitchen',(10.8,13.84,16.55,20.53))
room('C_bath','C','bathroom',(7.6,10.4,21.9,24.66))
room('C_store','C','storeroom',(10.4,12.0,21.9,24.66))
room('P1','P','corridor',(12.0,14.93,20.53,24.66))
# ---- D
Wu,N,Eu=-1.35,44.03,12.51
room('D_bed1','D','bedroom',(Wu,2.6,24.66,28.4))
room('D_store','D','storeroom',(2.6,4.24,24.66,25.9))
room('D_corr','D','corridor',(2.6,4.24,25.9,28.4),(2.9,4.24,28.4,34.2))
room('D_bed2','D','bedroom',(Wu,2.9,28.4,31.3))
room('D_bed3','D','bedroom',(Wu,2.9,31.3,34.2))
room('D_liv','D','living',(Wu,2.9,34.2,38.2),(Wu,1.0,38.2,39.6))
room('D_kit','D','kitchen',(2.9,5.05,34.2,38.2))
room('D_bath','D','bathroom',(4.24,7.0,28.32,30.8))
room('D_wc','D','bathroom',(4.24,7.0,30.8,34.2))
room('P2','P','corridor',(7.0,11.36,28.32,32.43))
# ---- E
room('E_corr','E','corridor',(5.05,7.0,34.2,36.15),(7.0,10.27,34.6,36.15),(5.05,6.4,36.15,38.2),(1.0,6.4,38.2,39.6))
room('E_bath','E','bathroom',(7.0,10.27,32.43,34.6))
room('E_kit','E','kitchen',(6.4,8.6,36.15,39.6))
room('E_bedE','E','bedroom',(8.6,Eu,36.15,39.6))
room('E_liv','E','living',(6.4,Eu,39.6,N))
room('E_bedN','E','bedroom',(3.2,6.4,39.6,N))
room('E_bedNW','E','bedroom',(Wu,3.2,39.6,N))

OPEN={frozenset(p) for p in [('A_liv','A_kit'),('B_liv','B_kit'),('C_liv','C_din'),('C_din','C_kit'),('D_liv','D_kit'),('E_kit','E_liv')]}
UNITIDX={'A':0,'B':1,'C':3,'D':4,'E':2,'P':None}
CORE_WALLS=[([(Ef,9.02),(13.84,9.02),(13.84,12.73)],0.24),([(13.84,16.81),(13.84,20.53)],0.24),
  ([(12.0,24.66),(4.24,24.66),(4.24,28.32),(7.0,28.32)],0.24),([(10.27,32.43),(10.27,36.15),(Eu,36.15)],0.24),
  ([(6.035,24.66),(6.035,26.66)],0.21),([(4.24,26.66),(6.035,26.66)],0.24)]
DOORS=[
 (13.84,10.3,1.0,'entrance'),(6.6,5.25,0.9,'room'),(10.5,4.6,0.8,'room'),(12.8,4.6,0.8,'room'),(12.4,7.4,0.8,'room'),
 (10.4,7.2,0.8,'room'),(10.4,9.3,0.8,'room'),(9.0,11.6,0.8,'room'),
 (13.84,13.25,0.9,'entrance'),(6.25,7.4,0.8,'room'),(6.25,10.5,0.8,'room'),(6.25,12.9,0.9,'room'),(9.0,13.8,0.8,'room'),(12.2,13.8,0.8,'room'),
 (12.0,21.2,0.9,'entrance'),(6.92,18.9,0.9,'room'),(6.25,20.3,0.8,'room'),(6.25,23.2,0.8,'room'),(7.6,19.7,0.8,'room'),(9.0,21.9,0.8,'room'),(11.2,21.9,0.8,'room'),
 (4.24,27.5,1.0,'entrance'),(3.42,25.9,0.8,'room'),(2.6,27.2,0.8,'room'),(2.9,29.8,0.8,'room'),(2.9,32.7,0.8,'room'),(3.57,34.2,0.9,'room'),(4.24,29.6,0.8,'room'),(4.24,32.5,0.8,'room'),
 (10.27,35.4,1.0,'entrance'),(2.0,39.6,0.8,'room'),(4.8,39.6,0.8,'room'),(9.4,36.15,0.8,'room'),(6.4,37.2,0.8,'room'),(8.6,34.6,0.8,'room'),(7.5,39.6,0.9,'room'),
]
