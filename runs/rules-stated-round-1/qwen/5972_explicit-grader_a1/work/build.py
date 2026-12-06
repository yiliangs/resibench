import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString
from shapely.ops import unary_union, linemerge
from shapely import affinity

data = json.loads(open('/home/agent/work/input.json').read())
phi = math.radians(7.9)
c, s = math.cos(phi), math.sin(phi)
R = np.array([[c, s], [-s, c]])
def to_local(p): return (R @ np.array(p).T).T
def to_global(p): return (R.T @ np.array(p).T).T
OL = Polygon(to_local(data['outline']))
CORES = [Polygon(to_local(k['polygon'])) for k in data['cores']]
COREU = unary_union(CORES)
FREE = OL.difference(COREU)
BAND = OL.difference(OL.buffer(-0.3))
FAC = 0.3

b1 = 17.60; b2 = 37.50; L1u0 = 6.70
units_u = {4:(-2.40,7.402),0:(10.206,b1),3:(b1,27.075),2:(29.859,b2),1:(b2,46.764),5:(49.531,59.40)}
def unit_poly(ui):
    u0,u1 = units_u[ui]
    sl = FREE.intersection(box(-100,u0,100,u1))
    if ui==4: sl = sl.difference(box(-100,L1u0,18.494,7.402))
    return sl
UP = {ui: unit_poly(ui) for ui in units_u}
lobbies = {1: box(10.85,L1u0,18.494,10.206),
           2: box(10.6,27.075,17.406,29.859),
           3: box(9.4,46.764,16.221,49.531)}
lobbies = {k:v.intersection(FREE) for k,v in lobbies.items()}
LOBU = unary_union(list(lobbies.values()))

ROOMS = {}
def R_(ui, typ, v0,u0,v1,u1, open_to=None):
    ROOMS.setdefault(ui, []).append([typ,(v0,u0,v1,u1),open_to])

# UNIT 0 (3.5,81) entrance u=10.206
u0=10.206; L=7.394
R_(0,'kitchen', 9.87,u0,      13.5,u0+2.0,'living')
R_(0,'corridor',13.5,u0,      16.5,u0+2.0)
R_(0,'living',  9.87,u0+2.0,  16.5,u0+L)
R_(0,'bedroom', 16.5,u0,      22.45,u0+3.0)
R_(0,'bedroom', 16.5,u0+3.0,  22.45,u0+5.6)
R_(0,'bathroom',16.5,u0+5.6,  22.45,u0+L)
# UNIT 2 (3.5,81) entrance u=29.859
u0=29.859; L=7.641
R_(2,'kitchen', 8.80,u0,      13.0,u0+2.0,'living')
R_(2,'corridor',13.0,u0,      16.0,u0+2.0)
R_(2,'living',  8.80,u0+2.0,  16.0,u0+L)
R_(2,'bedroom', 16.0,u0,      21.25,u0+3.0)
R_(2,'bedroom', 16.0,u0+3.0,  21.25,u0+5.6)
R_(2,'bathroom',16.0,u0+5.6,  21.25,u0+L)
# UNIT 5 (4.5,101) entrance u=49.531
u0=49.531; L=9.869
R_(5,'kitchen', 7.57,u0,      12.0,u0+2.2,'living')
R_(5,'corridor',12.0,u0,      15.0,u0+2.2)
R_(5,'living',  7.57,u0+2.2,  15.0,u0+6.0)
R_(5,'dining',  7.57,u0+6.0,  15.0,u0+L,'living')
R_(5,'bathroom',15.0,u0,      20.12,u0+0.8)
R_(5,'bedroom', 15.0,u0+0.8,  20.12,u0+3.1)
R_(5,'bedroom', 15.0,u0+3.1,  20.12,u0+5.4)
R_(5,'bathroom',15.0,u0+5.4,  20.12,u0+7.0)
R_(5,'bedroom', 15.0,u0+7.0,  20.12,u0+L)
# UNIT 3 (4.5,107) entrance u=27.075 (north)
u0=17.60; L=9.475; ue=u0+L
R_(3,'kitchen', 9.744,ue-2.2, 14.0,ue,'living')
R_(3,'corridor',14.0,ue-2.2,  16.8,ue)
R_(3,'living',  9.744,u0+2.0, 16.8,ue-2.2)
R_(3,'dining',  9.744,u0,     16.8,u0+2.0,'living')
R_(3,'bedroom', 16.8,u0,      22.45,u0+2.6)
R_(3,'bedroom', 16.8,u0+2.6,  22.45,u0+5.2)
R_(3,'bedroom', 16.8,u0+5.2,  22.45,u0+7.4)
R_(3,'bathroom',16.8,u0+7.4,  22.45,u0+8.8)
R_(3,'bathroom',16.8,u0+8.8,  22.45,ue)
# UNIT 1 (4.5,100) entrance u=46.764 (north)
u0=37.50; L=9.264; ue=u0+L
R_(1,'kitchen', 8.57,ue-2.2,  13.6,ue,'living')
R_(1,'corridor',13.6,ue-2.2,  16.0,ue)
R_(1,'living',  8.57,u0+2.0,  16.0,ue-2.2)
R_(1,'dining',  8.57,u0,      16.0,u0+2.0,'living')
R_(1,'bedroom', 16.0,u0,      21.25,u0+2.3)
R_(1,'bedroom', 16.0,u0+2.3,  21.25,u0+4.6)
R_(1,'bedroom', 16.0,u0+4.6,  21.25,u0+6.9)
R_(1,'bathroom',16.0,u0+6.9,  21.25,u0+8.4)
R_(1,'bathroom',16.0,u0+8.4,  21.25,ue)
# UNIT 4 (3.5,88) entrance u=6.70 (north), stepped south
R_(4,'living',  11.01,-1.25,  16.0,5.0)
R_(4,'kitchen', 11.01,5.0,    13.5,6.70,'living')
R_(4,'corridor',13.5,5.0,     16.0,6.70)
R_(4,'bedroom', 16.0,-2.40,   23.54,1.60)
R_(4,'bedroom', 16.0,1.60,    23.54,5.0)
R_(4,'bathroom',16.0,5.0,     23.54,7.402)

