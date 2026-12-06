import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

d=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(d['outline']); CORES=[Polygon(c['polygon']) for c in d['cores']]
FAC=lay['facade']
facband=OUT.difference(OUT.buffer(-FAC))
walls=[(LineString(w['path']),w['thickness']) for w in lay['walls']]
solid=unary_union([facband]+CORES+[ln.buffer(t/2,cap_style=2,join_style=2) for ln,t in walls if t>0])
free=OUT.difference(solid)
comps=[g for g in getattr(free,'geoms',[free]) if g.geom_type=='Polygon' and g.area>1e-6]
# split by zero-thickness walls
zero=[ln for ln,t in walls if t==0]
def split_all(poly):
    parts=[poly]
    for ln in zero:
        np=[]
        for p in parts:
            if p.intersects(ln):
                try:
                    r=split(p,ln)
                    np+=[g for g in r.geoms if g.geom_type=='Polygon' and g.area>1e-6]
                except Exception:
                    np.append(p)
            else: np.append(p)
        parts=np
    return parts
comps=[p for c in comps for p in split_all(c)]
# assign labels
labels=lay['labels']
assigned=[]; unused=[]
for c in comps:
    hit=None
    for lb in labels:
        if c.contains(Point(lb['at'])):
            hit=lb; break
    if hit: assigned.append((c,hit))
    else: unused.append(c)
print('=== spaces ===')
unit_area={}; unit_rooms={}
for c,lb in sorted(assigned,key=lambda x:(x[1].get('unit',-1),x[1]['type'])):
    u=lb.get('unit'); t=lb['type']
    print(f"u{u} {t:10s} area={c.area:6.2f}  at={lb['at']}")
    if u is not None:
        if t!='balcony': unit_area[u]=unit_area.get(u,0)+c.area
        unit_rooms.setdefault(u,[]).append(t)
print('unused pieces:',len(unused),'total unused area',round(sum(c.area for c in unused),2))
for c in unused:
    if c.area>0.3: print('  unused',round(c.area,2),'centroid',[round(c.centroid.x,2),round(c.centroid.y,2)])
print('=== unit net areas / room counts ===')
prog={p['unit_index']:p for p in d['programme']}
for u in sorted(unit_area):
    rooms=unit_rooms[u]
    n=rooms.count('bedroom')+rooms.count('living')+0.5*rooms.count('kitchen')
    tgt=prog[u]['net_area']; dev=(unit_area[u]-tgt)/tgt*100
    print(f"u{u}: net={unit_area[u]:.2f} target={tgt} dev={dev:+.1f}%  rooms={n} (need {prog[u]['rooms']})  baths={rooms.count('bathroom')} kit={rooms.count('kitchen')} liv={rooms.count('living')}")
# coverage
covered=unary_union([c for c,_ in assigned]+[c for c in unused]+CORES+[solid])
cov=OUT.intersection(covered).area/OUT.area
print('coverage frac',round(cov,4))
# public corridor area
pub=sum(c.area for c,lb in assigned if lb['type']=='corridor' and lb.get('unit') is None)
print('public corridor area',round(pub,2),'limit',round(0.087*d['plate_area'],2))

# ---- adjacency via doors ----
def wall_dir_at(pt):
    best=None;bd=1e9
    for ln,t in walls:
        dd=ln.distance(Point(pt))
        if dd<bd: bd=dd;best=ln
    if best is None: return (1,0)
    # nearest segment
    coords=list(best.coords); bp=None;bd2=1e9
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b]); pr=seg.interpolate(seg.project(Point(pt)))
        dd=pr.distance(Point(pt))
        if dd<bd2: bd2=dd;bp=(a,b)
    a,b=bp; v=(b[0]-a[0],b[1]-a[1]); L=math.hypot(*v)
    return (v[0]/L,v[1]/L)
