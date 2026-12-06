import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split

DATA = json.load(open('/home/agent/work/input.json'))
OUT = DATA['outline']
O = (3.47, 0.0)
dx, dy = 20.46 - 3.47, 3.92
L = math.hypot(dx, dy)
u = (dx / L, dy / L); v = (-u[1], u[0])
def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*u[0]+y*u[1], x*v[0]+y*v[1])
def to_global(p):
    s, t = p
    return (O[0]+s*u[0]+t*v[0], O[1]+s*u[1]+t*v[1])
Pl = Polygon([to_local(p) for p in OUT])
corel = Polygon([to_local(p) for p in DATA['cores'][0]['polygon']['exterior']])
cs0, ct0, cs1, ct1 = corel.bounds
F, TD, TI = 0.30, 0.20, 0.12
tC1 = ct0 - TD/2
tC0 = ct0 - TD - 1.40   # clear corridor width = 1.40 - TD/2 = 1.30
tT  = ct1 + TD/2
sCL = cs0 - TD/2
sCR = cs1 + TD/2

def build(sA=3.60, sB=14.00, sM=8.72, bw0=6.0, bd0=2.2, bw2=6.0, bd2=2.2,
          b1c=8.0, b1hw=2.4, b1d=1.80, tbed=4.00):
    b1a, b1b = b1c - b1hw, b1c + b1hw
    walls, zero = [], []
    def W(path, th=TI):
        (zero if th==0 else walls).append((path,th) if th else path)
    W([(sA,-0.2),(sA,tC1)],TD); W([(sB,-0.2),(sB,tC1)],TD)
    W([(sA,tC0),(sB,tC0)],TD); W([(sA,tC1),(sB,tC1)],TD)
    W([(sCL,tC1),(sCL,tT)],TD); W([(sCR,tC1),(sCR,tT)],TD)
    W([(sCL,tT),(sCR,tT)],TD); W([(sM,tT),(sM,15.8)],TD)
    # unit0
    W([(-0.2,tbed),(sA,tbed)])
    W([(2.20,tbed),(2.20,tC1)],0)
    W([(0.0,tC1),(sA,tC1)])
    W([(sA,tC1),(sA,tT)])
    W([(sA,8.30),(sCL,8.30)])
    W([(sA,tT),(sCL,tT)])
    W([(-0.2,15.55-bd0),(bw0,15.55-bd0)],0.15)
    W([(bw0,15.55-bd0),(bw0,15.8)],0.15)
    # unit2
    W([(sB,tbed),(17.7,tbed)])
    W([(17.44-2.20,tbed),(17.44-2.20,tC1)],0)
    W([(sB,tC1),(17.44,tC1)])
    W([(sB,tC1),(sB,tT)])
    W([(sCR,8.30),(sB,8.30)])
    W([(sCR,tT),(sB,tT)])
    W([(17.44-bw2,15.55-bd2),(17.7,15.55-bd2)],0.15)
    W([(17.44-bw2,15.55-bd2),(17.44-bw2,15.8)],0.15)
    # unit1
    W([(5.70,2.90),(7.80,2.90)]); W([(9.60,2.90),(11.60,2.90)])
    W([(5.70,2.90),(5.70,tC0)]); W([(7.80,2.90),(7.80,tC0)])
    W([(11.60,2.90),(11.60,tC0)])
    W([(7.80,2.90),(9.60,2.90)],0); W([(9.60,2.90),(9.60,tC0)],0)
    W([(b1a,b1d),(b1b,b1d)],0.15)
    W([(b1a,-0.2),(b1a,b1d)],0.15); W([(b1b,-0.2),(b1b,b1d)],0.15)
    labels = [
        ((1.7,2.0),'bedroom',0),((1.1,5.3),'kitchen',0),((2.9,5.3),'corridor',0),
        ((6.5,12.0),'living',0),((5.0,7.3),'storeroom',0),((5.0,9.3),'bathroom',0),
        ((bw0/2,15.55-bd0/2),'balcony',0),
        ((12.8,1.5),'living',1),((10.6,3.9),'kitchen',1),((8.7,3.9),'corridor',1),
        ((6.75,3.9),'bathroom',1),((b1c,(0.45+b1d)/2),'balcony',1),
        ((15.7,2.0),'bedroom',2),((16.3,5.3),'kitchen',2),((14.5,5.3),'corridor',2),
        ((11.0,12.0),'living',2),((12.4,7.3),'storeroom',2),((12.4,9.3),'bathroom',2),
        ((17.44-bw2/2,15.55-bd2/2),'balcony',2),
        ((5.0,5.7),'corridor',None),
    ]
    band = Pl.difference(Pl.buffer(-F))
    wp = [LineString(p).buffer(th/2,cap_style=2,join_style=2) for p,th in walls]
    free = Pl.difference(unary_union([band,corel]+wp))
    pieces = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for zl in zero:
        ls=LineString(zl); new=[]
        for pc in pieces:
            new.extend(list(split(pc,ls).geoms) if pc.intersects(ls) else [pc])
        pieces=new
    pieces=[pc for pc in pieces if pc.area>0.05]
    tot,unlab,used={},{},set()
    for pc in sorted(pieces,key=lambda g:-g.area):
        hit=None
        for i,(pt,ty,un) in enumerate(labels):
            if i not in used and pc.contains(Point(pt)):
                hit=(ty,un); used.add(i); break
        if hit is None: unlab[round(pc.area,2)]=[round(z,2) for z in pc.bounds]
        else: tot[hit]=tot.get(hit,0)+pc.area
    nets={}
    for (ty,un),a in tot.items():
        if un is not None and ty!='balcony': nets[un]=nets.get(un,0)+a
    return dict(nets=nets, tot=tot, unlab=unlab, nused=len(used), nlabels=len(labels),
                npieces=len(pieces), walls=walls, zero=zero, labels=labels,
                sA=sA,sB=sB,sM=sM)

if __name__=='__main__':
    r=build()
    print('pieces',r['npieces'],'used',r['nused'],'/',r['nlabels'],'unlab',r['unlab'])
    for (ty,un),a in sorted(r['tot'].items(),key=lambda kv:(-1 if kv[0][1] is None else kv[0][1],kv[0][0])):
        print(un,ty,round(a,2))
    print('NETS',{k:round(v,2) for k,v in r['nets'].items()},'targets 68/38/69')
