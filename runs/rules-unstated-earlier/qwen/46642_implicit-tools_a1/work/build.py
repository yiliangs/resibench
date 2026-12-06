import json
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, split

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
def core_poly(c):
    p=c['polygon']
    return Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
CORES=[core_poly(c) for c in DATA['cores']]

FACADE=0.4
WALLS=[];LABELS=[];DOORS=[]
def W(p,t):WALLS.append((p,t))
def L(x,y,ty,u=None):LABELS.append((x,y,ty,u))
def D(x,y,w,k):DOORS.append((x,y,w,k))

# ---- global demising / corridor (0.2) ----
W([[9.88,10.05],[9.88,21.64]],0.2)
W([[9.88,15.0],[16.25,15.0]],0.2)
W([[9.88,16.5],[16.25,16.5]],0.2)
W([[16.25,12.96],[16.25,15.0]],0.2)
W([[16.25,16.5],[16.25,21.64]],0.2)
W([[16.25,12.96],[28.9,12.96]],0.2)
W([[22.55,14.46],[28.9,14.46]],0.2)
W([[16.25,21.64],[17.75,21.64]],0.2)
W([[17.75,20.66],[17.75,21.64]],0.2)
W([[17.75,20.76],[19.87,20.76]],0.2)
W([[22.65,14.46],[22.65,20.76]],0.2)

# ---- UNIT 3 west wing ----
W([[1.94,13.0],[1.94,21.64]],0.15)
W([[0.0,13.0],[1.94,13.0]],0.15)
W([[1.94,8.9],[1.94,13.0]],0.12)
W([[6.2,8.9],[6.2,21.64]],0.12)
W([[6.2,16.4],[9.88,16.4]],0.12)
W([[6.2,14.4],[9.88,14.4]],0.12)
W([[1.94,15.0],[6.2,15.0]],0.0)
W([[1.94,11.3],[6.2,11.3]],0.12)
L(1.1,17.0,'balcony',3)
L(4.0,18.0,'living',3)
L(4.0,13.0,'kitchen',3)
L(4.0,10.2,'storeroom',3)
L(1.1,11.0,'bathroom',3)
L(8.0,18.8,'bedroom',3)
L(8.0,12.4,'bedroom',3)
L(8.0,15.4,'corridor',3)
D(9.88,15.4,1.0,'entrance')
D(7.5,16.4,0.85,'room');D(7.5,14.4,0.85,'room');D(6.2,15.6,0.85,'room')
D(4.0,11.3,0.8,'room');D(1.94,12.0,0.8,'room');D(1.94,17.5,0.9,'room')

# ---- UNIT 0 south block + west arm ----
W([[16.23,2.0],[28.9,2.0]],0.15)            # south loggia
W([[9.88,12.0],[14.0,12.0]],0.15)           # west-arm loggia
W([[14.0,10.05],[14.0,15.0]],0.12)          # bed4 | west hall
W([[16.23,6.3],[28.9,6.3]],0.12)
W([[20.0,2.0],[20.0,6.3]],0.12)
W([[23.4,2.0],[23.4,6.3]],0.12)
W([[26.6,2.0],[26.6,6.3]],0.12)
W([[22.5,9.5],[22.5,12.96]],0.12)
W([[16.23,9.5],[22.5,9.5]],0.12)
W([[20.5,9.5],[20.5,12.96]],0.12)
W([[22.5,6.3],[22.5,9.5]],0.0)
L(22.5,1.5,'balcony',0)
L(12.0,11.3,'balcony',0)
L(12.0,13.6,'bedroom',0)
L(18.3,4.4,'bedroom',0)
L(21.7,4.4,'bedroom',0)
L(25.0,4.4,'bedroom',0)
L(27.5,4.4,'bathroom',0)
L(25.5,9.6,'living',0)
L(19.5,7.9,'kitchen',0)
L(18.5,11.2,'corridor',0)
L(21.5,11.2,'bathroom',0)
D(17.0,12.96,1.0,'entrance')
D(22.5,11.0,0.9,'room');D(18.5,9.5,0.85,'room')
D(18.3,6.3,0.85,'room');D(21.7,6.3,0.85,'room');D(25.0,6.3,0.85,'room');D(27.5,6.3,0.8,'room')
D(14.0,13.6,0.85,'room');D(25.0,2.0,0.9,'room');D(12.0,12.0,0.9,'room')

