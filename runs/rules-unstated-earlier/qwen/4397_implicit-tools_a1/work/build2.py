import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
from geo import ROUT, RCORES, fwd, inv, INPUT

FAC = 0.3
P = dict(south_split=9.2, cs_y=9.96, m1=20.9, m2=29.3, l2=34.51,
         n_split=7.8, u6_liv=49.0, u4_liv=48.6, u1_f=0.45, u2_y=6.5, u2_bath=5.5)

def R(x0,y0,x1,y1): return box(x0,y0,x1,y1)
spaces = []
def add(unit, typ, *rects):
    spaces.append(dict(unit=unit, type=typ, poly=unary_union([R(*r) for r in rects])))

def build(P):
    spaces.clear()
    ss=P['south_split']; cs=P['cs_y']; m1=P['m1']; m2=P['m2']; l2=P['l2']; ns=P['n_split']
    u6l=P['u6_liv']; u4l=P['u4_liv']; u2y=P['u2_y']; u2b=P['u2_bath']
    add(None,'corridor',(4.35,cs,11.63,11.46))
    add(None,'corridor',(0.25,l2,13.06,36.31))
    add(None,'corridor',(ns,36.31,13.06,38.83))
    # U2 (65)
    add(2,'living',(-0.4,2.71,4.5,u2y))
    add(2,'bedroom',(-0.4,u2y,4.5,cs))
    add(2,'bedroom',(4.5,2.71,7.6,u2y))
    add(2,'kitchen',(4.5,u2y,7.6,cs))
    add(2,'bathroom',(7.6,2.71,ss,u2b))
    add(2,'corridor',(7.6,u2b,ss,cs))
    add(2,'storeroom',(-0.4,cs,4.35,11.46))
    # U3 (53)
    add(3,'kitchen',(ss,2.71,11.63,5.3))
    add(3,'bathroom',(ss,5.3,11.63,7.6))
    add(3,'corridor',(ss,7.6,11.63,cs),(11.63,7.6,12.9,11.46))
    add(3,'bedroom',(12.9,7.6,16.4,11.46))
    add(3,'living',(11.63,2.71,16.4,7.6))
    # U0 (101)
    add(0,'bedroom',(-0.4,11.46,4.35,14.16))
    add(0,'bedroom',(11.63,11.46,16.4,14.16))
    add(0,'living',(-0.4,14.16,6.2,m1))
    add(0,'kitchen',(8.2,14.16,16.4,17.4))
    add(0,'bedroom',(10.9,17.4,16.4,m1))
    add(0,'bathroom',(6.2,14.16,8.2,16.8))
    add(0,'storeroom',(6.2,16.8,8.2,18.9))
    add(0,'corridor',(6.2,18.9,10.9,m1),(8.2,16.8,10.9,18.9))
    # U1 (101)
    d=m2-m1; sy0=m1+P['u1_f']*d-0.5; sy1=sy0+1.0; bz=m1+0.22*d
    add(1,'corridor',(0.25,sy0,13.06,sy1))
    add(1,'corridor',(0.25,m2,1.55,l2))
    add(1,'living',(0.25,sy1,5.0,m2))
    add(1,'bedroom',(0.25,m1,5.0,sy0))
    add(1,'bedroom',(8.3,sy1,13.06,m2))
    add(1,'bedroom',(8.3,m1,16.4,sy0))
    add(1,'kitchen',(5.0,sy1,8.3,m2))
    add(1,'bathroom',(5.0,bz,8.3,sy0))
    add(1,'storeroom',(5.0,m1,8.3,bz))
    P['_sy0']=sy0; P['_sy1']=sy1; P['_bz']=bz
    # U5 (53)
    hy=l2-1.6; by=m2+0.5*(l2-m2); sz=m2+0.45*(hy-m2)
    add(5,'corridor',(1.55,hy,6.2,l2))
    add(5,'kitchen',(1.55,m2,4.0,hy))
    add(5,'storeroom',(4.0,m2,6.2,sz))
    add(5,'bathroom',(4.0,sz,6.2,hy))
    add(5,'living',(6.2,by,13.06,l2))
    add(5,'bedroom',(6.2,m2,13.06,by))
    P['_hy']=hy; P['_by']=by; P['_sz']=sz
    # U6 (93)
    h6=41.3; k6=h6+0.38*(u6l-h6); b6=h6+0.68*(u6l-h6)
    b1=38.83+(u6l-38.83)/3; b2=38.83+2*(u6l-38.83)/3
    add(6,'corridor',(3.9,38.83,ns,h6),(3.9,h6,4.9,u6l))
    add(6,'kitchen',(4.9,h6,ns,k6))
    add(6,'bathroom',(4.9,k6,ns,b6))
    add(6,'storeroom',(4.9,b6,ns,u6l))
    add(6,'bedroom',(0.37,38.83,3.9,b1))
    add(6,'bedroom',(0.37,b1,3.9,b2))
    add(6,'bedroom',(0.37,b2,3.9,u6l))
    add(6,'living',(0.37,u6l,ns,52.74))
    add(6,'storeroom',(6.13,36.31,ns,38.83))
    P['_k6']=k6; P['_b6']=b6; P['_b1']=b1; P['_b2']=b2
    # U4 (65)
    h4=41.0; b4=h4+0.36*(u4l-h4); k4=h4+0.79*(u4l-h4)
    add(4,'corridor',(ns,38.83,10.6,h4),(ns,h4,8.6,u4l))
    add(4,'bathroom',(8.6,h4,10.6,b4))
    add(4,'kitchen',(8.6,b4,10.6,k4))
    add(4,'storeroom',(8.6,k4,10.6,u4l))
    add(4,'bedroom',(10.6,38.83,13.14,b4))
    add(4,'bedroom',(10.6,b4,13.14,u4l))
    add(4,'living',(ns,u4l,13.14,52.74))
    P['_b4']=b4; P['_k4']=k4
    return spaces

