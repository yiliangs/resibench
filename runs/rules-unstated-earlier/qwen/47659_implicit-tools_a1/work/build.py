import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from geom import INPUT, to_rot, from_rot, outline, cores

FAC = 0.3

# parameters (rotated frame)
P = dict(
    X0E=7.4,    # unit0 east wall / corridor west end
    XCE=15.0,   # corridor east wall / unit1 hall west wall
    YCA=8.1,    # corridor south wall
    XB=4.2,     # unit0 bedroom east wall
    XS=6.2,     # unit0 bath east wall / storage2 west wall
    YLB=12.2,   # unit0 living north / bedroom south
    YKH=9.6,    # unit0 kitchen north / hall south
    YBS=15.2,   # unit0 bath north / storage south
    X1K=10.5,   # unit1 pantry east / kitchen west
    X1KH=15.0,  # unit1 kitchen east / hall south-ext west
    X1L=16.6,   # unit1 hall east / living west / bedroom west
    Y1LB=12.6,  # unit1 living north / bedroom south
    Y1BB=15.4,  # unit1 bath north / storage2 south
    Y1BN=12.665,# unit1 bath south wall (hall side)
)

def build(P):
    X0E=P['X0E']; XCE=P['XCE']; YCA=P['YCA']; XB=P['XB']; XS=P['XS']
    YLB=P['YLB']; YKH=P['YKH']; YBS=P['YBS']
    X1K=P['X1K']; X1KH=P['X1KH']; X1L=P['X1L']; Y1LB=P['Y1LB']; Y1BB=P['Y1BB']; Y1BN=P['Y1BN']
    W=[]  # (path, thickness) in rotated coords
    def w(pts,t): W.append((pts,t))
    # --- cores demising ---
    w([[9.35,9.516],[10.93,9.516]],0.15)          # elevator south
    w([[9.35,9.516],[9.35,11.12]],0.15)           # elevator west
    w([[10.93,9.516],[10.93,11.12]],0.15)         # elevator east
    w([[9.04,11.27],[11.23,11.27]],0.30)          # sliver seal elevator/stair arm
    w([[8.255,11.268],[9.04,11.268]],0.15)        # stair arm south (west part)
    w([[8.26,11.27],[8.26,12.61]],0.15)           # stair arm west
    w([[11.23,11.26],[12.02,11.26]],0.15)         # landing south
    w([[12.02,11.26],[12.02,12.59]],0.15)         # landing east (stair door)
    w([[11.44,12.59],[XCE,12.59]],0.15)           # corridor D north / stair+landing top
    w([[11.44,12.59],[11.44,16.6]],0.15)          # stair east
    w([[8.85,12.61],[8.85,16.6]],0.15)            # stair west
    # --- public corridor ---
    w([[X0E,6.12],[X0E,12.61]],0.20)               # W1 unit0 east
    w([[X0E,YCA],[XCE,YCA]],0.15)                 # corridor south
    w([[XCE,YCA],[XCE,12.59]],0.20)               # corridor east
    w([[XS,12.61],[8.85,12.61]],0.15)             # hall-notch/pocket north + stair arm top
    # --- unit 0 ---
    w([[-1.0,YLB],[XS,YLB]],0.10)                 # living | bedroom+bath
    w([[3.9,6.12],[3.9,YKH]],0.0)                  # living | kitchen (open)
    w([[3.9,YKH],[3.9,YLB]],0.10)                 # living | hall
    w([[3.9,YKH],[X0E,YKH]],0.10)                 # kitchen | hall
    w([[XB,YLB],[XB,17.1]],0.10)                  # bedroom | bath/storage
    w([[XB,YBS],[XS,YBS]],0.10)                   # bath | storage
    w([[XS,YLB],[XS,17.3]],0.10)                  # bath/storage | storage2
    # --- unit 1 ---
    w([[X1K,6.12],[X1K,YCA]],0.10)                 # pantry | kitchen
    w([[X1KH,6.12],[X1KH,YCA]],0.10)               # kitchen | hall south ext
    if X1KH-XCE>0.05:
        w([[XCE,YCA],[X1KH,YCA]],0.10)            # kitchen | hall (north door)
    w([[X1L,6.12],[X1L,Y1LB]],0.10)                # hall | living
    w([[X1L,Y1LB],[21.3,Y1LB]],0.10)               # living | bedroom
    w([[X1L,Y1LB],[X1L,17.1]],0.10)               # bedroom | bath/storage2
    w([[13.9,Y1BN],[X1L,Y1BN]],0.10)              # hall | bath
    w([[11.44,Y1BB],[X1L,Y1BB]],0.10)             # bath | storage2

    labels=[]  # (point, type, unit) rotated
    def L(pt,t,u=None): labels.append((pt,t,u))
    L([1.5,8.0],'living',0)
    L([1.5,14.5],'bedroom',0)
    L([(3.9+X0E)/2,7.8],'kitchen',0)
    L([(3.9+X0E)/2,10.9],'corridor',0)
    L([(XB+XS)/2,13.7],'bathroom',0)
    L([(XB+XS)/2,16.3],'storeroom',0)
    L([(XS+8.85)/2,15.0],'storeroom',0)
    L([11.0,8.8],'corridor',None)
    L([(X0E+X1K)/2,7.1],'storeroom',1)
    L([(X1K+X1KH)/2,7.1],'kitchen',1)
    L([(XCE+X1L)/2,10.3],'corridor',1)
    L([18.8,8.5],'living',1)
    L([18.8,14.5],'bedroom',1)
    L([13.8,14.0],'bathroom',1)
    L([13.8,16.3],'storeroom',1)

    doors=[]  # (point, width, kind, direction) rotated; direction 'h' or 'v'
    def D(pt,wd,k,d): doors.append((pt,wd,k,d))
    D([X0E,10.6],1.0,'entrance','v')              # unit0 entrance
    D([3.9,10.9],0.9,'room','v')                  # living-hall
    D([6.0,YKH],0.9,'room','h')                   # kitchen-hall
    D([2.5,YLB],0.8,'room','h')                   # bedroom-living
    D([(XB+XS)/2,YLB],0.8,'room','h')             # bath-hall
    D([XB,16.2],0.7,'room','v')                   # storage-bedroom
    D([XS+0.4,12.61],0.7,'room','h')              # storage2-hall notch
    D([XCE,10.5],1.0,'entrance','v')              # unit1 entrance
    D([X1L,10.5],0.9,'room','v')                  # hall-living
    D([X1KH,7.1],0.9,'room','v')                  # kitchen-hall
    D([X1K,7.1],0.7,'room','v')                   # pantry-kitchen
    D([17.5,Y1LB],0.8,'room','h')                  # bedroom-living
    D([XCE+0.9,Y1BN],0.8,'room','h')              # bath-hall
    D([X1L,16.0],0.7,'room','v')                  # storage2-bedroom
    D([12.02,11.9],1.0,'room','v')                # stair door
    D([10.1,9.516],0.9,'room','h')                # elevator door
    return W,labels,doors

