from build import *

V0 = -9.3
V1 = -1.98
U1 = 22.15
CW0, CW1 = 17.0, 20.26
T = 0.1
TD = 0.15

walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(u,v,typ,unit): labels.append(((u,v),typ,unit))
def D(u,v,w,kind): doors.append(((u,v),w,kind))

# ================= UNIT 0 =================
W([(17.0,-17.968),(17.0,V0)],T)          # west column | hall
W([(12.808,-14.2),(17.0,-14.2)],T)       # bedA | bedB
W([(12.384,-11.2),(17.0,-11.2)],T)       # bedB | bath+store
W([(14.6,-11.2),(14.6,V0)],T)            # store | bath
W([(18.6,-17.968),(18.6,V0)],T)          # hall | living/kitchen
W([(18.6,-13.0),(23.935,-13.0)],0)       # living | kitchen (open)
W([(12.384,V0),(22.84,V0)],TD)           # unit0 south cut
L(14.9,-16.1,'bedroom',0)
L(14.9,-12.7,'bedroom',0)
L(17.8,-15.0,'corridor',0)
L(21.3,-15.5,'living',0)
L(21.3,-11.5,'kitchen',0)
L(15.8,-10.2,'bathroom',0)
L(13.5,-10.2,'storeroom',0)
D(17.8,V0,0.95,'entrance')
D(17.0,-16.0,0.85,'room')                # bedA -> hall
D(17.0,-12.7,0.85,'room')                # bedB -> hall
D(18.6,-15.5,0.9,'room')                 # living -> hall
D(18.6,-11.5,0.9,'room')                 # kitchen -> hall
D(17.0,-10.2,0.8,'room')                 # bath -> hall
D(13.5,-11.2,0.8,'room')                 # store -> bedB

# ================= PUBLIC CORRIDOR =================
W([(CW0,V0),(CW0,V1)],TD)
W([(CW0,V0),(CW1,V0)],TD)
W([(CW0,V1),(CW1,V1)],TD)
W([(CW1,V0),(CW1,-3.79)],TD)
L(18.6,-5.5,'corridor',None)

# ================= UNIT 1 =================
W([(16.5,V1),(16.5,8.324)],T)
W([(12.891,0.606),(20.26,0.606)],T)
W([(12.891,2.6),(16.5,2.6)],T)           # bedroom | walk-in store
W([(16.5,3.2),(19.2,3.2)],T)             # bath | living
W([(19.2,3.2),(U1,3.2)],0)               # kitchen | living (open)
W([(19.2,0.606),(19.2,3.2)],T)           # bath | kitchen
W([(U1,0.606),(U1,8.324)],TD)
W([(12.891,V1),(20.26,V1)],TD)
W([(20.26,V1),(20.26,0.606)],TD)         # hall east vs stair
L(18.4,-0.7,'corridor',1)
L(14.7,-0.7,'storeroom',1)
L(17.8,1.9,'bathroom',1)
L(20.8,1.9,'kitchen',1)
L(19.5,5.8,'living',1)
L(14.7,5.5,'bedroom',1)
L(14.7,1.6,'storeroom',1)
D(19.2,V1,0.95,'entrance')
D(16.5,-0.7,0.85,'room')                 # store -> hall
D(17.8,0.606,0.8,'room')                 # bath -> hall
D(19.7,0.606,0.9,'room')                 # kitchen -> hall
D(16.5,4.5,0.85,'room')                  # bedroom -> living
D(14.7,2.6,0.8,'room')                   # walk-in -> bedroom

obj, rooms, solid = build(walls, labels, doors)
comps = report(rooms, obj['labels'])
json.dump(obj, open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
