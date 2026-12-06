import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
ang = math.atan2(-0.6890, 0.7248)
dd = np.array([math.cos(ang), math.sin(ang)]); nn = np.array([-dd[1], dd[0]])
O = np.array([17.0, 31.94])
def uv(p):
    p=np.asarray(p,float); return (float(np.dot(p-O,dd)), float(np.dot(p-O,nn)))
def xy(q):
    p=O+q[0]*dd+q[1]*nn; return [round(float(p[0]),2),round(float(p[1]),2)]
OUTUV = Polygon([uv(v) for v in D['outline']])
FAC=0.3
INNER = OUTUV.buffer(-FAC)
def core_uv(c):
    p=c['polygon']
    if isinstance(p,dict):
        return Polygon([uv(v) for v in p['exterior']], [[uv(v) for v in h] for h in p['holes']])
    return Polygon([uv(v) for v in p])
CORES=[core_uv(c) for c in D['cores']]
CORE_SOLID=unary_union(CORES)
S1=dict(uL=-2.21,uR=2.20,vB=-2.31,vT=2.37)
S2=dict(uL=21.52,uR=26.01,vB=-1.29,vT=3.40)
NE1,NE2=2.4,3.44
SW=-11.0

# ---- layout parameters (tunable) ----
P=dict(
 U0b=-11.8, U2b=-5.0, U4se=4.8, U1b=13.8, U3w=26.01,
 c1v=1.2, c1land=-3.5, c2v=2.2, c2land=-2.6,
)

def build_spaces(P):
    sp=[]  # (rect, owner, type)
    def add(u0,u1,v0,v1,owner,typ): sp.append(((u0,u1,v0,v1),owner,typ))
    U0a=-16.6; U0b=P['U0b']; U2a=U0b; U2b=P['U2b']
    U4m=S1['uL']; U4se=P['U4se']; U1a=U4se; U1b=P['U1b']; U3a=U1b; U3b=S2['uL']
    U3w=P['U3w']; U5a=S2['uR']; U5b=40.0
    c1v=P['c1v']; c1l=P['c1land']; c2v=P['c2v']; c2l=P['c2land']
    # ---- public corridors ----
    add(U0a,S1['uL'],c1v,NE1,None,'corridor')        # C1 NE spur to core NW face
    add(S1['uL'],S1['uR'],c1l,S1['vB'],None,'corridor') # C1 landing SW of core
    add(U3a,S2['uL'],c2v,NE2,None,'corridor')        # C2 NE spur to core NW face
    add(S2['uL'],S2['uR'],c2l,S2['vB'],None,'corridor') # C2 landing SW of core
    # ---- U0 1.5r (staggered NW end): living + kitchen + bath ----
    add(U0a,U0b,-6.2,c1v,0,'living')
    add(-13.4,U0b,SW,-7.8,0,'kitchen')
    add(-13.4,U0b,-7.8,-6.2,0,'bathroom')
    # ---- U2 2.5r: living + 1 bed + kitchen + bath + hall ----
    add(U2a,-8.6,SW,-3.0,2,'living')
    add(U2a,-8.6,-3.0,c1v,2,'bedroom')
    add(-8.6,U2b,SW,-6.2,2,'kitchen')
    add(-8.6,-6.8,-6.2,c1v,2,'bathroom')
    add(-6.8,U2b,-6.2,c1v,2,'corridor')
    # ---- U4 3.5r U-shape around stair1: living + 2 bed + kitchen + bath + hall + store ----
    add(U2b,U4m,SW,-3.5,4,'living')          # NW main living
    add(U2b,U4m,-3.5,c1v,4,'bedroom')        # NW main bedroom
    add(U4m,0.0,SW,-6.2,4,'kitchen')         # wrap kitchen
    add(U4m,S1['uR'],-6.2,c1l,4,'corridor')  # wrap hall
    add(0.0,S1['uR'],SW,-6.2,4,'bathroom')   # wrap bath
    add(S1['uR'],U4se,SW,-3.5,4,'bedroom')   # SE bedroom
    add(S1['uR'],U4se,-3.5,NE1,4,'storeroom')# SE store
    # ---- U1 4.5r: living + 3 bed + kitchen + bath + WC + hall ----
    add(U1a,8.0,SW,-3.0,1,'living')
    add(U1a,8.0,-3.0,NE1,1,'kitchen')
    add(8.0,U1b,-5.5,-3.0,1,'corridor')
    add(11.8,U1b,-3.0,NE2,1,'corridor')
    add(8.0,10.0,-3.0,NE2,1,'bedroom')
    add(10.0,11.8,-3.0,0.5,1,'bathroom')
    add(10.0,11.8,0.5,NE2,1,'bathroom')
    add(8.0,10.5,SW,-5.5,1,'bedroom')
    add(10.5,U1b,SW,-5.5,1,'bedroom')
    # ---- U3 4.5r (main + wrap SW2): living + 3 bed + kitchen + bath + hall ----
    add(U3a,16.0,SW,-3.0,3,'living')
    add(U3a,16.0,-3.0,c2v,3,'bedroom')
    add(16.0,18.6,SW,-6.2,3,'kitchen')
    add(16.0,17.4,-3.0,c2v,3,'corridor')
    add(17.4,18.6,-3.0,c2v,3,'bathroom')
    add(16.0,U3b,-6.2,-3.0,3,'corridor')
    add(18.6,U3b,SW,-6.2,3,'bedroom')
    add(18.6,U3b,-3.0,c2v,3,'bedroom')
    add(U3b,23.2,SW,-2.6,3,'bathroom')
    add(23.2,U3w,SW,-2.6,3,'storeroom')
    add(U5a,27.0,SW,-3.0,3,'storeroom')
    # ---- U5 5.5r: living + 4 bed + kitchen + 2 bath + hall ----
    add(27.0,30.0,SW,-3.0,5,'living')
    add(U5a,27.2,-3.0,NE2,5,'corridor')
    add(27.2,30.0,-3.0,NE2,5,'bedroom')
    add(30.0,33.0,SW,-6.2,5,'kitchen')
    add(30.0,33.0,-6.2,-3.0,5,'corridor')
    add(30.0,33.0,-3.0,NE2,5,'bedroom')
    add(33.0,36.2,SW,-5.0,5,'bedroom')
    add(33.0,36.2,-5.0,NE2,5,'bathroom')
    add(36.2,38.2,-5.0,NE2,5,'bedroom')
    add(38.2,U5b,-5.0,NE2,5,'bathroom')
    return sp

