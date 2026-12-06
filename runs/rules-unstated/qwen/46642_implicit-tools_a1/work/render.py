import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import check
lay=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
fig,ax=plt.subplots(figsize=(16,16))
o=check.OUTLINE
xs,ys=o.exterior.xy; ax.plot(xs,ys,'k-',lw=1)
inner=o.buffer(-lay['facade'],join_style=2)
band=o.difference(inner)
for g in (band.geoms if band.geom_type=='MultiPolygon' else [band]):
    xs,ys=g.exterior.xy; ax.fill(xs,ys,color='#cccccc')
for c in check.CORES:
    xs,ys=c.exterior.xy; ax.fill(xs,ys,color='#f4a7a7')
for w in lay['walls']:
    g=LineString(w['path']).buffer(max(w['thickness']/2,0.0005),cap_style=2,join_style=2)
    for gg in (g.geoms if g.geom_type=='MultiPolygon' else [g]):
        xs,ys=gg.exterior.xy; ax.fill(xs,ys,color='#333333')
for d in lay['doors']:
    r=check.door_rect(d,lay['walls'])
    xs,ys=r.exterior.xy; ax.fill(xs,ys,color='#ffffff')
    ax.plot(*r.exterior.xy,color='#00aa00',lw=0.8)
for L in lay['labels']:
    ax.text(L['at'][0],L['at'][1],L['type'][:4]+(str(L['unit']) if 'unit' in L else 'P'),fontsize=6,ha='center',color='blue')
ax.set_aspect('equal'); ax.grid(alpha=0.3)
ax.set_xticks(range(0,38,1)); ax.set_yticks(range(0,36,1)); ax.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig('/home/agent/work/layout.png',dpi=110)
print('ok')
