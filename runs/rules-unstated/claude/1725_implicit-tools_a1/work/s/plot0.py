from rot import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
o=[toL(p) for p in D['outline']]
fig,ax=plt.subplots(figsize=(26,12))
ax.fill(*zip(*o),fill=False)
for p in o: pass
for i,cc in enumerate(D['cores']):
  q=[toL(p) for p in core_ext(cc['polygon'])]
  ax.fill(*zip(*q),alpha=.5,color={'staircase':'r','elevator':'b','shaft':'g'}[cc['type']])
  print(i,cc['type'],[tuple(round(a,2) for a in p) for p in q])
print([tuple(round(a,2) for a in p) for p in o])
ax.set_aspect('equal');ax.grid(True);
import numpy as np
ax.set_xticks(np.arange(-2,54,1));ax.set_yticks(np.arange(-6,30,1))
plt.savefig('/home/agent/work/p0.png',dpi=60,bbox_inches='tight')
