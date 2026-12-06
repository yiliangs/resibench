import json,sys
sys.path.insert(0,'/home/agent/work/s')
from conv import convert
from rot import toL
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString
from shapely.ops import transform
L=json.load(open(sys.argv[1]))
rooms,polys,WU,C,O,I=convert(L,False)
T=lambda g: transform(lambda x,y,z=None: tuple(zip(*[toL(p) for p in zip(x,y)])) ,g)
fig,ax=plt.subplots(figsize=(40,17))
cols=['#f4a','#4af','#af4','#fa4','#a4f','#ccc']
def fill(g,**k):
    gs=g.geoms if hasattr(g,'geoms') else [g]
    for p in gs:
        if p.geom_type=='Polygon': ax.fill(*T(p).exterior.xy,**k)
fill(O,color='#333');fill(I,color='white')
for r in rooms:
    u=r.get('unit',5); fill(r['poly'],color=cols[u],alpha=.35 if r['type']!='balcony' else .15)
    c=T(r['poly']).representative_point()
    ax.text(c.x,c.y,f"{r['type'][:4]}{u if u!=5 else ''}\n{r['area']:.1f}",ha='center',va='center',fontsize=9)
for wg in [__import__("shapely.geometry",fromlist=["LineString"]).LineString(x["path"]).buffer(x["thickness"]/2,cap_style=2,join_style=2) for x in L["walls"] if x["thickness"]>0]: fill(wg,color="#555")
fill(C,color='r',alpha=.6)
for d in L['doors']:
    p=toL(d['at']);ax.plot(*p,'o',color='g' if d['kind']=='room' else 'm',ms=7)
ax.set_aspect('equal');ax.set_xticks(range(-2,52));ax.set_yticks(range(4,27));ax.grid(lw=.2)
plt.savefig(sys.argv[2],dpi=45,bbox_inches='tight')
