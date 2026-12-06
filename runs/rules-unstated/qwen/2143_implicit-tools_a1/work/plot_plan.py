import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from shapely.geometry import LineString
from shapely.ops import unary_union
from engine import OUT, CORES, room_polys
import layout as L

facade = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3
fig, ax = plt.subplots(figsize=(12, 22))
o = np.array(OUT.exterior.coords)
ax.plot(o[:,0], o[:,1], 'k-', lw=1.5)
comps, fb, wu, cu = room_polys(L.WL, L.DL, facade)
for g in (fb.geoms if fb.geom_type=='MultiPolygon' else [fb]):
    a = np.array(g.exterior.coords); ax.fill(a[:,0], a[:,1], color='#bbbbbb')
for c in CORES:
    a = np.array(c.exterior.coords); ax.fill(a[:,0], a[:,1], color='#e08080')
for p in (wu.geoms if wu.geom_type=='MultiPolygon' else [wu]):
    a = np.array(p.exterior.coords); ax.fill(a[:,0], a[:,1], color='#222222')
gs = sorted(comps, key=lambda g:-g.area)
for i,g in enumerate(gs):
    a = np.array(g.exterior.coords)
    ax.fill(a[:,0], a[:,1], color=cm.tab20(i%20), alpha=0.55)
    rp = g.representative_point().coords[0]
    ax.text(rp[0], rp[1], str(round(g.area,1)), fontsize=8, ha='center')
for l in L.LL:
    ax.plot(l['at'][0], l['at'][1], 'b.', ms=4)
    ax.text(l['at'][0]+0.1, l['at'][1]+0.1, l['type'][:4]+str(l.get('unit','')), fontsize=6, color='blue')
for d in L.DL:
    ax.plot(d['at'][0], d['at'][1], 'g+', ms=8)
ax.set_xticks(np.arange(14,31,1)); ax.set_yticks(np.arange(-14,21,1))
ax.grid(alpha=0.3); ax.set_aspect('equal')
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png', dpi=100)
print('saved')
