import json,math,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import shapely
sys.path.insert(0,'/home/agent/work/tools')
from png import write_png
d=json.load(open('/home/agent/work/inp.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(d['outline'])
fac=lay['facade']
inner=outline.buffer(-fac,join_style=2)
band=outline.difference(inner)
cores=[]
for k in d['cores']:
    pg=k['polygon']; ex=pg['exterior'] if isinstance(pg,dict) else pg
    cores.append((k['type'],Polygon(ex)))
coreU=unary_union([c for _,c in cores])
wg=[];zl=[]
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wg.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
wallU=unary_union(wg)
free=inner.difference(wallU).difference(coreU)
lines=unary_union([free.boundary]+zl)
polys=[p for p in polygonize(lines) if free.contains(p.representative_point())]
print('spaces',len(polys))
# labels
lab={}
for i,l in enumerate(lay['labels']):
    pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if len(hit)!=1: print('LABEL MISS',l,hit); continue
    j=hit[0]
    if j in lab: print('DUP label',l,lay['labels'][lab[j]])
    lab[j]=i
units={}
for j,i in lab.items():
    l=lay['labels'][i]; p=polys[j]
    u=l.get('unit','pub')
    units.setdefault(u,[]).append((l['type'],round(p.area,2),j))
    if u!='pub':
        dc=p.distance(coreU)
        if dc<0.005: print('TOUCH CORE',u,l['type'],dc)
    win=p.buffer(0.02).intersects(band)
    if l['type'] in('living','bedroom','kitchen') and not win: print('NO WINDOW',u,l['type'])
tgt={p['unit_index']:p['net_area'] for p in d['programme']}
for u,rs in sorted(units.items(),key=lambda x:str(x[0])):
    tot=sum(a for _,a,_ in rs)
    print(u,round(tot,1),tgt.get(u),[(t,a) for t,a,_ in rs])
unl=[p.area for j,p in enumerate(polys) if j not in lab]
print('unlabelled',len(unl),round(sum(unl),2),sorted([round(a,2) for a in unl])[-6:])
# doors
adj={}
def space_at(pt):
    for j,p in enumerate(polys):
        if p.contains(pt): return j
    return None
for dr in lay['doors']:
    pt=Point(dr['at']); best=None
    for w in lay['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        if ls.distance(pt)<0.03:
            best=w;break
    if best is None: print('DOOR not on wall',dr);continue
    ls=LineString(best['path']); s=ls.project(pt); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=best['thickness']/2+0.06
    s1=space_at(Point(pt.x+nx*off,pt.y+ny*off)); s2=space_at(Point(pt.x-nx*off,pt.y-ny*off))
    # check door span fits
    ok=True
    for k in(-1,1):
        q=ls.interpolate(s+k*dr['width']/2)
        for sg in(1,-1):
            qq=Point(q.x+sg*nx*off,q.y+sg*ny*off)
            if space_at(qq) not in (s1,s2): ok=False
    def nm(j): 
        if j is None: return None
        i=lab.get(j); 
        if i is None: return 'UNL%d'%j
        l=lay['labels'][i]; return '%s:%s'%(l.get('unit','pub'),l['type'])
    print('door',dr['kind'],nm(s1),'<->',nm(s2),'' if ok else 'SPAN-BAD')
# render
from shapely import affinity
import math as _m
_A=_m.atan2(8.9,10.61)
R=lambda g: affinity.rotate(g,-_A,origin=(0,0),use_radians=True)
outline=R(outline);band=R(band);wallU=R(wallU);polys=[R(p) for p in polys];cores=[(t,R(c)) for t,c in cores]
from shapely.geometry import Point as _P
Pt=lambda xy: R(_P(xy))

xs,ys=outline.exterior.xy
mnx,mny,mxx,mxy=outline.bounds
sc=30
W_=int((mxx-mnx)*sc)+20;H_=int((mxy-mny)*sc)+20
gx,gy=np.meshgrid(np.arange(W_),np.arange(H_))
X=(gx-10)/sc+mnx;Y=mxy-(gy-10)/sc
img=np.full((H_,W_,3),255,np.uint8)
def paint(g,col):
    m=shapely.contains_xy(g,X,Y); img[m]=col
cols={0:(255,200,200),1:(200,255,200),2:(200,200,255),3:(255,240,170),'pub':(220,220,220)}
tcol={'bathroom':-60,'corridor':-30,'storeroom':-80,'kitchen':-15}
for j,p in enumerate(polys):
    if j in lab:
        l=lay['labels'][lab[j]]; c=np.array(cols[l.get('unit','pub')])+tcol.get(l['type'],0)
        paint(p,np.clip(c,0,255))
    else: paint(p,(255,0,255))
paint(band,(60,60,60)); paint(wallU,(0,0,0))
for t,c in cores: paint(c,(120,60,0) if t!='shaft' else (0,150,150))
for dr in lay['doors']:
    paint(Pt(dr['at']).buffer(dr['width']/2),(255,0,0) if dr['kind']=='entrance' else (0,180,0))
for l in lay['labels']:
    paint(Pt(l['at']).buffer(0.12),(0,0,255))
write_png('/home/agent/work/tools/plan.png',img)
for w in lay['walls']:
    if w['thickness']==0: continue
    g=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
    ov=g.intersection(coreU).area
    if ov>1e-4: print('wall overlaps core',round(ov,4),w['path'][:2])
