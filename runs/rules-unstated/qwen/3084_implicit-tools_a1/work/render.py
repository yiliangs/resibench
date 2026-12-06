import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data=json.load(open('input.json')); lay=json.load(open('layout.json'))
p0=np.array([0.,12.52]);p1=np.array([17.12,19.78]);d=p1-p0;d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
origin=np.array([4.79,0.]);R=np.array([d,n])
def tl(pts):return (np.array(pts)-origin)@R.T
outline=Polygon(tl(data['outline']));cores=[Polygon(tl(c['polygon'])) for c in data['cores']]
FAC=lay['facade']
def band(p,t):
    ls=LineString(p);return ls.buffer(0.0001) if t==0 else ls.buffer(t/2,cap_style=2,join_style=2)
facband=outline.difference(outline.buffer(-FAC))
wb=unary_union([band(w['path'],w['thickness']) for w in lay['walls']])
free=outline.difference(unary_union([facband,wb,unary_union(cores)]))
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
col={'living':'#bfe3bf','kitchen':'#ffe6a8','bedroom':'#c4d8f2','bathroom':'#e2cdf0','corridor':'#f2f2d8','storeroom':'#dcdcdc'}
fig,ax=plt.subplots(figsize=(16,11))
def plot(g,fc,ec='none',lw=0):
    for ring in [g.exterior]+list(g.interiors):
        ax.add_patch(MP(np.array(ring.coords),closed=True,facecolor=fc,edgecolor=ec,linewidth=lw))
plot(outline,'#f7f7f7')
plot(facband,'#333333')
for c in cells:
    lab=None
    for l in lay['labels']:
        if c.contains(Point(tl([l['at']])[0])):lab=l;break
    fc=col.get(lab['type'],'#ffcccc') if lab else '#ffcccc'
    plot(c,fc,'#999',0.4)
for core in cores:plot(core,'#777777')
for w in lay['walls']:
    if w['thickness']>0:plot(band(tl(w['path']),w['thickness']),'#222222')
for dr in lay['doors']:
    x,y=tl([dr['at']])[0];ax.plot(x,y,'o',color='red' if dr['kind']=='entrance' else 'blue',ms=5)
for l in lay['labels']:
    x,y=tl([l['at']])[0];ax.text(x,y,l['type'][:4]+str(l.get('unit','')),ha='center',va='center',fontsize=7)
ax.set_xlim(-1,28);ax.set_ylim(-7,17);ax.set_aspect('equal');ax.axis('off')
plt.tight_layout();plt.savefig('plan_local.png',dpi=110);print('ok')