RP = {}
for ui, rs in ROOMS.items():
    RP[ui]=[]
    for typ,rect,op in rs:
        v0,uu0,v1,uu1=rect
        p=box(v0,uu0,v1,uu1).intersection(UP[ui])
        RP[ui].append([typ,p,op,rect])

def room_net(p): return p.area - p.intersection(BAND).area

def segs(geom):
    out=[]
    if geom.is_empty: return out
    gs = geom.geoms if hasattr(geom,'geoms') else [geom]
    for g in gs:
        if isinstance(g,LineString) and g.length>0.05:
            cs=list(g.coords)
            for i in range(len(cs)-1):
                if math.hypot(cs[i+1][0]-cs[i][0],cs[i+1][1]-cs[i][1])>0.05:
                    out.append((cs[i],cs[i+1]))
    return out

def key(p): return (round(p[0],3),round(p[1],3))
def segkey(a,b):
    ka,kb=key(a),key(b)
    return tuple(sorted([ka,kb]))

def build_walls():
    W={}  # segkey -> [a,b,thick]
    def add(a,b,t):
        k=segkey(a,b)
        if k in W:
            W[k][2]=max(W[k][2],t)
        else:
            W[k]=[a,b,t]
    # internal
    for ui,rs in RP.items():
        for i in range(len(rs)):
            for j in range(i+1,len(rs)):
                ta,pa,oa,_=rs[i]; tb,pb,ob,_=rs[j]
                inter=pa.boundary.intersection(pb.boundary)
                for a,b in segs(inter):
                    # skip facade edges
                    mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
                    if OL.boundary.distance(Point(mid))<0.02: continue
                    t=0.0 if (oa==tb or ob==ta) else 0.10
                    add(a,b,t)
    # boundary of units and lobbies
    polys=[(UP[ui],('unit',ui)) for ui in UP]+[(lobbies[k],('lob',k)) for k in lobbies]
    for poly,tag in polys:
        bnd=poly.boundary.difference(OL.boundary.buffer(0.02))
        for a,b in segs(bnd):
            mid=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if tag[0]=='lob' and COREU.distance(mid)<0.05:
                continue  # lobby opens to staircase core, no wall
            t=0.15
            if tag[0]=='unit':
                for uj in UP:
                    if uj!=tag[1] and UP[uj].distance(mid)<0.05:
                        t=0.20; break
            add(a,b,t)
    return W

