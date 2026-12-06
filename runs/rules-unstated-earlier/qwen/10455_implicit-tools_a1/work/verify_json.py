import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import geom

L=json.load(open('/home/agent/work/layout.json'))
FAC=L['facade']
OUT=geom.OUTLINE
CORES=[p for t,p in geom.CORES]
INTERIOR=OUT.buffer(-FAC,join_style=2)
walls=[(w['path'],w['thickness']) for w in L['walls']]
labels=[(l['at'],l['type'],l.get('unit')) for l in L['labels']]
doors=[(d['at'],d['width'],d['kind']) for d in L['doors']]

# closed-door faces
region=INTERIOR.difference(unary_union(CORES))
for path,th in walls:
    if th<=0: continue
    region=region.difference(LineString(path).buffer(th/2,cap_style=2,join_style=2))
for path,th in walls:
    if th<=0:
        region=region.difference(LineString(path).buffer(0.0005))
parts=[]
def collect(g):
    if g.geom_type=='Polygon':
        if g.area>0.05: parts.append(g)
    elif hasattr(g,'geoms'):
        for s in g.geoms: collect(s)
collect(region)
def fid(pt):
    p=Point(pt)
    for i,f in enumerate(parts):
        if f.covers(p): return i
    return None

TARGET={0:106,1:113,2:108,3:78,4:79,5:114}
ROOMS={0:4.5,1:5.5,2:4.5,3:3.5,4:3.5,5:5.5}
net={u:0.0 for u in TARGET}
cnt={u:{'bedroom':0,'living':0,'kitchen':0} for u in TARGET}
noface=[]
for at,typ,uid in labels:
    fi=fid(at)
    if fi is None: noface.append((at,typ,uid)); continue
    a=parts[fi].area
    if uid is not None:
        net[uid]+=a
        if typ in cnt[uid]: cnt[uid][typ]+=1
print('labels with no face:',noface)
print('--- net (from exported JSON) ---')
for u in sorted(TARGET):
    rc=cnt[u]['living']+cnt[u]['bedroom']+0.5*cnt[u]['kitchen']
    print(f'unit{u}: net {net[u]:7.2f} target {TARGET[u]} diff {net[u]-TARGET[u]:+6.2f} | rooms conv {rc} (want {ROOMS[u]}) bed{cnt[u]["bedroom"]} liv{cnt[u]["living"]} kit{cnt[u]["kitchen"]}')
print('total net',round(sum(net.values()),2))

# labels clear of walls/facade: already fid found means inside a face (clear). check no label inside wall buffer
wp=unary_union([LineString(p).buffer(t/2,cap_style=2) for p,t in walls if t>0])
bad=[(at,typ) for at,typ,uid in labels if wp.covers(Point(at)) or not INTERIOR.covers(Point(at))]
print('labels inside wall/outside interior:',bad)

# doors on a wall centerline (within th/2 of some wall) and inside outline
dw=[]
for at,w,kind in doors:
    pt=Point(at)
    on=any(LineString(p).distance(pt)<=max(t/2,0.02)+0.03 for p,t in walls)
    if not on: dw.append((at,kind))
print('doors not on a wall:',dw)
print('num walls',len(walls),'labels',len(labels),'doors',len(doors))
# coordinate precision check
mx=0
for w in L['walls']:
    for x,y in w['path']:
        mx=max(mx,abs(x-round(x,2)),abs(y-round(y,2)))
print('max coord deviation from 2dp:',mx)
