import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = json.load(open("/home/agent/work/input.json"))
out = Polygon(D["outline"])
p1 = np.array([1.43,44.56]); p2 = np.array([12.54,52.98])
ev = (p2-p1)/np.linalg.norm(p2-p1)
eu = np.array([ev[1], -ev[0]])
O = p1
def to_local(p):
    p = np.asarray(p)-O
    return np.array([p@eu, p@ev])
def to_world(q):
    q=np.asarray(q)
    return O + q[0]*eu + q[1]*ev

cores=[]
for c in D["cores"]:
    p=c["polygon"]
    poly = Polygon(p["exterior"],p["holes"]) if isinstance(p,dict) else Polygon(p)
    lc = np.array([to_local(q) for q in poly.exterior.coords])
    cores.append((c["type"],poly,lc))
    print(c["type"], "area",round(poly.area,2))
    print(np.round(lc,2).tolist())
    print("  u",round(lc[:,0].min(),2),round(lc[:,0].max(),2)," v",round(lc[:,1].min(),2),round(lc[:,1].max(),2))

inter = out.buffer(-0.3, join_style=2)
print("interior area (facade .3):", round(inter.area,2), "perimeter", round(out.length,2))

L = np.array([to_local(p) for p in D["outline"]])
fig,ax=plt.subplots(figsize=(20,7))
ax.plot(np.append(L[:,0],L[0,0]), np.append(L[:,1],L[0,1]),'k-',lw=1)
for t,p,lc in cores:
    ax.fill(lc[:,0],lc[:,1],alpha=0.4)
    ax.text(lc[:,0].mean(),lc[:,1].mean(),t[:4],fontsize=8,ha='center')
ax.set_aspect('equal'); ax.grid(True,lw=0.3)
ax.set_xticks(np.arange(0,56,1)); ax.set_yticks(np.arange(-2,16,1))
ax.tick_params(labelsize=7)
plt.savefig("/home/agent/work/local.png",dpi=140,bbox_inches='tight')
