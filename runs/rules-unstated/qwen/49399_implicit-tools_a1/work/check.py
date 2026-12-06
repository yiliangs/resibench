import json, math, sys
from geo import *
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely.validation import make_valid

def load(path='/home/agent/work/layout.json'):
    return json.load(open(path))

def wall_band(w):
    th=w['thickness']
    if th<=0: return None
    ls=LineString(w['path'])
    return ls.buffer(th/2.0, cap_style=2, join_style=2)

def analyze(J, verbose=True):
    plate=PLATE
    fac=plate.difference(plate.buffer(-J['facade']))
    bands=[fac]+[b for w in J['walls'] if (b:=wall_band(w))]
    solid=unary_union(bands+CORES_O)
    free=plate.difference(solid)
    zero=[LineString(w['path']) for w in J['walls'] if w['thickness']<=0]
    lines=unary_union([free.boundary]+zero)
    polys=[p for p in polygonize(lines) if p.area>0.02 and free.contains(p.representative_point())]
    # match labels
    labels=J['labels']
    spaces=[]
    for p in polys:
        labs=[l for l in labels if p.contains(Point(l['at']))]
        spaces.append((p,labs))
    problems=[]
    net={0:0,1:0,2:0,3:0}; bal={0:0,1:0,2:0,3:0}
    unlabeled=0
    for p,labs in spaces:
        if len(labs)==0:
            unlabeled+=p.area
            if p.area>0.3: problems.append(f"UNLABELED {p.area:.2f} at {tuple(round(v,2) for v in p.representative_point().coords[0])}")
        elif len(labs)>1:
            problems.append(f"MULTI-LABEL {[l['type'] for l in labs]} area {p.area:.2f}")
        else:
            l=labs[0]; u=l.get('unit')
            if u is not None:
                if l['type']=='balcony': bal[u]+=p.area
                else: net[u]+=p.area
    cov=1-unlabeled/plate.area
    targets={0:116,1:98,2:72,3:55}
    if verbose:
        print("coverage %.3f"%cov)
        for u in range(4):
            print(f"unit{u}: net {net[u]:.1f} (target {targets[u]}, {100*(net[u]-targets[u])/targets[u]:+.1f}%) balcony {bal[u]:.1f}")
        for pr in problems: print("  ",pr)
    # connectivity
    sp_of=lambda pt: next((i for i,(p,l) in enumerate(spaces) if p.contains(Point(pt))), None)
    n=len(spaces); adj=[set() for _ in range(n)]
    def wall_dir_at(pt):
        best=None;bd=1e9
        for w in J['walls']:
            ls=LineString(w['path']); d=ls.distance(Point(pt))
            if d<bd: bd=d;best=w
        if best is None or bd>0.3: return None
        cs=best['path'];
        # nearest segment direction
        p=Point(pt); seg=None;sd=1e9
        for a,b in zip(cs[:-1],cs[1:]):
            l=LineString([a,b]); dd=l.distance(p)
            if dd<sd: sd=dd;seg=(a,b)
        a,b=seg; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        if L<1e-9: return None
        return (-dy/L,dx/L), best['thickness']
    for d in J['doors']:
        wd=wall_dir_at(d['at'])
        if not wd: problems.append(f"DOOR no wall {d['at']}"); continue
        (nx,ny),th=wd; off=th/2+0.08
        pa=(d['at'][0]+nx*off,d['at'][1]+ny*off); pb=(d['at'][0]-nx*off,d['at'][1]-ny*off)
        a=sp_of(pa); b=sp_of(pb)
        if a is None or b is None:
            miss = pa if a is None else pb
            if any(c.contains(Point(miss)) for c in CORES_O):
                continue  # door into a core (stair/lift): valid
            problems.append(f"DOOR bad {d['at']} {d['kind']} sides {a},{b}")
        elif a==b:
            problems.append(f"DOOR same {d['at']} {d['kind']}")
        else: adj[a].add(b); adj[b].add(a)
    for w in J['walls']:
        if w['thickness']>0: continue
        cs=w['path']
        for a,b in zip(cs[:-1],cs[1:]):
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
            if L<1e-9: continue
            nx,ny=-dy/L,dx/L
            i=sp_of((mx+nx*0.05,my+ny*0.05)); j=sp_of((mx-nx*0.05,my-ny*0.05))
            if i is not None and j is not None and i!=j: adj[i].add(j); adj[j].add(i)
    # BFS from public corridor
    start=[i for i,(p,l) in enumerate(spaces) if l and l[0]['type']=='corridor' and l[0].get('unit') is None]
    seen=set(start); stack=list(start)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    for i,(p,l) in enumerate(spaces):
        if l and i not in seen and p.area>0.3:
            problems.append(f"UNREACHABLE {l[0]['type']} u{l[0].get('unit')} {p.area:.2f}")
    if verbose:
        print("doors",len(J['doors']),"spaces",n)
        for pr in problems:
            if pr.startswith(("DOOR","UNREACH")): print("  ",pr)
    return dict(cov=cov,net=net,bal=bal,problems=problems,spaces=spaces)

if __name__=="__main__":
    J=load(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json')
    analyze(J)
