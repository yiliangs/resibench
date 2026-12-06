import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from check import check, poly, outline, coreU
import check as C

layout=json.load(open('/home/agent/work/layout.json'))
res=check(layout, verbose=False)
comps=res['comps']; lab_of=res['lab_of']
cols={'living':'#ffd9a0','kitchen':'#ffe9a0','bedroom':'#cfe3ff','bathroom':'#c9f0e0','corridor':'#e8e8e8','storeroom':'#e0d0f0','balcony':'#d0f0d0'}
fig,ax=plt.subplots(figsize=(9,18))
xo,yo=outline.exterior.xy; ax.plot(xo,yo,'k-',lw=2)
for g in C.cores:
    xe,ye=g.exterior.xy; ax.fill(xe,ye,'#f0b0b0',alpha=0.6)
    for h in g.interiors:
        hx,hy=h.xy; ax.fill(hx,hy,'white')
for i,c in enumerate(comps):
    L=lab_of.get(i)
    col=cols.get(L['type'],'#ffffff') if L else '#ffffff'
    xe,ye=c.exterior.xy; ax.fill(xe,ye,col,alpha=0.9)
    if L:
        ax.text(L['at'][0],L['at'][1],L['type'][:3]+(str(L['unit']) if 'unit' in L else ''),ha='center',va='center',fontsize=7)
for w in layout['walls']:
    if w['thickness']==0:
        xs,ys=LineString(w['path']).xy; ax.plot(xs,ys,'g--',lw=1)
    else:
        xs,ys=LineString(w['path']).xy; ax.plot(xs,ys,'k-',lw=max(1,w['thickness']*8))
for d in layout['doors']:
    ax.plot(d['at'][0],d['at'][1],'r^',ms=4)
ax.set_aspect('equal'); ax.grid(alpha=0.2)
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=100)
print('ok')
