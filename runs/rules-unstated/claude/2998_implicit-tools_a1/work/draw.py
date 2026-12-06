import json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from inp import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('layout.json'))
O=Polygon(OUT); f=d['facade']
band=O.difference(O.buffer(-f,join_style=2))
ws=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in d['walls']]
cores=[Polygon(c['polygon']) for c in CORES]
free=O.difference(unary_union([band]+ws)).difference(unary_union(cores))
fig,ax=plt.subplots(figsize=(22,14))
cols={'living':'#fde','kitchen':'#fdb','bedroom':'#bdf','bathroom':'#bff','corridor':'#eee','storeroom':'#ddd','balcony':'#bfb'}
ax.fill(*O.exterior.xy,color='k')
for g in getattr(free,'geoms',[free]):
    t=[l for l in d['labels'] if g.contains(Point(l['at']))]
    c=cols[t[0]['type']] if t else 'red'
    if t and 'unit' not in t[0]: c='#ffa'
    x,y=g.exterior.xy; ax.fill(x,y,color=c)
    if t: ax.text(*g.representative_point().coords[0],f"{t[0]['type']}{t[0].get('unit','')}\n{g.area:.1f}",ha='center',fontsize=8)
for c in cores: x,y=c.exterior.xy; ax.fill(x,y,color='gray')
for dr in d['doors']: ax.plot(*dr['at'],'o',color='r' if dr['kind']=='entrance' else 'g')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70,bbox_inches='tight')
