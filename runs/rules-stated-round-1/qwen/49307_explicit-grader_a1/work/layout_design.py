import json, math
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from build import build, emit, OUT, CORES, FACADE, to_orig
from render import Canvas

ROOMS = []
DOORS = []
GWALLS = []
OPEN_EDGES = [((0.95,6.5),(5.5,6.5)), ((0.95,36.5),(5.5,36.5))]  # kitchen open to living

def add(u0,v0,u1,v1,typ,unit): ROOMS.append((u0,v0,u1,v1,typ,unit))
def door(u,v,w,k): DOORS.append({'at':[u,v],'width':w,'kind':k})
def gw(path,t): GWALLS.append((path,t))

def internal_walls(t=0.25):
    from shapely.ops import unary_union, linemerge
    from shapely.geometry import MultiLineString
    walls=[]
    units=sorted(set(r[5] for r in ROOMS))
    for unit in units:
        rs=[r for r in ROOMS if r[5]==unit]
        rects=[box(*r[:4]) for r in rs]
        region=unary_union(rects)
        bnds=unary_union([r.boundary for r in rects])
        internal=bnds.difference(region.boundary)
        corr=[r for r in rs if r[4]=='corridor']
        for i in range(len(corr)):
            for j in range(i+1,len(corr)):
                shared=box(*corr[i][:4]).boundary.intersection(box(*corr[j][:4]).boundary)
                if not shared.is_empty:
                    internal=internal.difference(shared)
        for oe in OPEN_EDGES:
            internal=internal.difference(LineString(oe))
        if internal.is_empty: continue
        ml = internal if internal.geom_type=='MultiLineString' else MultiLineString([internal])
        merged=linemerge(ml)
        geoms = merged.geoms if merged.geom_type=='MultiLineString' else [merged]
        for g in geoms:
            if g.length<0.05: continue
            coords=[[round(x,2),round(y,2)] for x,y in g.coords]
            walls.append((coords,t))
    return walls

def all_walls():
    return GWALLS + internal_walls() + [([list(a),list(b)],0) for a,b in OPEN_EDGES]
def labels():
    labs=[]
    units=sorted(set(r[5] for r in ROOMS))
    for r in ROOMS:
        if r[4]=='corridor': continue
        labs.append({'at':[(r[0]+r[2])/2,(r[1]+r[3])/2],'type':r[4],'unit':r[5]})
    for unit in units:
        corr=[r for r in ROOMS if r[5]==unit and r[4]=='corridor']
        if corr:
            u=unary_union([box(*r[:4]) for r in corr])
            c=u.representative_point()
            labs.append({'at':[c.x,c.y],'type':'corridor','unit':unit})
    return labs

# ---------------- GLOBAL ----------------
gw([[0.31,11.05],[7.79,11.05]],0.20)
gw([[7.79,11.05],[13.05,11.05]],0.15)   # corridor0/core0
gw([[6.50,9.20],[13.05,9.20]],0.15)     # unit0/corridor0 bottom
gw([[6.50,9.20],[6.50,11.05]],0.15)     # unit0/corridor0 left
gw([[7.79,11.05],[7.79,13.64]],0.15)    # core0 left
gw([[7.79,13.64],[13.20,13.64]],0.15)   # core0 top
gw([[0.31,20.90],[12.05,20.90]],0.20)   # unit2/unit3
gw([[7.81,28.14],[13.21,28.14]],0.15)   # core1 bottom
gw([[7.79,28.14],[7.79,30.76]],0.15)    # core1 left
gw([[0.31,30.76],[7.81,30.76]],0.20)
gw([[7.81,30.76],[13.21,30.76]],0.15)   # corridor1/core1
gw([[6.50,32.60],[13.21,32.60]],0.15)   # unit1/corridor1 top
gw([[6.50,30.76],[6.50,32.60]],0.15)    # unit1/corridor1 left
# corridor labels handled separately
CORRIDORS = [([9.5,10.1],'corridor0'),([9.5,31.7],'corridor1')]
# patch walls closing facade-jog gaps
for vv in [15.0,26.81]:
    gw([[0.30,vv],[0.95,vv]],0.12)
for vv in [16.94,24.87]:
    gw([[0.30,vv],[0.40,vv]],0.12)
