import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
def poly(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
outline = poly(inp['outline'])
cores = [poly(c['polygon']) for c in inp['cores']]
coreU = unary_union(cores)
prog = {p['unit_index']: p for p in inp['programme']}

def wall_poly(w):
    t = w['thickness']
    pts = w['path']
    if t == 0:
        return None
    ls = LineString(pts)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def check(layout, verbose=True):
    fac = layout['facade']
    facade_band = outline.difference(outline.buffer(-fac))
    walls = [wall_poly(w) for w in layout['walls'] if w['thickness'] > 0]
    wallsU = unary_union([w for w in walls if w])
    occupied = unary_union([facade_band, wallsU, coreU])
    free = outline.difference(occupied)
    comps = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    comps = [c for c in comps if c.area > 1e-6]
    # split by zero-thickness (open plan) separators
    zero = [LineString(w['path']) for w in layout['walls'] if w['thickness']==0]
    for zl in zero:
        new=[]
        for c in comps:
            if c.intersects(zl):
                try:
                    parts = split(c, zl)
                    new += [p for p in parts.geoms if p.area>1e-6]
                except Exception:
                    new.append(c)
            else:
                new.append(c)
        comps=new
    # assign labels
    lab_of = {}
    for i,c in enumerate(comps):
        for L in layout['labels']:
            if c.contains(Point(L['at'])) or c.buffer(1e-6).contains(Point(L['at'])):
                lab_of[i] = L
    net = {u:0.0 for u in prog}
    rooms = {u:[] for u in prog}
    corridor_area = 0.0
    unused = 0.0
    unlabeled=[]
    for i,c in enumerate(comps):
        L = lab_of.get(i)
        if L is None:
            unused += c.area; unlabeled.append((round(c.area,2), tuple(round(v,1) for v in c.bounds)))
            continue
        t = L['type']
        if t=='corridor' and 'unit' not in L:
            corridor_area += c.area
        elif 'unit' in L:
            u=L['unit']
            if t!='balcony':
                net[u]+=c.area
            rooms[u].append((t, round(c.area,2)))
    covered = outline.area - unused
    cov = covered/outline.area
    if verbose:
        print('coverage %.3f  unused %.2f  corridor %.2f'%(cov, unused, corridor_area))
        for u in sorted(prog):
            tgt=prog[u]['net_area']
            print('unit %d net %.2f target %d  diff %+.1f%%  rooms %s'%(u, net[u], tgt, 100*(net[u]-tgt)/tgt, rooms[u]))
        print('unlabeled comps:', unlabeled)
    return dict(net=net, cov=cov, unused=unused, comps=comps, lab_of=lab_of, corridor=corridor_area)

def connectivity(layout, res):
    comps=res['comps']; lab_of=res['lab_of']
    import math
    def comp_at(pt):
        p=Point(pt)
        for i,c in enumerate(comps):
            if c.buffer(1e-6).contains(p): return i
        if coreU.buffer(1e-6).contains(p): return 'core'
        return None
    edges=set()
    def key(a,b): return tuple(sorted((a,b),key=str))
    def add(a,b):
        if a is not None and b is not None and a!=b: edges.add(key(a,b))
    # doors
    for dr in layout['doors']:
        pt=dr['at']; best=None;bd=1e9
        for w in layout['walls']:
            if w['thickness']==0: continue
            ls=LineString(w['path']); d=ls.distance(Point(pt))
            if d<bd: bd=d;best=w
        if best is None or bd>best['thickness']/2+0.05:
            print('DOOR not on wall:',pt); continue
        # direction
        ls=LineString(best['path']); proj=ls.project(Point(pt))
        p0=ls.interpolate(max(0,proj-0.1)); p1=ls.interpolate(min(ls.length,proj+0.1))
        dx=p1.x-p0.x; dy=p1.y-p0.y; n=math.hypot(dx,dy) or 1
        nx,ny=-dy/n,dx/n; off=best['thickness']/2+0.06
        a=comp_at((pt[0]+nx*off,pt[1]+ny*off)); b=comp_at((pt[0]-nx*off,pt[1]-ny*off))
        add(a,b)
    # zero walls open
    for w in layout['walls']:
        if w['thickness']!=0: continue
        ls=LineString(w['path']); mid=ls.interpolate(0.5,normalized=True)
        p0=ls.interpolate(0.4,normalized=True); p1=ls.interpolate(0.6,normalized=True)
        dx=p1.x-p0.x;dy=p1.y-p0.y;n=math.hypot(dx,dy) or 1
        nx,ny=-dy/n,dx/n
        add(comp_at((mid.x+nx*0.05,mid.y+ny*0.05)), comp_at((mid.x-nx*0.05,mid.y-ny*0.05)))
    adj={}
    for a,b in edges:
        adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    # per unit reachability from entrance
    for u in sorted(prog):
        rooms=[i for i,L in lab_of.items() if L.get('unit')==u]
        ent=[i for i in rooms if any(key(i,x) in edges for x in adj.get(i,[]) if (x=='core' or (isinstance(x,int) and lab_of.get(x,{}).get('type')=='corridor' and 'unit' not in lab_of.get(x,{}))))]
        # BFS within unit
        seen=set(); stack=list(ent)
        while stack:
            i=stack.pop()
            if i in seen: continue
            seen.add(i)
            for j in adj.get(i,[]):
                if isinstance(j,int) and lab_of.get(j,{}).get('unit')==u and j not in seen:
                    stack.append(j)
        missing=[i for i in rooms if i not in seen]
        if not ent: print('unit',u,'NO entrance')
        if missing: print('unit',u,'unreachable rooms:',[(lab_of[i]['type'],round(comps[i].area,1)) for i in missing])
    # room counts
    for u in sorted(prog):
        types=[lab_of[i]['type'] for i in lab_of if lab_of[i].get('unit')==u]
        nb=types.count('bedroom'); nl=types.count('living'); nk=types.count('kitchen')
        want=prog[u]['rooms']
        ok = (nl==1 and nk==1 and nb==round(want-1.5))
        if not ok: print('unit',u,'room count wrong:',types,'want rooms',want)

if __name__=='__main__':
    layout = json.load(open(sys.argv[1]))
    res=check(layout)
    connectivity(layout,res)
