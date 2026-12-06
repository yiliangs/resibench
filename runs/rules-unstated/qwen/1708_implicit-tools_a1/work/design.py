import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union
from geom import OUT, CORES, uv, xy, DATA

FACADE = 0.30
walls_uv = []; labels_uv = []; doors_uv = []
def W(path, t): walls_uv.append((path, t))
def L(u, v, typ, unit=None): labels_uv.append((u, v, typ, unit))
def D(u, v, w, kind): doors_uv.append((u, v, w, kind))

V10 = 18.80    # middle(unit0) / north(unit1)
V21 = 5.30     # unit0 SW top
CU0, CU1 = 7.55, 9.00
CV0, CV1 = 4.90, 13.50
BV0, BV1 = 9.44, 13.50
SU0, SU1 = 10.76, 12.03
STAIR_W = 10.76
U2W = 9.00
V2N = 9.44
DEM=0.25; INT=0.10; OPEN=0.0
WE=2.00; EE=16.60; SS=-1.00; NN=27.50

# ---- public corridor ----
W([(CU0,CV0),(CU0,CV1)],DEM)
W([(CU1,CV0),(CU1,BV0)],DEM)
W([(CU0,CV0),(CU1,CV0)],DEM)
W([(CU1,BV0),(STAIR_W,BV0)],DEM)
W([(CU0,BV1),(STAIR_W,BV1)],DEM)
W([(STAIR_W,V2N),(STAIR_W,15.21)],DEM)     # stair west face
W([(STAIR_W,V2N),(EE,V2N)],DEM)            # stair south face
W([(STAIR_W,15.21),(SU1,15.21)],DEM)       # stair north face (west part)
W([(SU0,15.21),(SU0,V10)],DEM)             # unit0 hall / unit1 entry
W([(SU1,15.21),(SU1,V10)],DEM)             # stub east
W([(U2W,SS),(U2W,V2N)],DEM)                # unit2 west face
W([(WE,V10),(SU0,V10)],DEM)
W([(SU0,V10),(SU1,V10)],INT)
W([(SU1,V10),(EE,V10)],INT)
W([(WE,V21),(CU0,V21)],INT)                # unit0 SW top

# ---- east-of-stair public storeroom ----
W([(SU1,11.85),(SU1,15.21)],DEM)           # stair east face
W([(SU1,11.85),(EE,11.85)],DEM)            # stair horizontal leg north face
W([(SU1,15.21),(EE,15.21)],DEM)            # storeroom north / NE bedroom south

# ---- unit0 (middle wrap) ----
W([(6.60,V21),(6.60,V10)],INT)             # internal corridor / bedrooms east face
W([(WE,8.70),(6.60,8.70)],INT)
W([(WE,12.50),(6.60,12.50)],INT)
W([(WE,16.30),(6.60,16.30)],INT)
W([(6.60,SS),(6.60,1.60)],INT)             # WC west
W([(6.60,1.60),(6.60,V21)],INT)            # kitchen west (closed)
W([(6.60,1.60),(U2W,1.60)],INT)            # WC north
W([(9.40,13.50),(9.40,15.21)],INT)         # hall storeroom west
W([(CU0,15.21),(STAIR_W,15.21)],INT)
W([(9.00,15.21),(9.00,V10)],INT)
W([(STAIR_W,15.21),(STAIR_W,V10)],INT)

# ---- unit1 (north) ----
W([(6.80,V10),(6.80,NN)],INT)
W([(WE,23.00),(6.80,23.00)],INT)           # west bed divider
W([(6.80,21.50),(10.40,21.50)],INT)        # middle bath south
W([(6.80,23.00),(10.40,23.00)],INT)        # bed3 south
W([(10.40,V10),(10.40,20.60)],INT)         # hall west
W([(10.40,20.60),(10.40,NN)],INT)          # living west
W([(12.00,V10),(12.00,20.60)],INT)         # hall east / kitchen west
W([(10.40,20.60),(12.00,20.60)],INT)       # hall north
W([(12.00,20.60),(EE,20.60)],INT)          # kitchen north
W([(13.90,15.21),(13.90,V10)],INT)         # NE bath / store divider

# ---- unit2 (SE) ----
W([(U2W,3.20),(EE,3.20)],INT)              # living north
W([(10.76,3.20),(10.76,V2N)],INT)          # hall east / kitchen west
W([(12.40,3.20),(12.40,V2N)],INT)          # kitchen east / bedroom west
W([(U2W,6.60),(STAIR_W,6.60)],INT)         # bath south

# ---- shaft boxes ----
def shaft_box(c, pad=0.06, t=0.10):
    p=c['polygon']; coords=p if isinstance(p,list) else p['exterior']
    uvs=[uv(x,y) for x,y in coords]; us=[a for a,b in uvs]; vs=[b for a,b in uvs]
    u0,u1,v0,v1=min(us)-pad,max(us)+pad,min(vs)-pad,max(vs)+pad
    W([(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)],t)
for c in DATA['cores']:
    if c['type']=='shaft': shaft_box(c)

