import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
U = np.array([-0.12287402, 0.99242228])   # long axis
V = np.array([0.99242228, 0.12287402])    # width axis

def tf(p):  # xy -> (a,b)
    return (p[0]*V[0]+p[1]*V[1], p[0]*U[0]+p[1]*U[1])
def inv(a, b):  # (a,b) -> xy
    return (round(a*V[0]+b*U[0], 2), round(a*V[1]+b*U[1], 2))

CORES_XY = [Polygon(c['polygon']) for c in data['cores']]
CORES_AB = [Polygon([tf(p) for p in c['polygon']]) for c in data['cores']]
ST1 = CORES_AB[0]; SH1 = CORES_AB[1]; ST2 = CORES_AB[2]; SH2 = CORES_AB[3]

# ---------------- parameters (rotated frame) ----------------
P = dict(
    b3=9.15,      # unit3 north / L1 south
    b01=21.05,    # unit0 / unit1 demising
    bl2=37.35,    # unit2 north loggia line
    facade=0.30,
)

def build(P):
    b3=P['b3']; b01=P['b01']; bl2=P['bl2']
    walls=[]  # (path_ab, thickness)
    labels=[] # (a,b,type,unit)
    doors=[]  # (a,b,width,kind)
    def W(path,t): walls.append((path,t))
    def L(a,b,t,u=None): labels.append((a,b,t,u))
    def D(a,b,w,k): doors.append((a,b,w,k))

    # ---- public / demising ----
    # unit0 south wall (W1 landing north edge + stair1 north face)
    W([(10.05,13.48),(19.93,13.48)],0.20)
    D(13.4,13.48,1.0,'entrance')           # unit0 hall -> W1 landing
    # W1 landing south wall (unit3 living north edge)
    W([(10.05,11.13),(14.14,11.13)],0.20)
    # L1 south wall (unit3 north)
    W([(14.14,b3),(22.78,b3)],0.20)
    D(15.5,b3,1.0,'entrance')              # unit3 living -> L1
    # L1 west wall
    W([(14.14,b3),(14.14,11.13)],0.20)
    # unit0/1 demising
    W([(7.80,b01),(19.80,b01)],0.20)
    # unit1 north wall (loggia W2 south + stair2 south face)
    W([(5.03,29.38),(19.49,29.38)],0.20)
    D(12.8,29.38,1.0,'entrance')           # unit1 hall -> stair2
    D(8.0,29.38,0.9,'room')                # unit1 living -> W2 loggia
    # W2 loggia east wall (shaft sliver)
    W([(10.90,29.38),(10.90,31.78)],0.15)
    # unit2 south wall (loggia north + stair2 north face)
    W([(4.86,31.78),(17.53,31.78)],0.20)
    D(12.2,31.78,1.0,'entrance')           # unit2 hall -> stair2
    # unit2 north loggia wall
    W([(4.86,bl2),(17.53,bl2)],0.15)
    D(12.0,bl2,0.9,'room')                 # unit2 hall -> loggia

    # ---- unit 3 (south block) ----
    # south band bedrooms
    W([(14.35,-1.25),(14.35,3.45)],0.10)
    W([(18.05,-1.25),(18.05,3.45)],0.10)
    W([(10.05,3.45),(22.78,3.45)],0.10)
    # hall / north band
    W([(10.05,4.75),(20.00,4.75)],0.10)
    W([(20.00,3.45),(20.00,b3)],0.10)
    W([(20.00,6.00),(22.78,6.00)],0.10)
    W([(16.80,4.75),(16.80,b3)],0.0)       # kitchen open to living
    # labels
    L(12.3,1.2,'bedroom',3); L(16.2,1.2,'bedroom',3); L(20.2,1.2,'bedroom',3)
    L(15.0,4.1,'corridor',3)
    L(12.0,6.5,'living',3)
    L(18.4,6.5,'kitchen',3)
    L(21.2,4.7,'bathroom',3); L(21.2,7.1,'bathroom',3)
    # doors
    D(12.3,3.45,0.8,'room'); D(16.2,3.45,0.8,'room'); D(19.0,3.45,0.8,'room')
    D(12.0,4.75,0.9,'room')                # hall -> living
    D(20.0,4.1,0.8,'room')                 # hall -> bath
    D(20.0,7.1,0.8,'room')                 # kitchen -> bath2

    # ---- unit 0 (middle south) ----
    W([(12.60,13.48),(12.60,b01)],0.10)
    W([(8.25,16.60),(12.60,16.60)],0.0)    # kitchen open to living
    W([(14.20,14.60),(14.20,b01)],0.10)
    W([(14.20,14.60),(16.80,14.60)],0.10)
    W([(16.80,13.48),(16.80,17.40)],0.10)
    W([(14.20,17.40),(20.79,17.40)],0.10)
    L(10.5,15.0,'kitchen',0); L(10.5,18.8,'living',0)
    L(13.4,16.0,'corridor',0)
    L(15.5,16.0,'bathroom',0)
    L(18.6,15.4,'bedroom',0); L(16.7,19.2,'bedroom',0)
    D(12.6,15.2,0.9,'room')                # hall -> kitchen
    D(12.6,18.8,0.9,'room')                # hall -> living
    D(14.2,16.0,0.8,'room')                # hall -> bath
    D(16.8,14.0,0.8,'room')                # hall -> bed1
    D(14.2,19.2,0.8,'room')                # hall -> bed2

    # ---- unit 1 (middle north) ----
    W([(12.00,b01),(12.00,29.38)],0.10)
    W([(8.10,23.40),(12.00,23.40)],0.0)    # kitchen open to living
    W([(13.60,b01),(13.60,29.38)],0.10)
    W([(13.60,23.60),(19.49,23.60)],0.10)
    W([(16.20,23.60),(16.20,26.20)],0.10)
    W([(13.60,26.20),(19.49,26.20)],0.10)
    L(10.0,22.2,'kitchen',1); L(9.3,26.4,'living',1)
    L(12.8,25.0,'corridor',1)
    L(16.4,27.8,'bedroom',1); L(16.4,22.0,'bedroom',1)
    L(14.9,24.9,'bathroom',1); L(17.7,24.9,'bathroom',1)
    D(12.0,22.2,0.9,'room')                # hall -> kitchen
    D(12.0,26.4,0.9,'room')                # hall -> living
    D(13.6,27.8,0.8,'room')                # hall -> bed1
    D(13.6,22.0,0.8,'room')                # hall -> bed2
    D(13.6,24.9,0.8,'room')                # hall -> bath
    D(17.7,26.2,0.8,'room')                # bed1 -> en-suite bath

    # ---- unit 2 (north block) ----
    W([(11.00,31.78),(11.00,bl2)],0.10)
    W([(13.00,31.78),(13.00,bl2)],0.10)
    W([(5.03,35.60),(11.00,35.60)],0.10)
    W([(8.60,35.60),(8.60,bl2)],0.10)
    W([(13.00,34.20),(17.53,34.20)],0.0)   # kitchen open to living
    L(8.0,33.6,'bedroom',2); L(9.8,36.6,'bathroom',2); L(6.8,36.6,'storeroom',2)
    L(12.0,34.7,'corridor',2)
    L(15.2,33.0,'kitchen',2); L(15.2,35.9,'living',2)
    D(11.0,33.6,0.8,'room')                # hall -> bed
    D(11.0,36.6,0.8,'room')                # hall -> bath
    D(6.8,35.6,0.8,'room')                 # bed -> walk-in store
    D(13.0,33.0,0.9,'room')                # hall -> kitchen
    D(13.0,35.9,0.9,'room')                # hall -> living

    # ---- public labels ----
    L(17.0,9.7,'corridor')                 # L1
    L(12.0,12.3,'corridor')                # W1
    # ---- balconies ----
    L(8.0,30.6,'balcony',1)                # W2 loggia
    L(11.0,38.5,'balcony',2)               # N loggia
    return walls,labels,doors