def to_world(W,labels,doors):
    walls=[{"path":[[round(v,2) for v in from_rot(p)] for p in path],"thickness":t} for path,t in W]
    labs=[]
    for pt,t,u in labels:
        x,y=from_rot(pt)
        d={"at":[round(x,2),round(y,2)],"type":t}
        if u is not None: d["unit"]=u
        labs.append(d)
    ds=[{"at":[round(v,2) for v in from_rot(pt)],"width":wd,"kind":k} for pt,wd,k,d in doors]
    return {"facade":FAC,"walls":walls,"labels":labs,"doors":ds}

def simulate(out,verbose=True):
    fac=outline.difference(outline.buffer(-out['facade']))
    wp=[]; zero=[]
    for wl in out['walls']:
        line=LineString(wl['path'])
        if wl['thickness']>0:
            wp.append(line.buffer(wl['thickness']/2,cap_style=2,join_style=2))
        else:
            zero.append(line)
    def spaces(obst):
        free=outline.difference(obst)
        polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
        for line in zero:
            new=[]
            for p in polys:
                if p.intersects(line):
                    new.extend(list(split(p,line).geoms))
                else: new.append(p)
            polys=new
        return polys
    obst=unary_union([fac]+wp+cores)
    polys=spaces(obst)
    labels=[(l['at'],l['type'],l.get('unit')) for l in out['labels']]
    res=[]
    for pt,t,u in labels:
        hit=[p for p in polys if p.contains(Point(pt))]
        res.append((t,u,hit[0].area if len(hit)==1 else None,len(hit)))
    tot={}
    if verbose:
        for t,u,a,n in res:
            print(f"  {t:10s} unit={u} area={a if a is None else round(a,2)}" + ("" if n==1 else f"  !!{n} hits"))
            if a is not None and u is not None: tot[u]=tot.get(u,0)+a
        print("  NET:",{k:round(v,2) for k,v in tot.items()},
              " target:",{0:94,1:93})
        unlabeled=[p for p in polys if not any(p.contains(Point(pt)) for pt,_,_ in labels)]
        print("  unlabeled spaces:",[round(p.area,2) for p in unlabeled if p.area>0.05])
    # doors: infer direction from nearest wall
    openings=[]
    for d in out['doors']:
        pt=Point(d['at']); best=None; bd=1e9; bdir=None
        for wl in out['walls']:
            line=LineString(wl['path'])
            dist=line.distance(pt)
            if dist<bd:
                bd=dist; best=wl
        if bd>0.12:
            print("  DOOR not on wall:",d['at'],round(bd,3)); continue
        # direction: use segment of nearest wall
        coords=list(best['path'])
        seg=min(zip(coords,coords[1:]),key=lambda s:LineString(s).distance(pt))
        dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]
        n=math.hypot(dx,dy); ux,uy=dx/n,dy/n
        wd=d['width']; x,y=d['at']
        # opening rectangle: along wall wd, across wall 0.6
        from shapely.geometry import Polygon as Pg
        ax,ay=ux*wd/2,uy*wd/2; nx,ny=-uy*0.3,ux*0.3
        r=Pg([(x-ax-nx,y-ay-ny),(x+ax-nx,y+ay-ny),(x+ax+nx,y+ay+ny),(x-ax+nx,y-ay+ny)])
        openings.append((r,d['kind'],d['at']))
    obst2=obst
    for r,k,pt in openings: obst2=obst2.difference(r)
    polys2=spaces(obst2)
    comp_of={}
    for i,(pt,t,u) in enumerate(labels):
        c=[j for j,p in enumerate(polys2) if p.contains(Point(pt))]
        comp_of[i]=c[0] if len(c)==1 else None
    ok=True
    if verbose:
        for u in (0,1):
            cs=set(comp_of[i] for i,(pt,t,uu) in enumerate(labels) if uu==u)
            print(f"  unit {u} components after doors: {cs}")
            if len(cs)!=1 or None in cs: ok=False
        ci=[comp_of[i] for i,(pt,t,uu) in enumerate(labels) if uu is None]
        cc=polys2[ci[0]] if ci and ci[0] is not None else None
        if cc is not None:
            ts=cc.distance(cores[1])<0.02; te=cc.distance(cores[0])<0.02
            print("  corridor touches stair:",ts," elev:",te)
            if not ts: ok=False
        for r,k,pt in openings:
            touch=[j for j,p in enumerate(polys) if p.intersects(r.buffer(-0.02))]
            coretouch=[c for c in cores if c.intersects(r.buffer(-0.02))]
            if len(touch)+len(coretouch)<2:
                print("  DOOR ISSUE at",pt,k,"touches",len(touch),"cores",len(coretouch)); ok=False
        # demising: without doors, units must not share a component with corridor
        cu0=set(comp_of[i] for i,(pt,t,uu) in enumerate(labels) if uu==0)
        # recompute pre-door components
        pre={}
        for i,(pt,t,u) in enumerate(labels):
            c=[j for j,p in enumerate(polys) if p.contains(Point(pt))]
            pre[i]=c[0] if len(c)==1 else None
        s0=set(pre[i] for i,(pt,t,uu) in enumerate(labels) if uu==0)
        s1=set(pre[i] for i,(pt,t,uu) in enumerate(labels) if uu==1)
        sc=set(pre[i] for i,(pt,t,uu) in enumerate(labels) if uu is None)
        if s0&sc or s1&sc or s0&s1:
            print("  DEMISING LEAK",s0,s1,sc); ok=False
        print("  CONNECTIVITY OK" if ok else "  CONNECTIVITY PROBLEMS")
    return res,tot,ok

if __name__=="__main__":
    W,labels,doors=build(P)
    out=to_world(W,labels,doors)
    print("world-frame simulation:")
    simulate(out)
    with open('/home/agent/work/layout.json','w') as f:
        json.dump(out,f)
    print("wrote layout.json")
