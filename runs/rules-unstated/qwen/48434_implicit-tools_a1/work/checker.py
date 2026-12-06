import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
from shapely.ops import unary_union, polygonize, split
from shapely.validation import make_valid

inp = json.load(open('/home/agent/work/input.json'))
P = Polygon(inp['outline'])
ANG = math.degrees(math.atan2(31.2-37.66, 14.74-7.9))
def to_local(g): return affinity.rotate(g, -ANG, origin=(0,0))
def to_world(g): return affinity.rotate(g, ANG, origin=(0,0))
PL = to_local(P)
FAC = 0.3
cores = []
for c in inp['cores']:
    poly = c['polygon']
    Q = Polygon(poly['exterior'], poly.get('holes',[])) if isinstance(poly,dict) else Polygon(poly)
    cores.append((c['type'], to_local(Q)))
COREU = unary_union([q for _,q in cores])

def band(path, t):
    if t <= 0: return None
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def build(walls, doors, labels):
    # wall bands (solid, doors ignored for area)
    bands = [band(w['path'], w['thickness']) for w in walls if w['thickness']>0]
    WB = unary_union([b for b in bands if b])
    FB = PL.difference(PL.buffer(-FAC))
    solid = unary_union([WB, FB, COREU])
    free = PL.difference(solid)
    # split by zero-thickness walls
    zlines = [LineString(w['path']) for w in walls if w['thickness']==0]
    if zlines:
        zl = unary_union(zlines)
        free = free.difference(zl.buffer(1e-7))
    polys = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
    # assign labels
    spaces = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = [i for i,p in enumerate(polys) if p.covers(pt)]
        if len(hit)!=1:
            print('LABEL MISS', lab, 'hits', len(hit))
        spaces.append((lab, polys[hit[0]] if hit else None))
    return polys, spaces, WB, FB

def report(walls, doors, labels):
    polys, spaces, WB, FB = build(walls, doors, labels)
    labeled = unary_union([p for _,p in spaces if p])
    cov = unary_union([labeled, COREU, WB, FB]).area
    print('coverage', round(cov/PL.area*100,2), '%  (free unlabeled', round(PL.difference(unary_union([labeled,COREU,WB,FB])).area,2),'m2)')
    per = {}
    for lab,p in spaces:
        u = lab.get('unit','pub')
        per.setdefault(u, []).append((lab['type'], round(p.area,2) if p else None))
    for u in sorted(per, key=str):
        tot = sum(a for _,a in per[u] if a)
        print('unit',u,'net',round(tot,2), per[u])
    return polys, spaces

def connectivity(walls, doors, labels):
    import numpy as np
    bands = [band(w['path'], w['thickness']) for w in walls if w['thickness']>0]
    WB = unary_union([b for b in bands if b])
    FB = PL.difference(PL.buffer(-FAC))
    solid = unary_union([WB, FB, COREU])
    # door openings
    def wall_dir(at):
        p = Point(at)
        best=None
        for w in walls:
            if w['thickness']<=0: continue
            path=w['path']
            for a,b in zip(path[:-1],path[1:]):
                A=np.array(a); B=np.array(b); Pp=np.array(at)
                AB=B-A; L2=AB@AB
                if L2==0: continue
                t=np.clip((Pp-A)@AB/L2,0,1)
                proj=A+t*AB
                if np.linalg.norm(Pp-proj) <= w['thickness']/2+0.03:
                    d=AB/np.sqrt(L2)
                    best=(d,w['thickness'])
        return best
    openings=[]
    for dr in doors:
        wd=wall_dir(dr['at'])
        if wd is None:
            print('DOOR NO WALL', dr); continue
        d,t=wd
        n=np.array([-d[1],d[0]])
        c=np.array(dr['at'])
        a=c-d*dr['width']/2; b=c+d*dr['width']/2
        op=LineString([a,b]).buffer(t/2+0.02, cap_style=2)
        openings.append((dr,op,n,t))
    free = PL.difference(solid)
    zlines=[LineString(w['path']) for w in walls if w['thickness']==0]
    if zlines: free=free.difference(unary_union(zlines).buffer(1e-7))
    comps=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
    coregeoms=[q for _,q in globals()['cores']]
    def node_of(pt):
        for i,c in enumerate(comps):
            if c.covers(pt): return ('c',i)
        for i,q in enumerate(coregeoms):
            if q.covers(pt): return ('k',i)
        return None
    adj={}
    def add(u,v):
        adj.setdefault(u,set()).add(v); adj.setdefault(v,set()).add(u)
    for dr,op,n,t in openings:
        c=np.array(dr['at'])
        p1=Point(c+n*(t/2+0.08)); p2=Point(c-n*(t/2+0.08))
        n1=node_of(p1); n2=node_of(p2)
        if n1 is None or n2 is None or n1==n2:
            print('DOOR BAD', dr, n1, n2)
        else:
            add(n1,n2)
    # label nodes
    labnode={}
    for lab in labels:
        labnode[id(lab)]=node_of(Point(lab['at']))
    # BFS from both stair cores (indices 1 and 2)
    seen=set(); stack=[]
    for i,(t,q) in enumerate(globals()['cores']):
        if t=='staircase':
            seen.add(('k',i)); stack.append(('k',i))
    while stack:
        x=stack.pop()
        for y in adj.get(x,[]):
            if y not in seen: seen.add(y); stack.append(y)
    bad=[]
    for lab in labels:
        nd=labnode[id(lab)]
        if nd not in seen: bad.append((lab,nd))
    print('connectivity: reachable', len(seen), 'nodes; UNREACHABLE labels:', bad)
    return seen, labnode

if __name__=='__main__':
    pass