for vv in [4.9,37.1,16.94,24.87]:
    gw([[12.0,vv],[13.10,vv]],0.12)
gw([[0.95,5.50],[0.95,6.50]],0.12)    # square unit0 left jog
gw([[0.95,35.50],[0.95,36.50]],0.12)  # square unit1 left jog
gw([[0.30,6.50],[0.95,6.50]],0.12)
gw([[0.30,36.50],[0.95,36.50]],0.12)

# ---------------- UNIT 0 (bottom 4.5) ----------------
add(0.31,0.82,5.50,6.50,'living',0)
add(0.95,6.50,5.50,8.00,'kitchen',0)
add(0.92,8.00,5.50,9.60,'bathroom',0)
add(0.92,9.60,5.50,10.40,'bathroom',0)
add(0.92,10.40,5.50,11.05,'storeroom',0)
add(5.50,5.50,8.50,9.20,'corridor',0)
add(5.50,9.20,6.50,11.05,'corridor',0)
add(5.50,4.90,13.05,5.50,'corridor',0)
add(5.50,0.82,9.00,4.90,'bedroom',0)
add(9.00,0.82,13.05,4.90,'bedroom',0)
add(8.50,5.50,13.05,9.20,'bedroom',0)
door(7.00,9.20,1.00,'entrance')
door(5.50,5.70,0.90,'room')   # living-hall
door(7.00,4.90,0.90,'room')   # bedA-hall
door(11.00,4.90,0.90,'room')  # bedB-hall
door(5.50,7.00,0.90,'room')   # kitchen-hall
door(5.50,8.80,0.90,'room')   # bath1-hall
door(5.50,10.00,0.75,'room')  # bath2-hall
door(3.00,10.40,0.90,'room')  # storage-bath2
door(10.00,5.50,0.90,'room')  # bedC-hall (on branch)
door(10.00,11.04,1.00,'room') # corridor0 -> core0

# ---------------- UNIT 1 (top 4.5) ----------------
add(0.31,36.50,5.50,40.00,'living',1)
add(0.31,40.00,5.50,41.56,'storeroom',1)
door(2.00,40.00,0.90,'room')   # living-storage2
add(0.95,34.00,5.50,36.50,'kitchen',1)
add(0.92,32.40,5.50,34.00,'bathroom',1)
add(0.92,31.60,5.50,32.40,'bathroom',1)
add(0.92,30.76,5.50,31.60,'storeroom',1)
add(5.50,32.60,8.50,36.50,'corridor',1)
add(5.50,30.76,6.50,32.60,'corridor',1)
add(5.50,36.50,13.06,37.10,'corridor',1)
add(5.50,37.10,9.00,41.50,'bedroom',1)
add(9.00,37.10,13.06,41.50,'bedroom',1)
add(8.50,32.60,13.06,36.50,'bedroom',1)
door(7.00,32.60,1.00,'entrance')
door(5.50,36.80,0.90,'room')  # living-hall
door(7.00,37.10,0.90,'room')  # bedA-hall
door(11.00,37.10,0.90,'room') # bedB-hall
door(5.50,35.00,0.90,'room')  # kitchen-hall
door(5.50,33.20,0.90,'room')  # bath1-hall
door(5.50,32.00,0.75,'room')  # bath2-hall
door(3.00,31.60,0.90,'room')  # storage-bath2
door(10.00,36.50,0.90,'room') # bedC-hall (on branch)
door(10.00,30.76,1.00,'room') # corridor1 -> core1

# ---------------- UNIT 2 (middle-lower 3.5) ----------------
add(0.31,11.05,5.00,15.00,'living',2)
add(5.00,11.05,7.79,15.00,'corridor',2)
add(5.00,15.00,7.79,16.94,'corridor',2)
add(3.50,15.00,5.00,16.94,'bathroom',2)   # WC public
add(0.31,15.00,3.50,16.94,'storeroom',2)
add(7.79,13.64,13.05,16.94,'bedroom',2)   # bedA
add(0.31,16.94,6.50,20.90,'bedroom',2)   # bedB
add(6.50,16.94,9.50,20.90,'kitchen',2)
add(9.50,16.94,12.04,20.90,'bathroom',2)  # main bath via bedA
door(7.79,12.30,1.00,'entrance')
door(5.00,13.00,0.90,'room')   # living-hall
door(5.00,16.00,0.90,'room')   # WC-hall
door(2.00,15.00,0.90,'room')   # storage-living
door(7.79,14.30,0.90,'room')   # bedA-hall
door(5.70,16.94,0.90,'room')   # bedB-hall
door(7.00,16.94,0.90,'room')   # kitchen-hall
door(10.50,16.94,0.90,'room')  # bath-bedA

