import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import get_parts
from collections import defaultdict
inp=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline']); cores=[Polygon(c['polygon']) for c in inp['cores']]
FAC=L['facade']
inner=outline.buffer(-FAC)
bands=[]
for w in L['walls']:
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2))
space=inner.difference(unary_union(bands))
for c in cores: space=space.difference(c)
parts=[g for g in get_parts(space) if g.geom_type=='Polygon' and g.area>0.05]
labels=L['labels']
def lab_at(f):
    for lab in labels:
        if f.contains(Point(lab['at'])): return lab
    return None
areas=defaultdict(float); cnt=defaultdict(lambda:defaultdict(int)); finfo=[]
for f in parts:
    lab=lab_at(f)
    if lab is None: continue
    u=lab.get('unit'); finfo.append((lab,f.area,f))
    if u is not None: areas[u]+=f.area; cnt[u][lab['type']]+=1
tg={0:100,1:101,2:111,3:111,4:76,5:77}
for u in sorted(tg): print('unit',u,'%.1f'%areas[u],'tgt',tg[u],'%+.1f'%(areas[u]-tg[u]),dict(cnt[u]))
# doors: opening rect bridges components
def wall_dir(p):
    best=None;bd=1e9
    for w in L['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); d=ls.distance(Point(p))
        if d<bd: bd=d;best=w
    if best is None or bd>0.1: return None
    a,b=best['path']; vx,vy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(vx,vy)
    return (vx/Ln,vy/Ln),best['thickness']
g=defaultdict(set); bad=[]
fl=[f for lab,a,f in finfo]
for dr in L['doors']:
    p=dr['at']; wd=wall_dir(p)
    if wd is None: bad.append(dr); continue
    (ux,uy),th=wd; nx,ny=-uy,ux; w=dr['width']
    # opening rectangle along wall dir, across thickness
    cx,cy=p
    rect=Polygon([(cx-ux*w/2-nx*(th/2+0.12),cy-uy*w/2-ny*(th/2+0.12)),
                  (cx+ux*w/2-nx*(th/2+0.12),cy+uy*w/2-ny*(th/2+0.12)),
                  (cx+ux*w/2+nx*(th/2+0.12),cy+uy*w/2+ny*(th/2+0.12)),
                  (cx-ux*w/2+nx*(th/2+0.12),cy-uy*w/2+ny*(th/2+0.12))])
    touch=[i for i,f in enumerate(fl) if f.intersection(rect).area>0.005]
    for i in touch:
        for j in touch:
            if i!=j: g[i].add(j); g[j].add(i)
print('doors not on wall:',bad)
pub=[i for i,(lab,a,f) in enumerate(finfo) if lab['type']=='corridor' and 'unit' not in lab]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in g[x]:
        if y not in seen: seen.add(y); st.append(y)
unreach=[finfo[i][0] for i in range(len(fl)) if i not in seen]
print('unreachable:',unreach)
print('components',len(parts),'labelled',len(finfo))
# walls inside outline
wo=[i for i,w in enumerate(L['walls']) if not outline.buffer(0.02).contains(LineString(w['path']))]
print('walls outside:',wo)
