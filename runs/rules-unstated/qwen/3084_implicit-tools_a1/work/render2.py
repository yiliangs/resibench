import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data=json.load(open('input.json')); lay=json.load(open('layout.json'))
outline=Polygon(data['outline']);cores=[Polygon(c['polygon']) for c in data['cores']]
FAC=lay['facade']
def band(p,t):
    ls=LineString(p);return ls.buffer(0.0001) if t==0 else ls.buffer(t/2,cap_style=2,join_style=2)
facband=outline.difference(outline.buffer(-FAC))
wb=unary_union([band(w['path'],w['thickness']) for w in lay['walls']])
free=outline.difference(unary_union([facband,wb,unary_union(cores)]))
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
col={'living':'#bfe3bf','kitchen':'#ffe6a8','bedroom':'#c4d8f2','bathroom':'#e2cdf0','corridor':'#f2f2d8','storeroom':'#dcdcdc'}
fig,ax=plt.subplots(figsize=(16,12))
def plot(g,fc,ec='none',lw=0):
    xs,ys=g.exterior.xy;ax.fill(xs,ys,facecolor=fc,edgecolor=ec,linewidth=lw)
plot(outline,'#ffffff')
# facade band as ring: fill exterior then fill hole white
xs,ys=facband.exterior.xy;ax.fill(xs,ys,facecolor='#333333')
for h in facband.interiors:
    xs,ys=h.xy;ax.fill(xs,ys,facecolor='#ffffff')
for c in cells:
    lab=None
    for l in lay['labels']:
        if c.contains(Point(l['at'])):lab=l;break
    fc=col.get(lab['type'],'#ff9999') if lab else '#ff9999'
    plot(c,fc,'#888',0.5)
for core in cores:plot(core,'#777777')
for w in lay['walls']:
    if w['thickness']>0:
        b=band(w['path'],w['thickness'])
        for g in (b.geoms if hasattr(b,'geoms') else [b]):
            xs,ys=g.exterior.xy;ax.fill(xs,ys,facecolor='#222222')
            for h in g.interiors:
                xs,ys=h.xy;ax.fill(xs,ys,facecolor='#777777')
for dr in lay['doors']:
    ax.plot(*dr['at'],'o',color='red' if dr['kind']=='entrance' else 'blue',ms=6)
for l in lay['labels']:
    ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),ha='center',va='center',fontsize=8)
ax.set_xlim(-1,32);ax.set_ylim(-1,24);ax.set_aspect('equal');ax.invert_yaxis();ax.axis('off')
plt.tight_layout();plt.savefig('plan_world.png',dpi=110);print('ok',len(cells))
