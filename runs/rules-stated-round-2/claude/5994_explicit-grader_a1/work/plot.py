import json,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=json.load(open('input.json'))
fig,ax=plt.subplots(figsize=(12,14))
O=d['outline']+[d['outline'][0]]
ax.plot([p[0] for p in O],[p[1] for p in O],'k-')
for i,p in enumerate(d['outline']): ax.text(p[0],p[1],str(i),fontsize=7,color='b')
for c in d['cores']:
    p=c['polygon']; ext=p['exterior'] if isinstance(p,dict) else p
    ext=ext+[ext[0]]
    ax.fill([q[0] for q in ext],[q[1] for q in ext],alpha=.4)
    ax.text(ext[0][0],ext[0][1],c['type'][:3])
ax.set_aspect('equal'); ax.grid(True)
ax.set_xticks(range(0,40,2)); ax.set_yticks(range(0,46,2))
plt.savefig('outline.png',dpi=70)
