import sys; sys.path.insert(0,'/home/agent/work/scripts')
from inp import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(22,10))
o=[rot(p) for p in D['outline']]+[rot(D['outline'][0])]
ax.plot(*zip(*o),'k-')
for co in D['cores']:
    q=[rot(p) for p in co['polygon']]; q.append(q[0]); ax.fill(*zip(*q),alpha=.4)
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(-6,62,1)); ax.set_yticks(range(16,37,1))
plt.xticks(fontsize=6); plt.savefig('p0.png',dpi=80,bbox_inches='tight')
