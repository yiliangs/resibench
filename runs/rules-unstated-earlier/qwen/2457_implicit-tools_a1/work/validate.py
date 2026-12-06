import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import build as b

out=json.load(open('/home/agent/work/layout.json'))
R=b.R
def tf(p): return np.array(p)@R.T
walls=[( [tuple(tf(p)) for p in w['path']], w['thickness']) for w in out['walls']]
labels=[(tuple(tf(l['at'])), l['type'], l.get('unit')) for l in out['labels']]
doors=[(tuple(tf(d['at'])), d['width'], d['kind']) for d in out['doors']]
def band(p,t): return LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p)
bands=unary_union([band(p,t) for p,t in walls if t>0])
free=b.interior.difference(bands).difference(b.cores_union)
regs=b.regions(free)
def reg(pt):
    for r in regs:
        if r.contains(Point(pt)): return r
    return None
# labels clear
bad=[l for l in labels if reg(l[0]) is None]
print('labels not in free:',bad)
# doors on a wall
for pt,w,k in doors:
    on=any(band(p,t).distance(Point(pt))<0.06 for p,t in walls if t>0)
    if not on: print('DOOR NOT ON WALL',pt,k)
# unit nets
nets={}
for pt,t,u in labels:
    if u is None: continue
    r=reg(pt); nets[u]=nets.get(u,0)+ (r.area if r else 0)
print('nets',{k:round(v,2) for k,v in nets.items()})
# entrance connectivity: open only entrance doors
erects=[]
for pt,w,k in doors:
    if k!='entrance': continue
    x,y=pt; horiz=False
    for p,t in walls:
        if t==0: continue
        for i in range(len(p)-1):
            a=np.array(p[i]); c=np.array(p[i+1]); seg=LineString([a,c])
            if seg.distance(Point(pt))<t/2+0.02:
                d=c-a
                if abs(d[0])>abs(d[1]): horiz=True
    erects.append(box(x-w/2,y-0.3,x+w/2,y+0.3) if horiz else box(x-0.3,y-w/2,x+0.3,y+w/2))
bo=bands.difference(unary_union(erects))
fo=b.interior.difference(bo).difference(b.cores_union)
oregs=b.regions(fo)
def rego(pt):
    for r in oregs:
        if r.contains(Point(pt)): return r
    return None
cor=rego((18.9,9.35))
for u in range(4):
    hall=[pt for pt,t,uu in labels if uu==u and t=='corridor'][0]
    print('unit',u,'hall connected to public corridor via entrance:', rego(hall) is cor)
print('public corridor touches staircase:', cor.distance(b.cores_uv[4])<0.06)
# demising: different units must be separate regions (closed)
for u in range(4):
    pts=[pt for pt,t,uu in labels if uu==u]
    rs=set(id(reg(pt)) for pt in pts)
    # rooms of a unit may be multiple regions (closed) - fine; check no region shared across units
print('total free area',round(free.area,2),'unused',round(free.area-sum(nets.values())-cor.area if cor else 0,2))
# bounds check
allpts=[p for w in out['walls'] for p in w['path']]+[l['at'] for l in out['labels']]+[d['at'] for d in out['doors']]
print('coord range x',min(p[0] for p in allpts),max(p[0] for p in allpts),'y',min(p[1] for p in allpts),max(p[1] for p in allpts))
print('facade',out['facade'],'walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