# ---- labels ----
L(8.4,9.0,'corridor'); L(11.4,16.8,'corridor',1)
L(13.9,13.5,'storeroom')   # public store off stair
# unit0
L(4.8,2.4,'living',0); L(7.8,3.4,'kitchen',0); L(7.8,0.6,'bathroom',0)
L(4.8,7.0,'bedroom',0); L(4.8,10.6,'bedroom',0); L(4.8,14.4,'bedroom',0)
L(4.8,17.4,'bathroom',0); L(7.2,9.0,'corridor',0)
L(10.0,14.3,'storeroom',0); L(9.9,16.6,'storeroom',0)
# unit1
L(11.2,19.6,'corridor',1); L(13.9,19.6,'kitchen',1); L(13.0,23.6,'living',1)
L(5.0,20.8,'bedroom',1); L(5.0,24.8,'bedroom',1); L(8.6,24.8,'bedroom',1)
L(8.6,22.7,'bathroom',1); L(8.6,19.6,'corridor',1)
L(12.9,16.8,'bathroom',1); L(14.8,16.8,'storeroom',1)
# unit2
L(12.3,1.4,'living',2); L(11.6,6.0,'kitchen',2); L(9.9,5.5,'corridor',2)
L(14.0,6.0,'bedroom',2); L(9.9,8.0,'bathroom',2)

# ---- doors ----
D(9.00,5.50,1.00,'entrance')    # unit2
D(10.76,14.30,1.00,'entrance')  # unit0 from stair
D(11.40,V10,0.90,'room')        # unit1 entry -> hall
D(10.76,11.50,1.00,'entrance')  # stair from branch
D(11.40,15.21,1.00,'entrance')  # stair from stub
D(12.03,13.50,0.90,'room')      # stair -> public store
# unit0
D(6.60,7.00,0.80,'room'); D(6.60,10.60,0.80,'room'); D(6.60,14.40,0.80,'room')
D(5.00,16.30,0.80,'room'); D(7.20,V21,0.90,'room'); D(7.80,1.60,0.80,'room')
D(6.60,3.40,0.80,'room'); D(9.40,14.30,0.80,'room'); D(9.00,16.60,0.80,'room')
# unit1
D(6.80,20.80,0.80,'room'); D(6.80,24.80,0.80,'room'); D(8.60,23.00,0.80,'room')
D(8.60,21.50,0.80,'room'); D(10.40,19.60,0.90,'room'); D(11.20,20.60,0.90,'room')
D(13.90,20.60,0.90,'room'); D(12.80,V10,0.80,'room'); D(13.90,16.80,0.80,'room')
# unit2
D(9.90,3.20,0.90,'room'); D(11.60,3.20,0.90,'room'); D(12.40,6.00,0.80,'room')
D(9.90,6.60,0.80,'room')

def to_xy_path(path): return [xy(u,v) for u,v in path]
def build():
    walls=[{'path':[[round(x,2),round(y,2)] for x,y in to_xy_path(p)],'thickness':t} for p,t in walls_uv]
    labels=[]
    for u,v,typ,unit in labels_uv:
        x,y=xy(u,v); d={'at':[round(x,2),round(y,2)],'type':typ}
        if unit is not None: d['unit']=unit
        labels.append(d)
    doors=[{'at':[round(xy(u,v)[0],2),round(xy(u,v)[1],2)],'width':w,'kind':k} for u,v,w,k in doors_uv]
    return {'facade':FACADE,'walls':walls,'labels':labels,'doors':doors}

def evaluate(model):
    facade_band=OUT.difference(OUT.buffer(-FACADE))
    wpolys=[LineString(w['path']).buffer(w['thickness']/2.0,cap_style=2,join_style=2) for w in model['walls']]
    wall_union=unary_union(wpolys); core_union=unary_union(CORES)
    free=OUT.difference(facade_band).difference(wall_union).difference(core_union)
    regions=[p for p in polygonize(unary_union([free.boundary])) if p.area>0.05]
    res=[]; used=set()
    for lab in model['labels']:
        pt=Point(lab['at']); hit=None
        for i,r in enumerate(regions):
            if r.covers(pt): hit=i; break
        res.append((lab,hit,regions[hit].area if hit is not None else 0.0))
        if hit is not None: used.add(hit)
    return regions,res,used,free,wall_union

if __name__=='__main__':
    model=build(); regions,res,used,free,wu=evaluate(model)
    print('regions',len(regions),'free',round(free.area,2))
    ua={}; seen={}
    for lab,idx,a in res:
        u=lab.get('unit')
        dup = idx in seen
        seen[idx]=True
        print(f"{lab['type']:10s} u={str(u):4s} {a:6.2f} {'OK' if idx is not None else 'NOREG'} {'DUP' if dup else ''}")
        if u is not None and idx is not None and not dup: ua[u]=ua.get(u,0)+a
    print('NET',{k:round(v,2) for k,v in sorted(ua.items())},'targets {0:98,1:103,2:54}')
    print('unlabeled',sorted([round(r.area,2) for i,r in enumerate(regions) if i not in used],reverse=True))
    json.dump(model,open('/home/agent/work/layout.json','w'))
