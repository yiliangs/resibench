import json, sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import LineString, Point
from geo import OUT, CORES, to_local

def D(p):
    a,b = to_local(p); return (a+4.81, b-10.43)

js = json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
fig, ax = plt.subplots(figsize=(20,12))
ox,oy = zip(*[D(p) for p in OUT.exterior.coords])
ax.plot(ox,oy,'k-',lw=2)
for c in CORES:
    x,y = zip(*[D(p) for p in c.exterior.coords])
    ax.fill(x,y,color='0.6',zorder=2)
for w in js['walls']:
    pts=[D(p) for p in w['path']]
    x,y=zip(*pts)
    t=w['thickness']
    ax.plot(x,y,'-',color='0.15',lw=max(0.6,t*28),solid_capstyle='butt',zorder=3)
for d in js['doors']:
    p=D(d['at']); ax.plot(p[0],p[1],'o',color='red',ms=4,zorder=5)
cols={'living':'#ffd9a0','kitchen':'#ffe9b0','dining':'#ffe0c0','bedroom':'#cfe4ff','bathroom':'#c9f0e4','corridor':'#e8e8e8','storeroom':'#e0d4f0'}
for l in js['labels']:
    p=D(l['at'])
    ax.annotate(l['type']+(' u%d'%l['unit'] if 'unit' in l else ' pub'),p,fontsize=7,ha='center',
                bbox=dict(boxstyle='round,pad=0.15',fc=cols.get(l['type'],'white'),ec='0.4',lw=0.4),zorder=6)
ax.set_aspect('equal'); ax.grid(alpha=0.2)
ax.set_xlim(-1,29); ax.set_ylim(-2.5,15.5)
plt.tight_layout(); plt.savefig('/home/agent/work/w/plan.png',dpi=110)
print('saved')
