import json
W=[]; L=[]; D=[]
def wall(pts, th=0.12): W.append({'path':[list(p) for p in pts],'thickness':th})
def lab(t,s,typ,unit=None):
    d={'at':[t,s],'type':typ}
    if unit is not None: d['unit']=unit
    L.append(d)
def door(t,s,w=0.9,kind='room'): D.append({'at':[t,s],'width':w,'kind':kind})
T=0.12; B=0.2

# ================= UNIT 0 (lower bar, 87) =================
wall([(19.9,-6.6),(19.9,0.6)],T)            # wing(dining) | kitchen
wall([(25.4,2.54),(25.4,3.1)],T)            # seal right strip
wall([(25.4,3.1),(26.5,3.1)],B)             # step
wall([(26.5,3.1),(26.5,7.64)],B)            # core wall staircase3
wall([(22.1,-8.6),(22.1,-4.0)],T)           # unused | bed2
wall([(19.4,-4.0),(25.9,-4.0)],T)           # bed2 | bed1/kitchen
wall([(22.1,-4.0),(22.1,0.4)],T)            # kitchen | bed1
wall([(17.0,0.4),(19.9,0.4)],T)             # dining cap
wall([(19.9,0.4),(22.1,0.4)],0.0)           # open kitchen | living
wall([(22.1,0.4),(25.4,0.4)],T)             # bed1 | living
wall([(17.0,-2.0),(19.9,-2.0)],T)           # dining top cap
wall([(23.8,0.4),(23.8,7.35)],T)            # living/store | bath/hall
wall([(23.8,3.1),(26.5,3.1)],T)             # bath | hall
wall([(19.4,5.5),(23.8,5.5)],T)             # living | store
wall([(22.0,5.5),(22.0,7.35)],T)            # store | unused
wall([(23.8,7.35),(26.6,7.35)],T)           # cap hall top vs stair3 top edge
lab(18.8,-4.0,'kitchen',0)
lab(21.0,-1.8,'dining',0)
lab(21.8,3.0,'living',0)
lab(23.8,-1.8,'bedroom',0)
lab(23.8,-6.2,'bedroom',0)
lab(24.6,1.7,'bathroom',0)
lab(25.1,5.3,'corridor',0)
lab(21.0,6.4,'storeroom',0)
door(26.5,6.0,1.0,'entrance')
door(23.8,4.3,0.8)                          # hall | living
door(24.6,3.1,0.8)                          # hall | bath
door(21.0,5.5,0.8)                          # living | store
door(23.0,0.4,0.8)                          # living | bed1
door(24.0,-4.0,0.8)                         # bed1 | bed2
door(19.9,-3.0,0.8)                         # dining | kitchen

# ================= PUBLIC CORRIDOR =================
wall([(24.2,22.0),(24.2,25.0)],B)
wall([(24.2,22.0),(25.5,22.0)],B)
wall([(24.2,25.0),(25.35,25.0)],B)
wall([(25.35,25.0),(25.35,29.6)],B)
wall([(25.35,29.6),(26.55,29.6)],B)
lab(25.9,27.0,'corridor')
door(24.2,23.5,1.0,'entrance')
door(25.35,27.5,1.0,'entrance')

# ================= UNIT 1 (middle bar, 91) =================
wall([(16.8,25.0),(25.35,25.0)],B)          # demising unit1|unit2 (+corridor step)
wall([(16.8,13.0),(25.9,13.0)],T)
wall([(23.0,9.6),(23.0,13.0)],T)
wall([(25.4,9.6),(25.4,13.0)],T)            # cap store2 right vs stair3 tail
wall([(22.0,13.0),(22.0,18.6)],T)
wall([(22.0,15.5),(25.9,15.5)],T)
wall([(16.8,18.6),(25.9,18.6)],T)
wall([(22.5,18.6),(22.5,25.0)],T)
wall([(22.5,21.0),(24.2,21.0)],T)
wall([(24.2,18.6),(24.2,22.0)],T)
wall([(19.0,23.6),(22.5,23.6)],T)          # cap living (unused above)
lab(19.5,15.8,'bedroom',1)
lab(23.9,17.0,'kitchen',1)
lab(23.9,14.2,'dining',1)
lab(21.0,21.0,'living',1)
lab(23.3,19.8,'bathroom',1)
lab(23.3,23.0,'corridor',1)
lab(24.8,20.0,'storeroom',1)
lab(21.2,11.5,'bedroom',1)
lab(24.4,11.5,'storeroom',1)
door(22.5,21.5,0.8)
door(23.3,21.0,0.8)
door(24.2,21.5,0.8)
door(24.0,18.6,0.8)
door(20.5,18.6,0.8)
door(22.0,17.0,0.8)
door(24.0,15.5,0.8)
door(22.5,13.0,0.8)
door(20.5,13.0,0.8)
door(23.0,11.5,0.8)

# ================= UNIT 2 (upper bar, 87) =================
wall([(16.8,36.5),(25.9,36.5)],T)           # top cap (gable unused)
wall([(22.5,25.0),(22.5,29.6)],T)
wall([(20.0,25.0),(20.0,29.6)],T)
wall([(16.8,29.6),(25.7,29.6)],T)
wall([(16.8,33.0),(22.5,33.0)],T)
wall([(22.5,34.4),(25.9,34.4)],T)
wall([(22.5,29.6),(22.5,36.5)],T)
lab(23.9,27.3,'corridor',2)
lab(18.6,27.3,'bathroom',2)
lab(21.2,27.3,'storeroom',2)
lab(19.9,31.3,'bedroom',2)
lab(24.1,31.5,'living',2)
lab(19.9,34.7,'bedroom',2)
lab(24.1,35.5,'kitchen',2)
door(22.5,27.3,0.8)
door(20.0,27.3,0.8)
door(23.9,29.6,0.8)
door(19.9,29.6,0.8)
door(22.5,31.3,0.8)
door(19.9,33.0,0.8)
door(24.1,34.4,0.8)
door(22.5,35.5,0.8)

design={'walls':W,'labels':L,'doors':D}
json.dump(design, open('/home/agent/work/design_ts.json','w'))
print('walls',len(W),'labels',len(L),'doors',len(D))