def rect_poly(r):
    u0,u1,v0,v1=r; return box(u0,v0,u1,v1)

def edge_key(a,b):
    return tuple(sorted([tuple(np.round(a,3)),tuple(np.round(b,3))]))

def gen_walls(sp):
    # collect rect edges; classify by adjacency
    rects=[(rect_poly(r),o,t) for r,o,t in sp]
    walls=[]  # (p0,p1,th)
    seen={}
    for i,(poly,o,t) in enumerate(rects):
        u0,u1,v0,v1=sp[i][0]
        edges=[((u0,v0),(u1,v0),'h',v0),((u0,v1),(u1,v1),'h',v1),
               ((u0,v0),(u0,v1),'v',u0),((u1,v0),(u1,v1),'v',u1)]
        for a,b,orient,c in edges:
            # find neighbor across this edge
            mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
            eps=0.05
            if orient=='h':
                p_out=(mid[0],c+eps); p_in=(mid[0],c-eps)
            else:
                p_out=(c+eps,mid[1]); p_in=(c-eps,mid[1])
            neigh=None
            for j,(pj,oj,tj) in enumerate(rects):
                if j==i: continue
                if pj.contains(Point(p_out)) or pj.touches(Point(p_out)):
                    neigh=(oj,tj); break
            # core adjacency
            if neigh is None and CORE_SOLID.distance(Point(p_out))<0.15:
                neigh=('core','core')
            if neigh is None:
                # outside (facade) -> skip
                if not INNER.contains(Point(p_out)):
                    continue
                th=0.2
            else:
                oj,tj=neigh
                if oj==o:
                    th=0.0 if o is None else 0.12
                else:
                    th=0.2
            k=edge_key(a,b)
            if k in seen:
                seen[k]=max(seen[k],th)
            else:
                seen[k]=th
                walls.append((a,b,th,k,(o,t),neigh))
    out=[]
    for a,b,th,k,side_i,side_j in walls:
        out.append((a,b,seen[k],k,side_i,side_j))
    return out

