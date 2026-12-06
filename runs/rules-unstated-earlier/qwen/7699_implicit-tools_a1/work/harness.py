import json, math
from shapely.geometry import Polygon, Point, LineString, MultiLineString
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH=math.radians(23.7); C,S=math.cos(TH),math.sin(TH)
def fwd(p): x,y=p; return (x*C+y*S,-x*S+y*C)
def inv(p):
    t,s=p; return (round(t*C-s*S,2), round(t*S+s*C,2))

OUTLINE=Polygon(data['outline'])
CORES=[]
for c in data['cores']:
    pg=c['polygon']
    CORES.append((c['type'], Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg)))
CORE_FILL=unary_union([Polygon(p.exterior.coords) for _,p in CORES])
FAC=0.3
BAND=OUTLINE.difference(OUTLINE.buffer(-FAC,join_style=2))
INNER=OUTLINE.buffer(-FAC,join_style=2)

def ts_wall(w):
    return {'path':[inv(p) for p in w['path']], 'thickness':w['thickness']}
def ts_pt(p): return inv(p)

def build(design_ts):
    walls=[ts_wall(w) for w in design_ts['walls']]
    labels=[{'at':ts_pt(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in design_ts['labels']]
    doors=[{'at':ts_pt(d['at']),'width':d['width'],'kind':d['kind']} for d in design_ts['doors']]
    return {'facade':FAC,'walls':walls,'labels':labels,'doors':doors}

def wall_region(walls):
    regs=[]
    for w in walls:
        if w['thickness']>0:
            ls=LineString(w['path'])
            regs.append(ls.buffer(w['thickness']/2.0, cap_style=2, join_style=2))
    return unary_union(regs) if regs else Polygon()

def zero_lines(walls):
    return [LineString(w['path']) for w in walls if w['thickness']==0]

def extract_rooms(layout):
    base=INNER.difference(CORE_FILL).difference(wall_region(layout['walls']))
    polys=[]
    def add(g):
        if g.geom_type=='Polygon': polys.append(g)
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):
            for gg in g.geoms: add(gg)
    add(base)
    for zl in zero_lines(layout['walls']):
        new=[]
        for p in polys:
            if p.intersects(zl) and p.intersection(zl).length>1e-6:
                try:
                    r=split(p,zl)
                    add(r)
                except Exception:
                    new.append(p)
            else:
                new.append(p)
        polys=new
    return [p for p in polys if p.area>0.05]

def assign(rooms, labels):
    res=[]
    for p in rooms:
        lab=None
        for l in labels:
            if p.contains(Point(l['at'])) or p.boundary.distance(Point(l['at']))<1e-6:
                lab=l; break
        res.append((p,lab))
    return res

def report(layout, verbose=True):
    rooms=extract_rooms(layout)
    ar=assign(rooms,layout['labels'])
    unit_area={}
    lines=[]
    unlabeled=[]
    for p,lab in ar:
        if lab is None:
            unlabeled.append(p); continue
        u=lab.get('unit')
        key=(u,lab['type'])
        if u is not None and lab['type']!='balcony':
            unit_area[u]=unit_area.get(u,0)+p.area
        # facade contact
        fc = p.buffer(0.02).intersects(BAND)
        lines.append(f"  unit={u} {lab['type']:9s} area={p.area:6.2f} facade={fc} at={lab['at']}")
    if verbose:
        print('\n'.join(sorted(lines)))
        print('UNIT NET AREAS:', {u:round(a,2) for u,a in sorted(unit_area.items(), key=lambda x:(x[0] is None, x[0]))})
        print('targets:', {p['unit_index']:p['net_area'] for p in data['programme']})
        print('unlabeled spaces:', [round(p.area,2) for p in unlabeled], 'total', round(sum(p.area for p in unlabeled),2))
        # labels not matched
        matched=[l for _,l in ar if l]
        for l in layout['labels']:
            if l not in matched:
                print('  !! LABEL NOT IN ANY ROOM:', l)
    return ar, unit_area, unlabeled

def door_sides(layout, ar, d):
    # find wall containing door point
    pt=Point(d['at'])
    best=None; bestd=1e9
    for w in layout['walls']:
        ls=LineString(w['path'])
        dist=ls.distance(pt)
        if dist<bestd:
            bestd=dist; best=w
    if best is None or bestd>max(best['thickness']/2,0.05)+0.06:
        return None
    # perpendicular direction
    path=best['path']
    # find nearest segment
    seg=None; sd=1e9
    for i in range(len(path)-1):
        a,b=path[i],path[i+1]
        sl=LineString([a,b]); dd=sl.distance(pt)
        if dd<sd: sd=dd; seg=(a,b)
    a,b=seg
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    nx,ny=-dy/L,dx/L
    off=max(best['thickness']/2,0.0)+0.12
    p1=Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
    p2=Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
    def side(pt):
        for p,lab in ar:
            if p.contains(pt): return lab
        for typ,cp in CORES:
            if cp.contains(pt): return {'type':'CORE_'+typ}
        if not INNER.contains(pt): return 'OUT'
        return None
    return side(p1), side(p2), best

def connectivity(layout, ar):
    # graph over labeled rooms + cores + public
    print('DOORS:')
    for d in layout['doors']:
        r=door_sides(layout,ar,d)
        if r is None:
            print('  !! door not on wall:', d); continue
        s1,s2,w=r
        def nm(s):
            if s is None: return 'UNLABELED'
            if s=='OUT': return 'OUTSIDE'
            return f"u{s.get('unit')}:{s['type']}"
        print(f"  {d['kind']:8s} w={d['width']} {nm(s1)} <-> {nm(s2)}  at={d['at']}")

def verify(layout, ar):
    print('--- VERIFY ---')
    # room counts
    from collections import defaultdict
    cnt=defaultdict(lambda: defaultdict(int))
    for p,lab in ar:
        if lab and lab.get('unit') is not None:
            cnt[lab['unit']][lab['type']]+=1
    for prog in data['programme']:
        u=prog['unit_index']; c=cnt[u]
        rooms=c['living']+c['bedroom']+0.5*c['kitchen']
        ok = abs(rooms-prog['rooms'])<1e-6
        print(f"unit{u}: living={c['living']} bed={c['bedroom']} kitchen={c['kitchen']} bath={c['bathroom']} -> rooms={rooms} target={prog['rooms']} {'OK' if ok else 'FAIL'}")
    # facade for habitable
    for p,lab in ar:
        if lab and lab['type'] in ('living','bedroom','kitchen'):
            if not p.buffer(0.02).intersects(BAND):
                print(f"  !! NO FACADE: unit{lab.get('unit')} {lab['type']} area={p.area:.2f}")
    # demising: unit rooms must not touch cores directly
    for p,lab in ar:
        if lab and lab.get('unit') is not None:
            for typ,cp in CORES:
                if p.distance(cp)<0.02:
                    print(f"  !! UNIT TOUCHES CORE (no wall): unit{lab['unit']} {lab['type']} vs {typ}")
    # connectivity graph
    nodes={}
    for i,(p,lab) in enumerate(ar):
        if lab: nodes[i]=lab
    adj=defaultdict(set)
    # open-plan (zero-thickness) adjacency
    for w in layout['walls']:
        if w['thickness']==0:
            ls=LineString(w['path'])
            for frac in (0.25,0.5,0.75):
                pt=ls.interpolate(frac,normalized=True)
                d=ls.distance(pt)
                # perpendicular
                seg=ls.interpolate(min(frac+0.01,1.0),normalized=True)
                dx,dy=seg.x-pt.x,seg.y-pt.y; L=math.hypot(dx,dy) or 1
                nx,ny=-dy/L,dx/L
                a=Point(pt.x+nx*0.05,pt.y+ny*0.05); b=Point(pt.x-nx*0.05,pt.y-ny*0.05)
                ia=ib=None
                for i,(p,lab) in enumerate(ar):
                    if lab:
                        if p.contains(a): ia=i
                        if p.contains(b): ib=i
                if ia is not None and ib is not None:
                    adj[ia].add(ib); adj[ib].add(ia)
    entrance_units=defaultdict(list)
    for d in layout['doors']:
        r=door_sides(layout,ar,d)
        if r is None:
            print('  !! door off wall', d); continue
        s1,s2,w=r
        def idx(s):
            if s is None: return 'UNLAB'
            if isinstance(s,dict) and s.get('type','').startswith('CORE_'): return s['type']
            if s=='OUT': return 'OUT'
            for i,(p,lab) in enumerate(ar):
                if lab is s: return i
            return '?'
        a,b=idx(s1),idx(s2)
        adj[a].add(b); adj[b].add(a)
        if d['kind']=='entrance':
            for s in (s1,s2):
                if isinstance(s,dict) and s.get('unit') is not None and not s.get('type','').startswith('CORE_'):
                    entrance_units[s['unit']].append((a,b))
    # BFS from public corridor / cores through each unit
    for prog in data['programme']:
        u=prog['unit_index']
        unit_nodes=[i for i,lab in nodes.items() if lab.get('unit')==u]
        # start from entrance unit-side node
        starts=set()
        for a,b in entrance_units.get(u,[]):
            for n in (a,b):
                if isinstance(n,int) and nodes.get(n,{}).get('unit')==u: starts.add(n)
        seen=set(starts); stack=list(starts)
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); stack.append(y)
        missing=[i for i in unit_nodes if i not in seen]
        ext = any((isinstance(n,str) and (n.startswith('CORE_') or n=='UNLAB')) or (isinstance(n,int) and nodes.get(n,{}).get('unit') is None) for n in seen)
        print(f"unit{u}: entrance={'yes' if starts else 'NO'} reachable={len(seen)&0xffff if False else len([i for i in seen if isinstance(i,int) and nodes.get(i,{}).get('unit')==u])}/{len(unit_nodes)} connects_public={ext} {'OK' if not missing and starts and ext else 'FAIL'}")
        for i in missing:
            print('   unreachable:', nodes[i])

