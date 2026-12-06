import json,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=json.load(open('input.json'))
fig,ax=plt.subplots(figsize=(16,16))
o=d['outline']+[d['outline'][0]]
ax.plot([p[0] for p in o],[p[1] for p in o],'k-')
for c in d['cores']:
    p=c['polygon']+[c['polygon'][0]]
    ax.fill([q[0] for q in p],[q[1] for q in p],alpha=.4)
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(0,40)); ax.set_yticks(range(0,39))
plt.savefig('input.png',dpi=60)
