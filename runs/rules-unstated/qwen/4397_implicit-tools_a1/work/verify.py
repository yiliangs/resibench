import json, math
from shapely.geometry import LineString, Point
import check
from geo import CORES

d = json.load(open('/home/agent/work/layout.json'))
cells, wb, cores, inner = check.build_spaces(d['facade'], d['walls'], d['labels'], d['doors'])

def cell_at(pt):
    for i, c in enumerate(cells):
        if c['poly'].contains(pt): return i
    for t, p in CORES:
        if p.contains(pt): return ('core', t)
    return None

def door_sides(dr):
    pt = Point(dr['at']); best=None; bd=1e9
    for w in d['walls']:
        ls=LineString(w['path']); dd=ls.distance(pt)
        if dd<bd: bd=dd; best=w
    ls=LineString(best['path']); coords=list(ls.coords); seg=None; sd=1e9
    for k in range(len(coords)-1):
        s=LineString([coords[k],coords[k+1]]); dd=s.distance(pt)
        if dd<sd: sd=dd; seg=(coords[k],coords[k+1])
    dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]; ln=math.hypot(dx,dy) or 1
    nx,ny=-dy/ln,dx/ln; off=best['thickness']/2+0.06
    a=cell_at(Point(dr['at'][0]+nx*off, dr['at'][1]+ny*off))
    b=cell_at(Point(dr['at'][0]-nx*off, dr['at'][1]-ny*off))
    return a,b

adj={}
for dr in d['doors']:
    a,b=door_sides(dr)
    if a is None or b is None:
        print('DOOR unresolved', dr['at'], a, b); continue
    adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)

def comp(start):
    seen={start}; stack=[start]
    while stack:
        x=stack.pop()
        for y in adj.get(x,()):
            if y not in seen: seen.add(y); stack.append(y)
    return seen

# public corridor cells
pub=[i for i,c in enumerate(cells) if check.owner(c)=='public']
stair_cells=[('core',t) for t,p in CORES if t=='staircase']
pubcomp=comp(pub[0]) if pub else set()
print('public cells', len(pub), 'all connected:', all(p in pubcomp for p in pub))
print('stairs reachable from public:', [s in pubcomp for s in stair_cells])

for u in range(7):
    uc=[i for i,c in enumerate(cells) if check.owner(c)==('unit',u)]
    # entrance connects unit to public/core
    ok=all(any(n in pubcomp or (isinstance(n,tuple) and n[0]=='core') for n in adj.get(i,())) or i in pubcomp for i in uc)
    # connectivity within unit via doors (allow stepping through public? no)
    connected=True
    if uc:
        c0=comp(uc[0])
        connected=all(i in c0 for i in uc)
    print('unit',u,'rooms',len(uc),'all connected:',connected)
