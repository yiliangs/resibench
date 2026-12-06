import json,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point
from emu import load
L=json.load(open(sys.argv[1]))
O,inner,cores,walls,res=load(L)
fig,ax=plt.subplots(figsize=(22,15))
ax.fill(*O.exterior.xy,color='#555')
ax.fill(*inner.exterior.xy,color='white')
cols={'living':'#f9e79f','kitchen':'#f5b041','dining':'#fad7a0','bedroom':'#aed6f1','bathroom':'#a3e4d7','corridor':'#e5e8e8','storeroom':'#d7bde2','balcony':'#abebc6'}
for p,l in res:
    c=cols.get(l[0]['type'],'red') if l else 'red'
    for g in getattr(p,'geoms',[p]):
        ax.fill(*g.exterior.xy,color=c,ec='k',lw=.3)
    if l: ax.text(p.representative_point().x,p.representative_point().y,f"{l[0]['type']}{l[0].get('unit','')}\n{p.area:.1f}",fontsize=8,ha='center')
for w in walls: ax.fill(*w.exterior.xy,color='k')
for c in cores: ax.fill(*c.exterior.xy,color='#c0392b')
for d in L['doors']: ax.plot(*d['at'],'o',color='lime' if d['kind']=='room' else 'magenta',ms=6)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70,bbox_inches='tight')