def evaluate(P, verbose=True):
    sp=build_spaces(P)
    walls=gen_walls(sp)
    wsegs=[LineString([a,b]).buffer(th/2,cap_style=1) for a,b,th,k,si,sj in walls if th>0]
    WSOLID=unary_union(wsegs) if wsegs else Polygon()
    facade=OUTUV.difference(INNER)
    occupied=unary_union([WSOLID,facade,CORE_SOLID])
    free=OUTUV.difference(occupied)
    labels=[]; areas={}
    comps=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.3]
    for comp in comps:
        best=None;ba=0
        for r,o,t in sp:
            a=rect_poly(r).intersection(comp).area
            if a>ba: ba=a;best=(o,t)
        if best is None: continue
        o,t=best
        c=comp.representative_point()
        labels.append(((c.x,c.y),o,t,comp.area,comp))
        areas.setdefault(o,0); areas[o]+=comp.area
    lab_union=unary_union([rect_poly(r).intersection(free) for r,o,t in sp])
    unused=free.difference(lab_union).area
    cov=1-unused/OUTUV.area
    # ---- doors from wall adjacencies (scan edges for mixed neighbors) ----
    rects=[(rect_poly(r),o,t) for r,o,t in sp]
    def neighbor_at(pt, skip):
        for j,(pj,oj,tj) in enumerate(rects):
            if j==skip: continue
            if pj.contains(Point(pt)) or pj.touches(Point(pt)):
                return (oj,tj)
        if CORE_SOLID.distance(Point(pt))<0.12:
            return ('core','core')
        return None
    doors=[]
    seen_door=set()
    def oi_eq(a,b): return a==b
    for i,(poly,o,t) in enumerate(rects):
        u0,u1,v0,v1=sp[i][0]
        edges=[((u0,v0),(u1,v0),'h',-1),((u0,v1),(u1,v1),'h',1),
               ((u0,v0),(u0,v1),'v',-1),((u1,v0),(u1,v1),'v',1)]
        for a,b,orient,sgn in edges:
            L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L<0.85: continue
            n=max(2,int(L/0.1))
            samples=[]
            for s in range(n+1):
                f=s/n
                p=(a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
                if orient=='h': po=(p[0],p[1]+sgn*0.06)
                else: po=(p[0]+sgn*0.06,p[1])
                nb=neighbor_at(po,i)
                samples.append((f,p,nb))
            # group consecutive same neighbor
            groups=[]
            cur=None
            for f,p,nb in samples:
                key=nb
                if cur is None or cur[0]!=key:
                    cur=[key,[f],[p]]; groups.append(cur)
                else:
                    cur[1].append(f); cur[2].append(p)
            for key,fs,ps in groups:
                if key is None: continue
                oj,tj=key
                inside=[(f,p) for f,p in zip(fs,ps) if INNER.contains(Point(p))]
                if len(inside)<2: continue
                span=(inside[-1][0]-inside[0][0])*L
                if span<0.85: continue
                if oi_eq(o,oj):
                    if o is None: continue
                    kind='room'
                elif oj=='core':
                    if o is None: kind='room'
                    else: continue
                elif o is None:
                    kind='entrance' if oj is not None else 'room'
                else:
                    if oj is None: kind='entrance'
                    else: continue
                midp=inside[len(inside)//2][1]
                dk=(round(midp[0],1),round(midp[1],1),kind)
                if dk in seen_door: continue
                seen_door.add(dk)
                w=min(0.9, span-0.3)
                doors.append((midp,w,kind,(o,t),key))
    # dedup doors by spatial cluster + kind
    ded=[]; clusters=[]
    for d in doors:
        pt=d[0]; kind=d[2]
        placed=False
        for c in clusters:
            if c[2]==kind and math.hypot(c[0][0]-pt[0],c[0][1]-pt[1])<0.6:
                placed=True; break
        if not placed:
            clusters.append((pt,kind,kind)); ded.append(d)
    doors=ded
    # one entrance per unit: prefer hall/living
    prio={'corridor':0,'living':1,'kitchen':2,'bedroom':3,'bathroom':4,'storeroom':5}
    best_ent={}
    for d in doors:
        if d[2]!='entrance': continue
        u = d[3][0] if d[3][0] is not None else d[4][0]
        typ = d[3][1] if d[3][0] is not None else d[4][1]
        if u is None: continue
        if u not in best_ent or prio.get(typ,9)<prio.get(best_ent[u][3][1] if best_ent[u][3][0] is not None else best_ent[u][4][1],9):
            best_ent[u]=d
    keep_ent=set(id(d) for d in best_ent.values())
    doors=[d for d in doors if d[2]!='entrance' or id(d) in keep_ent]
    # ---- connectivity check (match doors to spaces by containment) ----
    def comp_at(pt):
        for idx,lab in enumerate(labels):
            if lab[4].contains(Point(pt)) or lab[4].distance(Point(pt))<0.02:
                return idx
        return None
    def sides(pt):
        res=set()
        for dx,dy in [(0.12,0),(-0.12,0),(0,0.12),(0,-0.12)]:
            c=comp_at((pt[0]+dx,pt[1]+dy))
            if c is not None: res.add(c)
        return list(res)
    import collections
    adj=collections.defaultdict(set)
    stair_nodes={'S1':-1,'S2':-2}
    for (pt,w,kind,si,sj) in doors:
        if si[0]=='core' or sj[0]=='core':
            ss=sides(pt)
            sn='S1' if pt[0]<10 else 'S2'
            for cl in ss:
                if labels[cl][1] is None:
                    adj[cl].add(stair_nodes[sn]); adj[stair_nodes[sn]].add(cl)
            continue
        ss=sides(pt)
        for i in range(len(ss)):
            for j in range(i+1,len(ss)):
                adj[ss[i]].add(ss[j]); adj[ss[j]].add(ss[i])
    seen=set(stair_nodes.values()); stack=list(seen)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    unreachable=[]
    for idx,lab in enumerate(labels):
        if lab[1] is None: continue
        if idx not in seen: unreachable.append((lab[1],lab[2]))
    corr_dead=[(lab[2],round(lab[3],1)) for idx,lab in enumerate(labels) if lab[1] is None and idx not in seen]
    if verbose:
        tgt={0:28,1:99,2:65,3:104,4:82,5:116}
        for o in sorted(tgt):
            print(f'unit {o}: net {areas.get(o,0):6.1f}  target {tgt[o]}  diff {areas.get(o,0)-tgt[o]:+5.1f}')
        print('corridor area', round(areas.get(None,0),1))
        print('unused', round(unused,1), 'coverage', round(cov*100,2),'%')
        print('n walls', len(walls), 'n labels', len(labels), 'n doors', len(doors))
        print('unreachable rooms:', unreachable)
        print('dead corridors:', corr_dead)
    return sp,walls,labels,doors,areas,cov,unused

def export(P, path='/home/agent/work/layout.json'):
    sp,walls,labels,doors,areas,cov,unused=evaluate(P,verbose=False)
    J={'facade':FAC,'walls':[],'labels':[],'doors':[]}
    for a,b,th,k,si,sj in walls:
        if th<=0: 
            J['walls'].append({'path':[xy(a),xy(b)],'thickness':0})
            continue
        J['walls'].append({'path':[xy(a),xy(b)],'thickness':round(th,2)})
    for lab in labels:
        pt,o,t=lab[0],lab[1],lab[2]
        d={'at':xy(pt),'type':t}
        if o is not None: d['unit']=o
        J['labels'].append(d)
    for (pt,w,kind,si,sj) in doors:
        ww = 0.95 if kind=='entrance' else round(w,2)
        J['doors'].append({'at':xy(pt),'width':ww,'kind':kind})
    json.dump(J,open(path,'w'))
    return J

if __name__=='__main__':
    evaluate(P)
    export(P)
    print('wrote layout.json')