# ---------------- UNIT 3 (middle-upper 3.5) ----------------
add(0.31,26.81,5.00,30.76,'living',3)
add(5.00,26.81,7.79,30.76,'corridor',3)
add(5.00,24.87,7.79,26.81,'corridor',3)
add(3.50,24.87,5.00,26.81,'bathroom',3)
add(0.31,24.87,3.50,26.81,'storeroom',3)
add(7.79,24.87,13.06,28.14,'bedroom',3)
add(0.31,20.91,6.50,24.87,'bedroom',3)
add(6.50,20.91,9.50,24.87,'kitchen',3)
add(9.50,20.91,12.04,24.87,'bathroom',3)
door(7.79,29.40,1.00,'entrance')
door(5.00,28.80,0.90,'room')   # living-hall
door(5.00,25.80,0.90,'room')   # WC-hall
door(2.00,26.81,0.90,'room')   # storage-living
door(7.79,27.50,0.90,'room')   # bedA-hall
door(5.70,24.87,0.90,'room')   # bedB-hall
door(7.00,24.87,0.90,'room')   # kitchen-hall
door(10.50,24.87,0.90,'room')  # bath-bedA

def full_labels():
    labs=labels()
    for at,_ in CORRIDORS:
        labs.append({'at':at,'type':'corridor'})
    return labs

def render_layout(path='layout.png'):
    walls=all_walls()
    S=30; M=30
    xs=[p[0] for p in OUT.exterior.coords]; ys=[p[1] for p in OUT.exterior.coords]
    W=int(max(xs)*S)+2*M; H=int(max(ys)*S)+2*M
    X=lambda x:M+x*S; Y=lambda y:H-M-y*S
    cv=Canvas(W,H)
    cv.fill_poly([(X(x),Y(y)) for x,y in OUT.exterior.coords],(250,250,240))
    cols={0:(205,228,250),1:(250,224,205),2:(214,242,214),3:(242,214,242)}
    for u0,v0,u1,v1,typ,unit in ROOMS:
        cv.fill_poly([(X(u0),Y(v0)),(X(u1),Y(v0)),(X(u1),Y(v1)),(X(u0),Y(v1))],cols[unit])
    for at,_ in CORRIDORS:
        cv.rect(X(6.5),Y(11.05),X(13.05),Y(9.2),(255,255,200))
        cv.rect(X(6.5),Y(32.6),X(13.21),Y(30.76),(255,255,200))
    for c in CORES:
        cv.fill_poly([(X(x),Y(y)) for x,y in c.exterior.coords],(255,200,200))
    for p,t in walls:
        if t>0:
            for i in range(len(p)-1):
                cv.line((X(p[i][0]),Y(p[i][1])),(X(p[i+1][0]),Y(p[i+1][1])),(0,0,0),max(1,int(t*S)))
    for dr in DOORS:
        u,v=dr['at']; cv.rect(X(u)-4,Y(v)-4,X(u)+4,Y(v)+4,(255,140,0))
    for u0,v0,u1,v1,typ,unit in ROOMS:
        cv.text(int(X((u0+u1)/2))-10,int(Y((v0+v1)/2))-3,typ[:3]+str(unit),(0,0,0),1)
    for gx in range(0,15):
        cv.line((X(gx),Y(0)),(X(gx),Y(42)),(210,210,210),1)
        if gx%5==0: cv.text(int(X(gx))+2,int(Y(42))+4,str(gx),(0,0,200),2)
    for gy in range(0,43):
        cv.line((X(0),Y(gy)),(X(14.2),Y(gy)),(210,210,210),1)
        if gy%5==0: cv.text(2,int(Y(gy))-5,str(gy),(0,0,200),2)
    cv.png(path)

if __name__=='__main__':
    assigned,cells=build(all_walls(),full_labels(),DOORS)
    render_layout()
    emit(all_walls(),full_labels(),DOORS)
    print('rooms',len(ROOMS),'doors',len(DOORS))
