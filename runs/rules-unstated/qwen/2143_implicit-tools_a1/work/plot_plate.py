import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon

TH = math.radians(39.47487826538919)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])

def loc(coords):
    return (np.asarray(coords) @ R.T)

data = json.load(open('/home/agent/work/input.json'))
fig, ax = plt.subplots(figsize=(11, 20))
o = loc(data['outline'])
ax.plot(np.append(o[:,0], o[0,0]), np.append(o[:,1], o[0,1]), 'k-', lw=2)
for i, c in enumerate(data['cores']):
    p = loc(c['polygon'])
    col = {'staircase':'#d62728','elevator':'#1f77b4','shaft':'#7f7f7f'}[c['type']]
    ax.fill(p[:,0], p[:,1], color=col, alpha=0.6)
    ax.text(p[:,0].mean(), p[:,1].mean(), str(i), fontsize=9, ha='center', color='w', weight='bold')
ax.set_xticks(np.arange(14, 31, 1))
ax.set_yticks(np.arange(-14, 21, 1))
ax.grid(True, which='both', alpha=0.4)
ax.set_aspect('equal')
ax.set_xlabel('u'); ax.set_ylabel('v')
plt.tight_layout()
plt.savefig('/home/agent/work/plate.png', dpi=110)
print('perimeter', Polygon(data['outline']).length)
print('core area', sum(Polygon(c['polygon']).area for c in data['cores']))
inner = Polygon(data['outline']).buffer(-0.3)
print('facade band 0.3 area', Polygon(data['outline']).area - inner.area)
inner45 = Polygon(data['outline']).buffer(-0.45)
print('facade band 0.45 area', Polygon(data['outline']).area - inner45.area)