DOORS_LOCAL = [
 # unit0
 (15.0,10.206,1.0,'entrance'),(15.0,12.206,0.9,'room'),
 (16.5,12.706,0.9,'room'),(16.5,14.506,0.9,'room'),(16.5,16.706,0.9,'room'),
 # unit2
 (14.5,29.859,1.0,'entrance'),(14.5,31.859,0.9,'room'),
 (16.0,32.359,0.9,'room'),(16.0,34.159,0.9,'room'),(16.0,36.5,0.9,'room'),
 # unit5
 (13.5,49.531,1.0,'entrance'),(13.5,51.731,0.9,'room'),
 (15.0,49.93,0.8,'room'),(15.0,52.18,0.9,'room'),(15.0,53.78,0.9,'room'),
 (15.0,56.03,0.9,'room'),(15.0,57.93,0.9,'room'),
 # unit3
 (15.4,27.075,1.0,'entrance'),(15.4,24.875,0.9,'room'),
 (16.8,26.6,0.8,'room'),(16.8,25.7,0.9,'room'),(16.8,23.5,0.9,'room'),
 (16.8,21.5,0.9,'room'),(16.8,18.6,0.9,'room'),
 # unit1
 (14.8,46.764,1.0,'entrance'),(14.8,44.564,0.9,'room'),
 (16.0,46.33,0.8,'room'),(16.0,45.2,0.9,'room'),(16.0,43.25,0.9,'room'),
 (16.0,40.95,0.9,'room'),(16.0,38.5,0.9,'room'),
 # unit4
 (14.75,6.7,1.0,'entrance'),(14.75,5.0,0.9,'room'),
 (16.0,0.0,0.9,'room'),(16.0,3.3,0.9,'room'),(16.0,5.85,0.9,'room'),
]

def label_pt(p):
    rp=p.representative_point()
    return (rp.x,rp.y)

def generate():
    W=build_walls()
    walls=[]; seen=set()
    for a,b,t in W.values():
        ga=to_global([a])[0]; gb=to_global([b])[0]
        p0=[round(ga[0],2),round(ga[1],2)]; p1=[round(gb[0],2),round(gb[1],2)]
        if p0==p1: continue
        if math.hypot(p0[0]-p1[0],p0[1]-p1[1])<0.03: continue
        kk=tuple(sorted([tuple(p0),tuple(p1)]))
        if kk in seen: continue
        seen.add(kk)
        walls.append({"path":[p0,p1],"thickness":round(t,2)})
    labels=[]
    for ui,rs in RP.items():
        for typ,p,op,rect in rs:
            x,y=label_pt(p); g=to_global([[x,y]])[0]
            labels.append({"at":[round(g[0],2),round(g[1],2)],"type":typ,"unit":ui})
    for k,p in lobbies.items():
        x,y=label_pt(p); g=to_global([[x,y]])[0]
        labels.append({"at":[round(g[0],2),round(g[1],2)],"type":"corridor"})
    doors=[]
    for v,u,w,kind in DOORS_LOCAL:
        g=to_global([[v,u]])[0]
        doors.append({"at":[round(g[0],2),round(g[1],2)],"width":w,"kind":kind})
    return {"facade":FAC,"walls":walls,"labels":labels,"doors":doors}

def selfcheck():
    W=build_walls()
    wb=[LineString([a,b]).buffer(t/2,cap_style=2) for a,b,t in W.values() if t>0]
    wu=unary_union(wb) if wb else Polygon()
    tgt={0:81,1:100,2:81,3:107,4:88,5:101}
    for ui in sorted(RP):
        tot=0
        for typ,p,op,rect in RP[ui]:
            a=p.area-p.intersection(BAND).area-p.intersection(wu).area
            tot+=a
        print(f'unit {ui} tgt {tgt[ui]} net(walls) {tot:.2f} dev {100*(tot-tgt[ui])/tgt[ui]:+.1f}%')
    lob=sum(p.area-p.intersection(BAND).area-p.intersection(wu).area for p in lobbies.values())
    print('lobby clear', round(lob,2), 'limit', round(0.087*751.28,2))

if __name__=='__main__':
    import sys
    selfcheck()
    if 'write' in sys.argv:
        out=generate()
        json.dump(out,open('/home/agent/work/layout.json','w'))
        print('wrote layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
