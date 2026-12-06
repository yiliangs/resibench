import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
o=Polygon(inp['outline']); FAC=lay['facade']
it=o.buffer(-FAC,join_style=2)
cores=[Polygon(c['polygon']) for c in inp['cores']]
walls=lay['walls']; labels=lay['labels']; doors=lay['doors']
wps=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in walls if w['thickness']>0]
zero=[LineString(w['path']) for w in walls if w['thickness']==0]
obs=unary_union(wps+cores).buffer(0.03).buffer(-0.03)
free=it.difference(obs)
for z in zero: free=free.difference(z.buffer(0.03,cap_style=2))
faces=[g for g in free.geoms if g.area>0.05]

ok=True
# labels
face_of={}
for lb in labels:
    p=Point(lb['at']); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if len(hit)!=1: print('BAD LABEL',lb); ok=False; continue
    face_of[id(lb)]=hit[0]
    # clear of wall bands
    if unary_union(wps).contains(p): print('LABEL IN WALL',lb); ok=False
print('labels:',len(labels),'all placed:',len(face_of)==len(labels))

# doors on wall + width
for d in doors:
    p=Point(d['at']); best=None
    for w in walls:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<w['thickness']/2+0.03 and (best is None or dd<best[0]): best=(dd,ls,w['thickness'])
    if best is None: print('DOOR OFF WALL',d); ok=False
print('doors:',len(doors))

# room counts & net area per unit
from collections import defaultdict
rooms=defaultdict(list); net=defaultdict(float)
for lb in labels:
    u=lb.get('unit')
    if u is None: continue
    a=faces[face_of[id(lb)]].area
    rooms[u].append(lb['type'])
    if lb['type']!='balcony': net[u]+=a
for pr in inp['programme']:
    u=pr['unit_index']; r=rooms[u]
    nrooms=r.count('living')+r.count('bedroom')+0.5*r.count('kitchen')
    print('unit %d rooms=%.1f (need %.1f) net=%.2f (target %d) types=%s'%(u,nrooms,pr['rooms'],net[u],pr['net_area'],sorted(r)))
    if abs(nrooms-pr['rooms'])>0.01: print('  ROOM COUNT MISMATCH'); ok=False
    if not any(t=='entrance' for t in []): pass
# entrance per unit
ent=defaultdict(int)
for d in doors:
    if d['kind']=='entrance':
        # find which unit side: nearest label unit
        p=Point(d['at'])
        # determine unit by adjacent face via small offset both sides
        ent['total']+=1
print('entrance doors:',ent['total'],'(need >=4)')

# core intrusion check: wall bands should not cover core interior deeply
for i,c in enumerate(cores):
    intr=unary_union(wps).intersection(c).area
    print('core %d wall overlap area %.3f (edge bands ok)'%(i,intr))

# internal connectivity per unit (cut doors, restrict to unit faces + check entrance)
def door_rect(d):
    p=Point(d['at']); best=None
    for w in walls:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<w['thickness']/2+0.03 and (best is None or dd<best[0]): best=(dd,ls,w['thickness'])
    if best is None: return None
    dd,ls,t=best; s=ls.project(p)
    a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    ang=math.degrees(math.atan2(b.y-a.y,b.x-a.x))
    r=box(-d['width']/2,-(t/2+0.08),d['width']/2,t/2+0.08)
    r=affinity.rotate(r,ang,origin=(0,0)); r=affinity.translate(r,p.x,p.y)
    return r
cuts=[door_rect(d) for d in doors]; cuts=[c for c in cuts if c]
conn=it.difference(unary_union(wps+cores).difference(unary_union(cuts)))
comps=list(conn.geoms) if conn.geom_type=='MultiPolygon' else [conn]
for u in range(inp['units']):
    pts=[Point(lb['at']) for lb in labels if lb.get('unit')==u]
    cs=[i for i,c in enumerate(comps) if any(c.contains(p) for p in pts)]
    # all unit rooms should be in comps that also touch an entrance door
    print('unit %d rooms in %d circulation comp(s)'%(u,len(set(cs))))
print('VALID' if ok else 'ISSUES FOUND')
