from geo import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,14))
for P,col in [(O,'k'),(elev,'r'),(stair,'b'),(shaft,'g')]:
    L=[toL(p) for p in P]; L.append(L[0])
    ax.plot([p[0] for p in L],[p[1] for p in L],col)
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(9,23)); ax.set_yticks(range(-5,23))
plt.savefig('p0.png',dpi=70)
