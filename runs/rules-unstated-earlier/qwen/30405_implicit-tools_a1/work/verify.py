import json, math
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline'])
fac=lay['facade']
usable=outline.buffer(-fac, join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in data['cores']])

def wall_geom(w, join):
    pts=w['path']; th=w['thickness']
    closed = pts[0]==pts[-1]
    ln=LineString(pts)
    if th<=0:
        return ln.buffer(0.001, cap_style=2, join_style=join)
    if closed:
        return Polygon(pts).buffer(th/2, cap_style=2, join_style=join).difference(Polygon(pts).buffer(-th/2, join_style=2)) if False else ln.buffer(th/2, cap_style=2, join_style=join)
    return ln.buffer(th/2, cap_style=2, join_style=join)

for join in (2,1):
    wp=[wall_geom(w,join) for w in lay['walls']]
    wu=unary_union(wp)
    free=usable.difference(wu).difference(cores)
    rooms=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>=0.05]
    assigned={}; ua={}
    problems=[]
    for lb in lay['labels']:
        p=Point(lb['at']); found=None
        for i,g in enumerate(rooms):
            if g.covers(p): found=i; break
        if found is None: problems.append(('label-in-wall',lb)); continue
        if found in assigned: problems.append(('double-label',found,assigned[found],lb))
        assigned[found]=lb
        un=lb.get('unit')
        if un is not None: ua[un]=ua.get(un,0)+rooms[found].area
    unl=[round(g.area,2) for i,g in enumerate(rooms) if i not in assigned]
    print('=== join',join,'rooms',len(rooms),'===')
    targets={0:86,1:74,2:87,3:73}
    for un in sorted(ua): print(' unit',un,'net',round(ua[un],2),'target',targets[un],'diff',round(ua[un]-targets[un],2))
    print(' unlabeled',unl)
    print(' problems',problems[:10])
    # room counts per unit
    cnt={}
    for lb in assigned.values():
        un=lb.get('unit')
        if un is None: continue
        cnt.setdefault(un,{}).setdefault(lb['type'],0)
        cnt[un][lb['type']]+=1
    for un in sorted(cnt): print(' unit',un,cnt[un])

# door checks (mitre join)
wp=[wall_geom(w,2) for w in lay['walls']]
wu=unary_union(wp)
free=usable.difference(wu).difference(cores)
rooms=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>=0.05]
def room_at(p):
    pt=Point(p)
    for i,g in enumerate(rooms):
        if g.covers(pt): return i
    return None
labmap={}
for lb in lay['labels']:
    i=room_at(lb['at'])
    if i is not None: labmap[i]=lb
def nearest_wall(p):
    best=None;bd=1e9
    for w in lay['walls']:
        d=LineString(w['path']).distance(Point(p))
        if d<bd: bd=d;best=w
    return best,bd
print('=== doors ===')
bad=0
for dr in lay['doors']:
    p=dr['at']; w,bd=nearest_wall(p)
    pts=w['path']; th=w['thickness']
    # direction from nearest segment
    seg=None;sd=1e9
    for a,b in zip(pts[:-1],pts[1:]):
        d=LineString([a,b]).distance(Point(p))
        if d<sd: sd=d;seg=(a,b)
    (ax,ay),(bx,by)=seg; dx,dy=bx-ax,by-ay; Ll=math.hypot(dx,dy); qx,qy=-dy/Ll,dx/Ll
    off=max(th,0.002)/2+0.06
    a=room_at((p[0]+qx*off,p[1]+qy*off)); b=room_at((p[0]-qx*off,p[1]-qy*off))
    la=labmap.get(a); lb=labmap.get(b)
    def desc(l):
        if l is None: return 'CORE'
        return l['type']+('/u'+str(l['unit']) if 'unit' in l else '/pub')
    onwall = bd<=max(th,0.002)/2+0.02
    ok = onwall and (a!=b)
    if not ok: bad+=1
    print(f" {dr['kind']:8s} w{dr['width']} {desc(la):14s}<->{desc(lb):14s} onwall={onwall} distinct={a!=b}")
print('bad doors',bad)
print('public corridors',sum(1 for l in labmap.values() if l['type']=='corridor' and 'unit' not in l))
