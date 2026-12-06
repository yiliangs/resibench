import json,sys
sys.path.insert(0,'tools')
from rot import *
d=json.load(open('input.json'))
o=[fwd(p) for p in d['outline']]
print('outline local')
for p in o: print(round(p[0],2),round(p[1],2))
for cr in d['cores']:
    p=[fwd(q) for q in cr['polygon']]
    print(cr['type'],[(round(a,2),round(b,2)) for a,b in p])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(24,10))
ax.fill(*zip(*o),fill=False)
for cr in d['cores']:
    p=[fwd(q) for q in cr['polygon']]; ax.fill(*zip(*p),alpha=.5)
ax.set_aspect('equal'); ax.grid(True); 
import numpy as np
ax.set_xticks(np.arange(-15,70,1)); ax.set_yticks(np.arange(0,45,1)); ax.tick_params(labelsize=6)
plt.savefig('local.png',dpi=80,bbox_inches='tight')
