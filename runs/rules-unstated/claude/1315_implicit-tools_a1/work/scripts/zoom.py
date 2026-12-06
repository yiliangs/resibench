import json,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=json.load(open('input.json'))
x0,x1,y0,y1=map(float,sys.argv[1:5])
fig,ax=plt.subplots(figsize=(14,14*(y1-y0)/(x1-x0)))
o=d['outline']+[d['outline'][0]]
ax.plot([p[0] for p in o],[p[1] for p in o],'k-')
for c in d['cores']:
    p=c['polygon']+[c['polygon'][0]]
    ax.fill([q[0] for q in p],[q[1] for q in p],alpha=.4)
ax.set_xlim(x0,x1);ax.set_ylim(y0,y1)
import numpy as np
ax.set_aspect('equal'); ax.set_xticks(np.arange(x0,x1,0.5),minor=True);ax.set_yticks(np.arange(y0,y1,0.5),minor=True)
ax.set_xticks(np.arange(x0,x1,1));ax.set_yticks(np.arange(y0,y1,1))
ax.grid(True,which='both',lw=0.3)
plt.savefig(sys.argv[5],dpi=60)