def make_doors(P):
    cs=P['cs_y']; m1=P['m1']; m2=P['m2']; l2=P['l2']; ns=P['n_split']
    sy0=P['_sy0']; sy1=P['_sy1']; bz=P['_bz']; hy=P['_hy']; by=P['_by']; sz=P['_sz']
    k6=P['_k6']; b6=P['_b6']; b1=P['_b1']; b2=P['_b2']; b4=P['_b4']; k4=P['_k4']; u4l=P['u4_liv']; u6l=P['u6_liv']
    return [
    (8.0,11.46,1.2,'room','H'),(8.4,cs,0.9,'entrance','H'),(10.4,cs,0.9,'entrance','H'),
    (5.2,14.16,0.9,'entrance','H'),
    (2.5,P['u2_y'],0.8,'room','H'),(4.5,(2.71+P['u2_y'])/2,0.8,'room','V'),(7.6,(P['u2_bath']+P['u2_y'])/2,0.8,'room','V'),(7.6,(P['u2_y']+cs)/2,0.8,'room','V'),
    (8.4,P['u2_bath'],0.8,'room','H'),(2.0,cs,0.8,'room','H'),
    (12.2,7.6,0.8,'room','H'),(12.9,9.0,0.8,'room','V'),(10.4,7.6,0.8,'room','H'),
    (6.2,m1-1.1,0.8,'room','V'),(9.5,17.4,0.8,'room','H'),(10.9,m1-1.1,0.8,'room','V'),
    (7.2,16.8,0.8,'room','H'),(7.2,18.9,0.8,'room','H'),(2.5,14.16,0.8,'room','H'),(13.0,14.16,0.8,'room','H'),
    (1.0,l2,0.9,'entrance','H'),(1.0,m2,0.9,'room','H'),
    (2.5,sy1,0.8,'room','H'),(2.5,sy0,0.8,'room','H'),(10.5,sy1,0.8,'room','H'),(10.5,sy0,0.8,'room','H'),
    (6.5,sy1,0.8,'room','H'),(6.5,sy0,0.8,'room','H'),(8.3,(m1+bz)/2,0.8,'room','V'),
    (4.0,l2,0.9,'entrance','H'),(2.8,hy,0.8,'room','H'),(5.1,hy,0.8,'room','H'),
    (6.2,(hy+l2)/2,0.8,'room','V'),(9.5,by,0.8,'room','H'),(4.0,(m2+sz)/2,0.8,'room','V'),
    (3.0,36.31,1.2,'room','H'),
    (5.5,38.83,0.9,'entrance','H'),(9.0,38.83,0.9,'entrance','H'),(6.9,38.83,0.8,'room','H'),
    (3.9,(38.83+b1)/2,0.8,'room','V'),(4.9,(41.3+k6)/2,0.8,'room','V'),(4.9,(k6+b6)/2,0.8,'room','V'),
    (4.9,(b6+u6l)/2,0.8,'room','V'),(3.9,(b1+b2)/2,0.8,'room','V'),(3.9,(b2+u6l)/2,0.8,'room','V'),
    (4.4,u6l,0.8,'room','H'),
    (10.6,(38.83+b4)/2,0.8,'room','V'),(8.6,(41.0+b4)/2,0.8,'room','V'),(8.6,(b4+k4)/2,0.8,'room','V'),
    (8.6,(k4+u4l)/2,0.8,'room','V'),(8.1,u4l,0.8,'room','H'),(11.7,u4l,0.8,'room','H'),
    ]

