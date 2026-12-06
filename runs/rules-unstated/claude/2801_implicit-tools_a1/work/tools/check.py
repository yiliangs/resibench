import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=json.load(open('/home/agent/work/input.json'))
o=json.load(open('/home/agent/work/layout.json'))
O=Polygon(d['outline']); F=o['facade']
inner=O.buffer(-F,join_style=2)
band=O.difference(inner)
wg=[]
for w in o['walls']:
    if w['thickness']>0:
        wg.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
WU=unary_union(wg)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
free=inner.difference(WU).difference(cores)
# zero walls split
zl=[LineString(w['path']) for w in o['walls'] if w['thickness']==0]
from shapely.ops import split
geoms=list(getattr(free,'geoms',[free]))
for z in zl:
    ng=[]
    for gm in geoms:
        if gm.intersects(z):
            ng+=list(split(gm,z.buffer(0) if False else z).geoms)
        else: ng.append(gm)
    geoms=ng
rooms=[]
unlab=0
for gm in geoms:
    labs=[l for l in o['labels'] if gm.contains(Point(l['at']))]
    if len(labs)!=1:
        if gm.area>0.05: print("space area %.2f labels %d"%(gm.area,len(labs)), [round(v,2) for v in gm.representative_point().coords[0]], [ (l['type'],l.get('unit')) for l in labs])
        if not labs: unlab+=gm.area
    for l in labs[:1]:
        rooms.append((l,gm))
for l in o['labels']:
    if not any(gm.contains(Point(l['at'])) for gm in geoms): print("label in wall:",l)
units={}
for l,gm in rooms:
    units.setdefault(l.get('unit'),[]).append((l['type'],round(gm.area,1)))
for k,v in units.items():
    print(k, round(sum(a for _,a in v),1), v)
cov=(O.area-unlab)/O.area
print("coverage",cov, "unlabeled",unlab)
# doors: find the two rooms on either side
for dr in o['doors']:
    p=Point(dr['at'])
    near=[ (l['type'],l.get('unit')) for l,gm in rooms if gm.distance(p)<0.4]
    print(dr['kind'],dr['at'],near)
fig,ax=plt.subplots(figsize=(10,22))
def pp(g,**k):
    for gg in getattr(g,'geoms',[g]):
        if gg.geom_type=='Polygon':
            x,y=gg.exterior.xy; ax.fill(x,y,**k)
pp(band,color='k'); pp(WU,color='gray'); pp(cores,color='red')
cols={0:'#fdd',1:'#dfd',2:'#ddf',3:'#ffd',None:'#ccc'}
for l,gm in rooms:
    pp(gm,color=cols[l.get('unit')],alpha=0.9)
    x,y=gm.representative_point().coords[0]
    ax.text(x,y,"%s\n%.1f"%(l['type'][:4],gm.area),fontsize=7,ha='center')
for dr in o['doors']:
    ax.plot(*dr['at'],'o',color='blue' if dr['kind']=='room' else 'orange',ms=5)
ax.set_aspect('equal'); plt.savefig('/home/agent/work/plan.png',dpi=70,bbox_inches='tight')
