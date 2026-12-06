import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from inp import *
from shapely.geometry import Polygon, LineString, Point
d=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(12,12))
x,y=Polygon(outline).exterior.xy; ax.plot(x,y,'k')
for c in cores:
    x,y=Polygon(c['polygon']).exterior.xy; ax.fill(x,y,color='grey')
for w in d['walls']:
    g=LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=2,join_style=2)
    x,y=g.exterior.xy; ax.fill(x,y,color='k' if w['thickness'] else 'r')
for l in d['labels']:
    ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8,ha='center')
for dd in d['doors']:
    ax.plot(*dd['at'],'o',color='g' if dd['kind']=='room' else 'b')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
