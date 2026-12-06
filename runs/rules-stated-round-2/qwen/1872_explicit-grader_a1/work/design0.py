import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from framework import *

BB=[0,6.4,14.3,21.2,28.3,35.2,42.35]

# ---- global walls: demising + core-facing ----
walls=[]  # (path, thickness)
def W(path,th=0.12): walls.append((path,th))

# demising at s-cuts (below stair)
demis=[(6.4,0.3,8.34),(14.3,0.3,11.34),(21.2,0.3,7.05),(28.3,0.3,11.31),(35.2,0.3,8.3)]
for s,t0,t1 in demis:
    W([(s,t0),(s,t1)],0.2)

# core-facing walls: emit ALL core boundary edges (seal stair-to-facade gaps)
for typ,g in cores:
    coords=list(g.exterior.coords)
    for i in range(len(coords)-1):
        a=coords[i]; b=coords[i+1]
        if math.hypot(a[0]-b[0],a[1]-b[1])<0.02: continue
        W([a,b],0.2)

# ---- UNIT 0 internal walls ----
# unit0 right boundary below stair (stair edge above handled by core wall)
W([(6.08,0.3),(6.08,8.34)])
# vertical divider bed1|bed2
W([(3.46,0.3),(3.46,4.9)])
# horizontal bedroom top wall
W([(0.3,4.9),(6.08,4.9)])
# kitchen right wall
W([(2.5,4.9),(2.5,8.3)])
# hall_h top / bath bottom
W([(2.5,6.2),(4.9,6.2)])
# bath right / hall_v left
W([(4.9,6.2),(4.9,8.3)])
# bath top / living bottom
W([(2.5,8.3),(4.9,8.3)])
# open-plan separators (zero thickness)
W([(0.3,8.3),(2.5,8.3)],0)   # kitchen | living
W([(4.9,8.3),(6.08,8.3)],0)  # hall_v | living

labels=[
 {'at':[3.0,10.4],'type':'living','unit':0},
 {'at':[1.8,2.5],'type':'bedroom','unit':0},
 {'at':[4.7,2.5],'type':'bedroom','unit':0},
 {'at':[1.4,6.5],'type':'kitchen','unit':0},
 {'at':[3.7,7.2],'type':'bathroom','unit':0},
 {'at':[5.5,5.5],'type':'corridor','unit':0},
]
doors=[
 {'at':[6.08,10.4],'width':0.95,'kind':'entrance'},
 {'at':[2.9,4.9],'width':0.9,'kind':'room'},
 {'at':[4.3,4.9],'width':0.9,'kind':'room'},
 {'at':[4.9,7.2],'width':0.9,'kind':'room'},
]

rooms,polys,free=build(walls,labels,doors)
print('num free polys',len(polys),'free area',round(free.area,2))
for r in rooms:
    lab=r['label']; p=r['poly']
    if p is None: print('MISSING',lab); continue
    w,h=minrect_dims(p)
    print(lab['type'],'unit',lab.get('unit'),'area',round(r['area'],2),'minrect',round(min(w,h),2),'x',round(max(w,h),2))
net=sum(r['area'] for r in rooms if r['label'].get('unit')==0 and r['label']['type']!='balcony')
print('UNIT0 net',round(net,2),'target 67')
# unlabeled polys
labpts=[Point(l['at']) for l in labels]
for p in polys:
    if not any(p.covers(pt) for pt in labpts):
        print('UNLABELED poly area',round(p.area,2),'bounds',[round(x,2) for x in p.bounds])