def to_xy(walls,labels,doors):
    w=[{'path':[inv(a,b) for a,b in path],'thickness':t} for path,t in walls]
    l=[{'at':list(inv(a,b)),'type':t,**({'unit':u} if u is not None else {})} for a,b,t,u in labels]
    d=[{'at':list(inv(a,b)),'width':wd,'kind':k} for a,b,wd,k in doors]
    return {'facade':P['facade'],'walls':w,'labels':l,'doors':d}

# ---------------- checker ----------------
def check(layout, verbose=True):
    fac=layout['facade']
    inner = OUT.buffer(-fac, join_style=2)
    facade_band = OUT.difference(inner)
    bands=[facade_band]+CORES_XY
    zero_lines=[]
    for w in layout['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0:
            bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        else:
            zero_lines.append(ls)
    solid=unary_union(bands)
    free=OUT.difference(solid)
    # cut by zero-thickness lines
    if zero_lines:
        lines=unary_union([free.boundary]+zero_lines)
        cells=list(polygonize(lines))
        polys=[c for c in cells if free.covers(c.representative_point()) and c.area>0.05]
    else:
        polys=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    # assign labels
    res=[]
    used=set()
    for lab in layout['labels']:
        pt=Point(lab['at'])
        hit=[i for i,p in enumerate(polys) if p.covers(pt)]
        if len(hit)!=1:
            res.append(('LABEL_MISS',lab,hit)); continue
        i=hit[0]
        if i in used: res.append(('LABEL_DUP',lab))
        used.add(i)
        res.append(('OK',lab,polys[i].area))
    unl=[(i,round(p.area,2),list(p.representative_point().coords)[0]) for i,p in enumerate(polys) if i not in used]
    if verbose:
        for r in res:
            if r[0]!='OK': print(r)
        print('unlabeled spaces:',unl)
        tot={}
        for r in res:
            if r[0]=='OK':
                u=r[1].get('unit','public')
                if r[1]['type']!='balcony':
                    tot[u]=tot.get(u,0)+r[2]
        print('net areas:',{k:round(v,1) for k,v in sorted(tot.items(),key=str)})
    return res,polys,used

def verify_doors(layout, polys):
    import itertools
    walls=layout['walls']
    def space_at(pt):
        for i,p in enumerate(polys):
            if p.covers(pt): return ('space',i)
        for j,c in enumerate(CORES_XY):
            if c.covers(pt): return ('core',j)
        return None
    # label lookup per space
    lab={}
    for l in layout['labels']:
        for i,p in enumerate(polys):
            if p.covers(Point(l['at'])): lab[i]=l
    edges=[]
    problems=[]
    for d in layout['doors']:
        at=np.array(d['at'])
        best=None
        for w in walls:
            path=np.array(w['path'])
            for s in range(len(path)-1):
                a,b=path[s],path[s+1]
                ab=b-a; L2=ab@ab
                t=np.clip((at-a)@ab/L2,0,1)
                proj=a+t*ab
                dist=np.linalg.norm(at-proj)
                if dist<=w['thickness']/2+0.03:
                    if best is None or dist<best[0]:
                        best=(dist,ab/np.sqrt(L2),w['thickness'])
        if best is None:
            problems.append(('door not on wall',d)); continue
        _,dirv,t=best
        n=np.array([-dirv[1],dirv[0]])
        off=t/2+0.08
        s1=space_at(Point(at+n*off)); s2=space_at(Point(at-n*off))
        if s1 is None or s2 is None:
            problems.append(('door side missing',d,s1,s2)); continue
        edges.append((s1,s2))
        def unit_of(s):
            if s[0]=='core': return 'core'
            l=lab.get(s[1])
            if l is None: return 'unused'
            return l.get('unit','public')
        u1,u2=unit_of(s1),unit_of(s2)
        if d['kind']=='entrance':
            ok=(u1=='public' and isinstance(u2,int)) or (u2=='public' and isinstance(u1,int)) \
               or (u1=='core' and isinstance(u2,int)) or (u2=='core' and isinstance(u1,int))
            if not ok: problems.append(('bad entrance',d,u1,u2))
        else:
            if u1!=u2: problems.append(('room door crosses units',d,u1,u2))
    # connectivity: union-find over spaces+cores, plus public-core touching
    nodes=[('space',i) for i in range(len(polys))]+[('core',j) for j in range(len(CORES_XY))]
    parent={n:n for n in nodes}
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    for a,b in edges: union(a,b)
    # open-plan (zero-thickness) adjacency
    for w in walls:
        if w['thickness']==0:
            path=np.array(w['path'])
            for s in range(len(path)-1):
                a,b=path[s],path[s+1]
                ab=b-a; dirv=ab/np.linalg.norm(ab)
                n=np.array([-dirv[1],dirv[0]])
                for t in np.linspace(0.1,0.9,7):
                    pt=a+t*ab
                    s1=space_at(Point(pt+n*0.05)); s2=space_at(Point(pt-n*0.05))
                    if s1 and s2: union(s1,s2)
    for i,p in enumerate(polys):
        l=lab.get(i)
        if l and l['type']=='corridor' and 'unit' not in l:
            for j,c in enumerate(CORES_XY):
                if p.distance(c)<0.02: union(('space',i),('core',j))
    # every labeled unit space must reach a core
    for i,p in enumerate(polys):
        l=lab.get(i)
        if l and 'unit' in l:
            comp=find(('space',i))
            if not any(find(('core',j))==comp for j in range(len(CORES_XY))):
                problems.append(('unit space not connected to stair',l))
    return problems

if __name__=='__main__':
    walls,labels,doors=build(P)
    layout=to_xy(walls,labels,doors)
    json.dump(layout,open('/home/agent/work/layout.json','w'))
    res,polys,used=check(layout)
    probs=verify_doors(layout,polys)
    print('door problems:',probs)