def edge_segments(poly):
    segs=[]
    for ring in [poly.exterior]+list(poly.interiors):
        cs=list(ring.coords)
        segs.extend(zip(cs[:-1],cs[1:]))
    return segs

def gen_walls():
    walls=[]; verts=[]
    for s in spaces:
        for ring in [s['poly'].exterior]+list(s['poly'].interiors):
            verts.extend(list(ring.coords))
    preps=[prep(s['poly']) for s in spaces]
    def nb(pt,excl):
        Q=Point(pt)
        for j,pr in enumerate(preps):
            if j!=excl and pr.covers(Q): return j
        return None
    for i,s in enumerate(spaces):
        for a,b in edge_segments(s['poly']):
            horiz=abs(a[1]-b[1])<1e-6
            c=a[1] if horiz else a[0]
            lo,hi=sorted([a[0],b[0]] if horiz else [a[1],b[1]])
            bps={lo,hi}
            for vx,vy in verts:
                if horiz and abs(vy-c)<1e-6 and lo<vx<hi: bps.add(vx)
                if not horiz and abs(vx-c)<1e-6 and lo<vy<hi: bps.add(vy)
            bps=sorted(bps)
            for s0,s1 in zip(bps[:-1],bps[1:]):
                if s1-s0<1e-6: continue
                mid=(s0+s1)/2
                if horiz:
                    n1=nb((mid,c+0.03),i); n2=nb((mid,c-0.03),i); pa,pb=(s0,c),(s1,c)
                else:
                    n1=nb((c+0.03,mid),i); n2=nb((c-0.03,mid),i); pa,pb=(c,s0),(c,s1)
                j=n1 if n1 is not None else n2
                if j is None or j<i: continue
                su=s['unit']; ju=spaces[j]['unit']
                pair={s['type'],spaces[j]['type']}
                if su is None and ju is None:
                    t=0.0
                elif su==ju and su is not None:
                    t=0.0 if pair=={'kitchen','living'} else 0.1
                else:
                    t=0.15
                walls.append((pa,pb,t))
    for t,p in RCORES:
        th=0.15 if t=='staircase' else 0.1
        for ring in [p.exterior]+list(p.interiors):
            cs=list(ring.coords)
            walls.extend((a,b,th) for a,b in zip(cs[:-1],cs[1:]))
    return walls

def merge_walls(walls):
    from collections import defaultdict
    groups=defaultdict(list)
    for a,b,t in walls:
        if abs(a[1]-b[1])<1e-6: groups[('H',round(a[1],6),t)].append((min(a[0],b[0]),max(a[0],b[0])))
        elif abs(a[0]-b[0])<1e-6: groups[('V',round(a[0],6),t)].append((min(a[1],b[1]),max(a[1],b[1])))
        else: groups[('D',a,b,t)].append((a,b))
    out=[]
    for k,segs in groups.items():
        if k[0] in 'HV':
            iv=sorted(segs); merged=[]
            for s,e in iv:
                if merged and s<=merged[-1][1]+1e-6: merged[-1]=(merged[-1][0],max(merged[-1][1],e))
                else: merged.append((s,e))
            for s,e in merged:
                out.append(((s,k[1]),(e,k[1]),k[2]) if k[0]=='H' else ((k[1],s),(k[1],e),k[2]))
        else:
            for a,b in segs: out.append((a,b,k[3]))
    return out