def extra_checks(layout, ar):
    print('--- EXTRA ---')
    # open-plan walls must be within one unit
    for w in layout['walls']:
        if w['thickness']==0:
            ls=LineString(w['path'])
            us=set()
            for frac in (0.2,0.5,0.8):
                pt=ls.interpolate(frac,normalized=True)
                seg=ls.interpolate(min(frac+0.01,1),normalized=True)
                dx,dy=seg.x-pt.x,seg.y-pt.y; L=math.hypot(dx,dy) or 1
                nx,ny=-dy/L,dx/L
                for sgn in (1,-1):
                    q=Point(pt.x+sgn*nx*0.05,pt.y+sgn*ny*0.05)
                    for p,lab in ar:
                        if lab and p.contains(q): us.add(lab.get('unit'))
            if len(us)>1:
                print('  !! OPEN PLAN BETWEEN UNITS', us, w['path'])
    # different-unit rooms must not touch
    labs=[(p,lab) for p,lab in ar if lab and lab.get('unit') is not None]
    for i in range(len(labs)):
        for j in range(i+1,len(labs)):
            p,li=labs[i]; q,lj=labs[j]
            if li['unit']!=lj['unit'] and p.distance(q)<0.05:
                print('  !! UNITS TOUCH (no demising wall):', li['unit'],li['type'],'/',lj['unit'],lj['type'])
    # door opening fits within wall segment
    for d in layout['doors']:
        pt=Point(d['at']); best=None; bd=1e9
        for w in layout['walls']:
            ls=LineString(w['path']); dd=ls.distance(pt)
            if dd<bd: bd=dd; best=w
        ls=LineString(best['path'])
        proj=ls.project(pt)
        if proj-d['width']/2 < -0.02 or proj+d['width']/2 > ls.length+0.02:
            print('  !! DOOR OVERFLOWS WALL:', d, 'proj',round(proj,2),'len',round(ls.length,2))
    print('extra done')

if __name__=='__main__':
    import sys
    design=json.load(open(sys.argv[1]))
    layout=build(design)
    ar,ua,unl=report(layout)
    connectivity(layout,ar)
    verify(layout,ar)
    extra_checks(layout,ar)
    json.dump(layout, open('/home/agent/work/layout.json','w'))
