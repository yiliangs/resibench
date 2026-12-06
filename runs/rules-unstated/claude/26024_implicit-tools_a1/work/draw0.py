exec(open('geo.py').read().split("for name")[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(12,12))
for g in [rot(O),rot(S),rot(sh)]:
    x,y=g.exterior.xy; ax.plot(x,y)
    for h in g.interiors: x,y=h.xy; ax.plot(x,y)
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(4,30)); ax.set_yticks(range(-14,11))
plt.savefig('o.png',dpi=70)