def wall_band(a,b,t):
    return None if t==0 else LineString([a,b]).buffer(t/2,cap_style=1,join_style=1)
def door_rect(x,y,w,o,t=0.3):
    return box(x-w/2,y-t/2,x+w/2,y+t/2) if o=='H' else box(x-t/2,y-w/2,x+t/2,y+w/2)

def simulate(walls,doors):
    from shapely.ops import polygonize
    inner=ROUT.buffer(-FAC)
    bands=[wall_band(a,b,t) for a,b,t in walls if t>0]
    zerolines=[LineString([a,b]) for a,b,t in walls if t==0]
    coresolid=unary_union([Polygon(p.exterior) for _,p in RCORES])
    solid=unary_union([coresolid]+[b for b in bands if b])
    gaps=unary_union([door_rect(x,y,w,o) for x,y,w,k,o in doors])
    free=inner.difference(solid)
    if zerolines:
        nodes=unary_union([free.boundary]+zerolines)
        faces=[f for f in polygonize(nodes) if free.covers(f.representative_point())]
        polys=faces
    else:
        polys=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    results=[]; used={}
    for s in spaces:
        best=None; ba=0
        for k,p in enumerate(polys):
            a=s['poly'].intersection(p).area
            if a>ba: ba=a; best=k
        if best is None or ba<0.5*s['poly'].area:
            results.append((s,None,0)); continue
        used.setdefault(best,[]).append((s['unit'],s['type']))
        results.append((s,polys[best],polys[best].area))
    dup={k:v for k,v in used.items() if len(v)>1}
    return results,polys,solid.difference(gaps),dup


MINA={'bedroom':10.5,'living':16.0,'kitchen':5.0,'bathroom':3.6,'storeroom':2.0,'corridor':3.0}
MINW={'bedroom':2.6,'living':3.0,'kitchen':1.8,'bathroom':1.5,'storeroom':1.2,'corridor':1.0}
FACBAND=ROUT.difference(ROUT.buffer(-FAC))
def room_penalty(res):
    pen=0.0
    for s,rp,a in res:
        if rp is None: pen+=50; continue
        t=s['type']; u=s['unit']
        mn=MINA.get(t,2); mw=MINW.get(t,1.0)
        if t=='corridor' and u is None: mn=4.0; mw=1.2
        if t=='living' and u in (0,1,6): mn=18.0
        if a<mn: pen+=2.0*(mn-a)
        x0,y0,x1,y1=rp.bounds; w=min(x1-x0,y1-y0)
        if w<mw: pen+=3.0*(mw-w)
        if t=='living' and a>34: pen+=0.5*(a-34)
        if t=='bedroom' and a>24: pen+=0.3*(a-24)
        if t in ('bedroom','living'):
            if rp.buffer(0.3).intersection(FACBAND).area<0.4: pen+=30.0
    return pen

TARGET={0:101,1:101,2:65,3:53,4:65,5:53,6:93}
def evaluate(P,verbose=False):
    build(P)
    walls=merge_walls(gen_walls())
    doors=make_doors(P)
    res,polys,solid_d,dup=simulate(walls,doors)
    tot={}
    for s,rp,a in res:
        u=s['unit']; key=u if u is not None else 'pub'
        tot[key]=tot.get(key,0)+a
    err=sum(abs(tot.get(u,0)-TARGET[u]) for u in range(7))
    pen=room_penalty(res)
    err+=pen
    if verbose:
        for s,rp,a in res:
            print(f"u{s['unit']} {s['type']:9s} {a:6.2f}"+('' if rp else '  *** NO ROOM ***'))
        for u in range(7): print(f"unit {u}: {tot.get(u,0):6.2f} target {TARGET[u]} diff {tot.get(u,0)-TARGET[u]:+.2f}")
        print('public',round(tot.get('pub',0),2),'dup',dup)
    return err,tot,dup,res,walls,doors

if __name__=='__main__':
    err,tot,dup,res,walls,doors=evaluate(P,verbose=True)
    print('total abs err',round(err,2))
