import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point, LineString
exec(open('check.py').read().split('used=set()')[0])
fig,ax=plt.subplots(figsize=(10,14))
cols={0:'#f4c7a1',1:'#a1d4f4',2:'#b5e7a0',3:'#e7a0d9',None:'#dddddd'}
for g in [solid]:
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        x,y=p.exterior.xy; ax.fill(x,y,color='k')
for l in o['labels']:
    for f in faces:
        if f.contains(Point(l['at'])):
            x,y=f.exterior.xy; ax.fill(x,y,color=cols[l.get('unit')],alpha=.8)
            ax.text(*l['at'],f"{l['type'][:4]}\n{f.area:.1f}",fontsize=6,ha='center',va='center')
for c in d['cores']:
    x,y=Polygon(c['polygon']).exterior.xy; ax.fill(x,y,color='r')
for dr in o['doors']:
    ax.plot(*dr['at'],'yo',ms=4)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=110)
