import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

INP = json.load(open('/home/agent/work/input.json'))
LAY = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(INP['outline'])
CORES = [Polygon(c['polygon']) for c in INP['cores']]
FAC = LAY['facade']
INT = OUT.buffer(-FAC, join_style=2)

bands = []; zero = []; segs = []
for w in LAY['walls']:
    ln = LineString(w['path']); t = w['thickness']
    segs.append((ln, t))
    if t > 0: bands.append(ln.buffer(t/2, cap_style=2, join_style=2))
    else: zero.append(ln)
# walls within outline?
for b in bands:
    assert b.difference(OUT).area < 1e-6, 'wall outside outline'
# core clearance
for c in CORES:
    ov = unary_union(bands).intersection(c).area
    assert ov < 1e-6, 'wall encroaches core %f' % ov
base = INT.difference(unary_union(bands + CORES))
if zero:
    base = base.difference(unary_union([z.buffer(0.001, cap_style=2) for z in zero]))
polys = list(base.geoms) if hasattr(base, 'geoms') else [base]
rooms = []; unl = []
for p in polys:
    hit = None
    for lb in LAY['labels']:
        if p.contains(Point(lb['at'])):
            hit = (lb['type'], lb.get('unit')); break
    if hit is None:
        if p.area > 0.05: unl.append(p)
    else:
        rooms.append((p, hit[0], hit[1]))
nets = {}
for p, ty, un in rooms:
    if un is not None: nets[un] = nets.get(un, 0) + p.area
print('NETS:')
for pr in INP['programme']:
    u = pr['unit_index']
    print('  unit %d net %.2f target %d diff %+.2f' % (u, nets.get(u,0), pr['net_area'], nets.get(u,0)-pr['net_area']))
print('unlabeled %.3f (%d)' % (sum(p.area for p in unl), len(unl)))
# facade access
for p, ty, un in rooms:
    if ty in ('living','bedroom') and p.distance(INT.boundary) > 0.02:
        print('  NO FACADE', ty, un)
# doors
def find_room(pt):
    for p, ty, un in rooms:
        if p.contains(pt) or p.distance(pt) < 0.03: return (ty, un)
    return None
parent = {}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
problems = []
for d in LAY['doors']:
    u,v = d['at']; w=d['width']; k=d['kind']; pt=Point(u,v)
    seg=None
    for ln,t in segs:
        if ln.distance(pt)<0.03: seg=(ln,t); break
    if seg is None: problems.append(('not on wall',u,v,k)); continue
    ln,t=seg; pr=ln.project(pt)
    if pr-w/2 < -0.02 or pr+w/2 > ln.length+0.02:
        problems.append(('span exceeds wall',u,v,k))
    eps=0.05
    a=ln.interpolate(max(0,pr-eps)); b=ln.interpolate(min(ln.length,pr+eps))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.06
    r1=find_room(Point(u+nx*off,v+ny*off)); r2=find_room(Point(u-nx*off,v-ny*off))
    # side consistency across width
    for s in (-(w/2-0.05),(w/2-0.05)):
        q=ln.interpolate(min(ln.length,max(0,pr+s)))
        qa=ln.interpolate(max(0,pr+s-eps)); qb=ln.interpolate(min(ln.length,pr+s+eps))
        ddx,ddy=qb.x-qa.x,qb.y-qa.y; nn=math.hypot(ddx,ddy); nnx,nny=-ddy/nn,ddx/nn
        s1=find_room(Point(q.x+nnx*off,q.y+nny*off)); s2=find_room(Point(q.x-nnx*off,q.y-nny*off))
        if {s1,s2}!={r1,r2}: problems.append(('side changes across width',u,v,k,s1,s2))
    if k=='entrance':
        sides={r1,r2}
        if ('corridor',None) not in sides or not any(x[1] is not None for x in sides if x):
            problems.append(('entrance not corridor<->unit',u,v,r1,r2))
    if r1 and r2: union(r1,r2)
for ln,t in segs:
    if t==0:
        for f in (0.25,0.5,0.75):
            q=ln.interpolate(f,normalized=True); pr=ln.project(q)
            a=ln.interpolate(max(0,pr-0.05)); b=ln.interpolate(min(ln.length,pr+0.05))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
            r1=find_room(Point(q.x+nx*0.05,q.y+ny*0.05)); r2=find_room(Point(q.x-nx*0.05,q.y-ny*0.05))
            if r1 and r2: union(r1,r2)
pub=('corridor',None)
for p,ty,un in rooms:
    if find((ty,un))!=find(pub): problems.append(('not connected',ty,un))
print('PROBLEMS:')
for x in problems: print('  ',x)
if not problems: print('  none')
# programme
for pr in INP['programme']:
    u=pr['unit_index']
    beds=sum(1 for p,ty,un in rooms if un==u and ty=='bedroom')
    liv=sum(1 for p,ty,un in rooms if un==u and ty=='living')
    kit=sum(1 for p,ty,un in rooms if un==u and ty=='kitchen')
    bath=sum(1 for p,ty,un in rooms if un==u and ty=='bathroom')
    assert beds==int(pr['rooms']-1.5) and liv==1 and kit==1 and bath>=1, ('programme',u)
print('programme OK; rooms', len(rooms))
