import sys; sys.path.insert(0,'/home/agent/work/tools')
import importlib
from engine import *
import design
P=design.P
prog={p['unit_index']:p['net_area'] for p in d['programme']}
# coverage of cells
allc=unary_union([c['g'] for c in P.cells]+[CORE_CELL_U])
print('uncovered cell area', round(OUT.difference(allc).area,3))
walls=build_walls(P)
comps,W=report(P,walls,prog)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(10,30))
from shapely.geometry import Polygon
def fill(g,**kw):
    gs=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))
    for q in gs:
        if q.geom_type!='Polygon': continue
        x,y=q.exterior.xy; ax.fill(x,y,**kw)
        for h in q.interiors:
            x,y=h.xy; ax.fill(x,y,color='white')
cols={'living':'#f7d794','kitchen':'#f19066','bedroom':'#9ad0ec','bathroom':'#78e08f','corridor':'#dcdde1','storeroom':'#c8a2c8','balcony':'#b8e994'}
for c in P.cells:
    if 'space' in c: fill(c['space'],color=cols[c['type']] if c['unit'] is not None else '#aaaaaa')
[fill(LineString(w['path']).buffer(max(w['t'],0.01)/2,cap_style=2,join_style=2),color='black' if w['t']>0 else 'grey') for w in walls]; x,y=OUT.exterior.xy; ax.plot(x,y,color='#444',lw=2); x,y=OUT.buffer(-FAC,**J).exterior.xy; ax.plot(x,y,color='#444',lw=1)
for co in CORES: fill(co,color='#e55039')
for c in P.cells:
    if 'labpt' in c:
        ax.text(c['labpt'].x,c['labpt'].y,f"{c['name']}\n{c.get('area',0):.1f}",fontsize=6,ha='center',va='center')
for (p,w,k) in P.doors:
    ax.plot([p[0]],[p[1]],'o',color='red' if k=='entrance' else 'blue',ms=3)
ax.set_aspect('equal'); ax.set_xlim(25.5,43); ax.set_ylim(-20.5,35.5)
plt.savefig('/home/agent/work/plan.png',dpi=110,bbox_inches='tight')
unc=OUT.difference(allc)
for q in (unc.geoms if hasattr(unc,'geoms') else [unc]):
    if q.area>0.01: print('uncovered',round(q.area,3),q.bounds)
