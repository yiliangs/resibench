import sys; sys.path.insert(0,'/home/agent/work/tools')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(14,12))
x,y=outline.exterior.xy; ax.plot(x,y,'k')
for t,p in cores:
    x,y=p.exterior.xy; ax.fill(x,y,alpha=.4); 
    for h in p.interiors: x,y=h.xy; ax.plot(x,y,'r')
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(6,33)); ax.set_yticks(range(-6,16))
plt.savefig('/home/agent/work/in.png',dpi=70)
