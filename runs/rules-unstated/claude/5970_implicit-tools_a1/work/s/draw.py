import json,pickle,sys
from shapely import wkt
from shapely.geometry import Polygon, LineString
from data import D as DATA, to_l
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open("../layout.json")); R=pickle.load(open("rooms.pkl","rb"))
col={"living":"#f6d55c","kitchen":"#ed553b","bedroom":"#3caea3","bathroom":"#20639b","corridor":"#cccccc","storeroom":"#8e7cc3","dining":"#f4a261","balcony":"#9f9"}
def L(coords): return [to_l(p) for p in coords]
v0,v1=(float(sys.argv[1]),float(sys.argv[2])) if len(sys.argv)>2 else (-3,60)
f,ax=plt.subplots(figsize=(10,(v1-v0)*0.75+1))
for u,t,a,g in R:
    g=wkt.loads(g); P=L(g.exterior.coords)
    ax.fill([p[0] for p in P],[p[1] for p in P],color=col[t] if u is not None else "#eee",alpha=.6)
    c=to_l(g.representative_point().coords[0]); ax.text(c[0],c[1],f"{t[:4]}{'' if u is None else u}\n{a}",fontsize=7,ha='center')
P=L(DATA["outline"]); P.append(P[0]); ax.plot([p[0] for p in P],[p[1] for p in P],'k',lw=2)
for c in DATA["cores"]:
    P=L(c["polygon"]); P.append(P[0]); ax.fill([p[0] for p in P],[p[1] for p in P],color='k',alpha=.3)
for w in J["walls"]:
    P=L(w["path"]); ax.plot([p[0] for p in P],[p[1] for p in P],'k' if w["thickness"]>0 else 'r--',lw=max(w["thickness"]*12,0.5))
for d in J["doors"]:
    p=to_l(d["at"]); ax.plot(*p,'o',color='m' if d["kind"]=="entrance" else 'g',ms=5)
ax.set_aspect('equal'); ax.set_ylim(v0,v1); ax.set_xlim(7,26)
plt.savefig('lay.png',dpi=55,bbox_inches='tight')
