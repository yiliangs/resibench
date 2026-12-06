import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, FancyArrow
from shapely.geometry import Polygon, LineString
INP=json.load(open('/home/agent/work/input.json')); L=json.load(open('/home/agent/work/layout.json'))
fig,ax=plt.subplots(figsize=(10,22))
ox,oy=zip(*INP['outline']); ax.plot(list(ox)+[ox[0]],list(oy)+[oy[0]],'k-',lw=1)
inner=Polygon(INP['outline']).buffer(-L['facade'],join_style=2)
ix,iy=inner.exterior.xy; ax.fill(ix,iy,color='#f7f7f2')
for c in INP['cores']:
    cx,cy=zip(*c['polygon']); ax.fill(cx,cy,color='#888')
for w in L['walls']:
    xs,ys=zip(*w['path']); ax.plot(xs,ys,'-',color='#222',lw=max(w['thickness']*18,0.6),solid_capstyle='projecting')
cols={'living':'#d8e8d0','kitchen':'#f0e0c0','bedroom':'#d0d8ec','bathroom':'#c0e0e8','corridor':'#eee','storeroom':'#e0d0c0','dining':'#e8e0d0'}
for lab in L['labels']:
    x,y=lab['at']; t=lab['type']
    ax.plot(x,y,'.',ms=2,color='red')
    ax.text(x,y,t[:3]+(str(lab['unit']) if 'unit' in lab else 'P'),fontsize=5,ha='center',va='center')
for dr in L['doors']:
    x,y=dr['at']; ax.plot(x,y,'o',ms=3,mfc='none',mec='green')
ax.set_aspect('equal'); ax.set_title('floor 5970')
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
print('saved plan.png')