# ---- UNIT 1 east wing + east-of-stair ----
W([[33.89,14.06],[33.89,26.15]],0.15)       # east loggia
W([[28.9,20.5],[33.89,20.5]],0.12)
W([[32.1,14.06],[32.1,20.5]],0.12)
W([[28.9,14.06],[28.9,25.06]],0.12)
W([[22.65,19.5],[28.9,19.5]],0.12)
W([[26.0,19.5],[26.0,25.06]],0.12)
W([[25.2,14.46],[25.2,19.5]],0.12)
W([[22.65,17.3],[25.2,17.3]],0.12)
L(35.3,20.0,'balcony',1)
L(31.4,23.0,'living',1)
L(30.5,17.5,'bedroom',1)
L(33.0,17.5,'bedroom',1)
L(24.4,22.0,'bedroom',1)
L(27.4,22.0,'kitchen',1)
L(27.0,17.0,'corridor',1)
L(24.0,15.9,'bathroom',1)
L(24.0,18.4,'storeroom',1)
D(26.5,14.46,1.0,'entrance')
D(28.9,17.5,0.85,'room');D(28.9,22.5,0.9,'room')
D(30.5,20.5,0.85,'room');D(33.0,20.5,0.85,'room')
D(25.6,19.5,0.85,'room');D(27.4,19.5,0.85,'room')
D(25.2,15.9,0.8,'room');D(25.2,18.4,0.8,'room');D(33.89,23.0,0.9,'room')

# ---- UNIT 2 north arm + internal block ----
W([[10.34,31.2],[20.98,31.2]],0.15)         # north loggia
W([[13.6,21.64],[13.6,31.2]],0.12)
W([[9.88,28.0],[13.6,28.0]],0.12)
W([[9.88,25.0],[13.6,25.0]],0.12)
W([[14.8,22.5],[14.8,31.2]],0.12)
W([[14.8,22.5],[19.87,22.5]],0.12)
W([[14.8,27.0],[19.87,27.0]],0.12)
W([[9.88,21.64],[16.25,21.64]],0.12)        # internal block | arm
W([[13.4,16.5],[13.4,21.64]],0.12)
W([[9.88,18.2],[13.4,18.2]],0.12)
W([[9.88,19.9],[13.4,19.9]],0.12)
L(15.0,33.0,'balcony',2)
L(11.9,29.7,'bedroom',2)
L(11.9,26.5,'bedroom',2)
L(11.9,23.3,'bedroom',2)
L(14.2,29.0,'corridor',2)
L(17.2,29.2,'living',2)
L(17.2,24.7,'kitchen',2)
L(11.6,20.7,'bathroom',2)
L(11.6,19.0,'bathroom',2)
L(11.6,17.4,'storeroom',2)
L(14.8,19.0,'corridor',2)
D(17.0,21.64,1.0,'entrance')
D(14.4,21.64,0.85,'room')
D(13.6,29.7,0.85,'room');D(13.6,26.5,0.85,'room');D(13.6,23.3,0.85,'room')
D(14.8,29.2,0.9,'room');D(14.8,24.7,0.85,'room');D(17.0,27.0,0.9,'room')
D(13.4,20.7,0.8,'room');D(13.4,19.0,0.8,'room');D(13.4,17.4,0.8,'room')
D(12.0,31.2,0.9,'room');D(17.0,31.2,0.9,'room')

# ---- public corridor (single connected space) ----
L(17.0,18.0,'corridor')

# ================= verifier =================
def build_regions():
    inner=OUT.buffer(-FACADE,join_style=2,mitre_limit=6)
    solids=list(CORES);zl=[]
    for path,t in WALLS:
        ls=LineString(path)
        if t>0:solids.append(ls.buffer(t/2,cap_style=2,join_style=2,mitre_limit=6))
        else:zl.append(ls)
    free=inner.difference(unary_union(solids))
    geoms=free.geoms if free.geom_type=='MultiPolygon' else [free]
    polys=[]
    for g in geoms:
        if g.area<1e-6:continue
        pieces=[g]
        for line in zl:
            np=[]
            for p in pieces:
                if p.contains(line.interpolate(0.5,normalized=True)) or line.crosses(p):
                    try:
                        r=split(p,line);np.extend([q for q in r.geoms if q.area>1e-6])
                    except Exception:np.append(p)
                else:np.append(p)
            pieces=np
        polys.extend(pieces)
    return polys

def report():
    polys=build_regions();used={};nets={}
    print('--- labelled regions ---')
    for (x,y,ty,u) in LABELS:
        pt=Point(x,y);hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit:print('LABEL MISSED',x,y,ty,u);continue
        i=hit[0];a=polys[i].area
        if i in used:print('DUP REGION',ty,u,'shares with',used[i])
        used[i]=(ty,u)
        print(f'{ty:9s} u={u} area={a:6.2f} at=({x},{y})')
        if u is not None and ty!='balcony':nets[u]=nets.get(u,0)+a
    print('--- unit nets vs target ---')
    for p in DATA['programme']:
        u=p['unit_index'];print(u,round(nets.get(u,0),2),'target',p['net_area'],'diff',round(nets.get(u,0)-p['net_area'],2))
    print('--- unused regions (>0.3) ---');tot=0
    for i,p in enumerate(polys):
        if i not in used and p.area>0.3:
            c=p.representative_point();print(f'unused {p.area:6.2f} near ({c.x:.2f},{c.y:.2f})');tot+=p.area
    print('unused total',round(tot,2),'regions',len(polys))
    return polys

if __name__=='__main__':report()
