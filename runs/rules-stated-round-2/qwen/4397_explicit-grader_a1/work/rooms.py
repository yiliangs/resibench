import json, math
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
from geom import outline_r, cores_r, unrot, DATA

FAC = 0.25
# rooms: (u0,v0,u1,v1,type,unit). open connections handled via OPEN list of shared edges.
R = []
def room(u0,v0,u1,v1,t,unit): R.append((u0,v0,u1,v1,t,unit))

# ---- U0 south end (4.5) ----
room(-0.43,2.7,3.0,6.0,'bedroom',0)      # bed3
room(-0.43,6.0,3.0,9.0,'bedroom',0)      # bedA
room(3.0,2.7,5.0,8.0,'corridor',0)       # hall main
room(3.0,8.0,7.0,9.0,'corridor',0)       # hall arm
room(5.0,2.7,7.0,6.0,'kitchen',0)        # enclosed, south facade
room(5.0,6.0,7.0,8.0,'bathroom',0)       # bath1
room(7.0,2.7,11.5,9.0,'living',0)        # living
room(11.5,2.7,16.35,6.0,'bedroom',0)     # bed1 main
room(13.5,6.0,16.35,9.0,'bedroom',0)     # bed1 wing
room(11.5,6.0,13.5,9.0,'bathroom',0)     # bath2

# ---- U1 east big (4.5) region A+B+C ----
room(5.8,9.0,7.0,22.8,'corridor',1)      # hall west strip
room(7.0,9.0,12.0,11.48,'kitchen',1)     # open to living
room(12.0,9.0,16.35,11.48,'living',1)    # living south part (A east)
room(11.64,11.48,16.35,14.54,'bedroom',1)# bed3 (B)
room(7.0,14.6,14.7,19.5,'living',1)      # living north part (C)
room(5.8,14.6,7.0,16.6,'bathroom',1)     # bath1 (overlaps hall? hall to 22.8) -> fix below
room(10.0,19.5,14.7,22.8,'bedroom',1)    # bed1
room(7.0,19.5,10.0,22.8,'bedroom',1)     # bed2
room(7.0,14.6,10.0,16.6,'bathroom',1)    # bath1
room(10.0,14.6,14.7,16.6,'kitchen',1)    # placeholder

# ---- U6 west bar (4.5) ----
room(-0.43,9.0,4.3,11.0,'bedroom',6)     # bed south
room(-0.43,11.0,4.3,14.49,'living',6)
room(1.29,14.49,4.3,18.0,'kitchen',6)
room(0.17,18.0,4.3,22.8,'bedroom',6)
room(0.17,22.8,4.3,27.0,'bedroom',6)
room(0.17,27.0,4.3,31.0,'bedroom',6)
room(0.17,31.0,4.3,36.32,'bathroom',6)

# ---- U2 en_s (3.5) ----
room(5.8,22.8,7.1,32.5,'corridor',2)
room(7.1,22.8,12.95,26.5,'living',2)
room(7.1,26.5,12.95,30.0,'bedroom',2)
room(7.1,30.0,12.95,32.5,'bedroom',2)
room(5.8,22.8,7.1,25.0,'kitchen',2)

# ---- U4 en_n (3.5) ----
room(5.8,32.5,7.1,40.5,'corridor',4)
room(7.1,32.5,12.95,36.5,'living',4)
room(7.1,36.5,12.95,40.0,'bedroom',4)
room(7.1,40.0,12.95,44.1,'bedroom',4)

# ---- U3 nw (2.5) ----
room(0.17,44.1,5.95,48.5,'living',3)
room(0.17,48.5,5.95,52.75,'bedroom',3)
room(0.17,38.83,4.3,44.1,'kitchen',3)

# ---- U5 ne (2.5) ----
room(6.05,44.1,12.95,48.5,'living',5)
room(6.05,48.5,12.95,52.75,'bedroom',5)

if __name__=='__main__':
    from collections import defaultdict
    byu=defaultdict(float)
    for u0,v0,u1,v1,t,u in R:
        byu[u]+=(u1-u0)*(v1-v0)
    print('gross per unit', dict(byu))