def door_rect(dr):
    pt=Point(dr['at']); v=wall_dir_at(dr['at']); w=dr['width']
    n=(-v[1],v[0]); t=0.4
    p=dr['at']
    corners=[(p[0]+v[0]*w/2+n[0]*t/2,p[1]+v[1]*w/2+n[1]*t/2),
             (p[0]+v[0]*w/2-n[0]*t/2,p[1]+v[1]*w/2-n[1]*t/2),
             (p[0]-v[0]*w/2-n[0]*t/2,p[1]-v[1]*w/2-n[1]*t/2),
             (p[0]-v[0]*w/2+n[0]*t/2,p[1]-v[1]*w/2+n[1]*t/2)]
    return Polygon(corners)
idx={id(c):i for i,(c,lb) in enumerate(assigned)}
adj={i:set() for i in range(len(assigned))}
def comp_at(poly):
    res=[]
    for i,(c,lb) in enumerate(assigned):
        if c.intersects(poly): res.append(i)
    return res
for dr in lay['doors']:
    r=door_rect(dr)
    cs=comp_at(r.buffer(0.02))
    for a in cs:
        for b in cs:
            if a!=b: adj[a].add(b)
# open connections (zero walls)
for ln in zero:
    cs=comp_at(ln.buffer(0.03))
    for a in cs:
        for b in cs:
            if a!=b: adj[a].add(b)
# unit connectivity
print('=== connectivity / access ===')
for u in sorted(unit_area):
    ids=[i for i,(c,lb) in enumerate(assigned) if lb.get('unit')==u and lb['type']!='balcony']
    # include balcony for connectivity
    idsb=[i for i,(c,lb) in enumerate(assigned) if lb.get('unit')==u]
    seen=set(); stack=[idsb[0]]
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x)
        for y in adj[x]:
            if y in idsb and y not in seen: stack.append(y)
    miss=[assigned[i][1] for i in idsb if i not in seen]
    print(f"u{u}: rooms={len(idsb)} connected={len(seen)==len(idsb)}", ('' if not miss else f'MISSING {miss}'))
    ent=[dr for dr in lay['doors'] if dr['kind']=='entrance' and any(assigned[i][1].get('unit')==u for i in comp_at(door_rect(dr).buffer(0.02)))]
    print(f"   entrance doors touching u{u}: {len(ent)}")

# SVG render
def svg():
    minx,miny,maxx,maxy=OUT.bounds
    sc=22; W=(maxx-minx)*sc+40; H=(maxy-miny)*sc+40
    def X(p): return ((p[0]-minx)*sc+20, (maxy-p[1])*sc+20)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
    s.append(f'<rect width="{W}" height="{H}" fill="white"/>')
    def poly(pts,fill,stroke='none',sw=0,op=1):
        pp=' '.join(f'{X(p)[0]:.1f},{X(p)[1]:.1f}' for p in pts)
        s.append(f'<polygon points="{pp}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
    poly(list(OUT.exterior.coords),'#eee','#000',1)
    for c in CORES: poly(list(c.exterior.coords),'#999')
    cols={'living':'#cfe8cf','bedroom':'#cfe0f5','kitchen':'#f5e6c8','bathroom':'#e8d0f0','corridor':'#f5f0b0','storeroom':'#ddd','balcony':'#d0f0f0'}
    for c,lb in assigned:
        col=cols.get(lb['type'],'#fff')
        poly(list(c.exterior.coords),col,'#333',0.5)
        cx,cy=X((c.centroid.x,c.centroid.y))
        u=lb.get('unit','')
        s.append(f'<text x="{cx:.0f}" y="{cy:.0f}" font-size="9" text-anchor="middle">{lb["type"][:4]}{u}</text>')
    for c in unused:
        poly(list(c.exterior.coords),'#ffcccc','#f00',0.5)
    for ln,t in walls:
        if t>0:
            pp=' '.join(f'{X(p)[0]:.1f},{X(p)[1]:.1f}' for p in ln.coords)
            s.append(f'<polyline points="{pp}" fill="none" stroke="#000" stroke-width="{max(t*sc,1):.1f}"/>')
    for dr in lay['doors']:
        cx,cy=X(dr['at']); col='#0a0' if dr['kind']=='entrance' else '#a00'
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="{col}"/>')
    s.append('</svg>')
    open('/home/agent/work/layout.svg','w').write('\n'.join(s))
svg()
print('svg written')
