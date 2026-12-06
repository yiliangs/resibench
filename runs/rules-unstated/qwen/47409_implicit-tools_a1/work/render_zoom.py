import json, numpy as np, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString, Point
from geom import *
import layout_gen as g
import doors as dd

labels,faces,info,solids=g.assign_labels(g.walls)
fig,ax=plt.subplots(figsize=(22,7))
xo,yo=np.array([L(np.array(c)) for c in OUT.exterior.coords]).T; ax.plot(xo,yo,'k-',lw=0.8)
colors={0:'#e6194B',1:'#3cb44b',2:'#4363d8',3:'#f58231',4:'#911eb4',5:'#42d4f4',None:'#999999'}
for hit,a,loc in info:
    pass
for f,(hit,ar,loc) in zip(faces,info):
    # faces order matches info order
    pass
for i,f in enumerate(faces):
    hit=info[i][0]
    u=hit[1] if hit else None
    xs,ys=np.array([L(np.array(c)) for c in f.exterior.coords]).T
    ax.fill(xs,ys,color=colors.get(u,'#cccccc'),alpha=0.45)
    c=L(np.array(f.representative_point().coords[0]))
    ax.text(c[0],c[1],(hit[2][:4] if hit else "?")+("\n%.1f"%f.area),fontsize=5,ha='center',va='center')
for w in g.walls:
    p=np.array([L(np.array(c)) for c in w["path"]]); ax.plot(p[:,0],p[:,1],'k-',lw=max(0.4,w["thickness"]*4))
for d in dd.doors:
    p=d["_local"]; w=d["width"]
    ax.plot([p[0]],[p[1]],'o',ms=3,color='red')
    ax.text(p[0],p[1]+0.25,d["kind"][0],fontsize=4,color='red',ha='center')
for t,p in CORES:
    x,y=np.array([L(np.array(c)) for c in p.exterior.coords]).T; ax.fill(x,y,'0.3')
ax.set_aspect('equal'); ax.grid(True,lw=0.2); ax.set_xticks(range(0,56,2)); ax.set_yticks(range(-2,16,1)); ax.tick_params(labelsize=6)
ax.set_xlim(6,30); ax.set_ylim(-2.5,15)
plt.savefig("/home/agent/work/plan_zoom.png",dpi=170,bbox_inches='tight')
print("saved")
