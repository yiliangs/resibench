import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize, split

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
PLATE = outline.area

O = np.array([0.0, 10.15])
u = np.array([15.52, -10.15]); u = u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
R = np.array([u, v])
def to_world(p):
    q = np.array(p, float) @ R + O
    return [round(float(q[0]),2), round(float(q[1]),2)]
def to_local(p):
    return (np.array(p,float)-O) @ R.T

FAC = 0.30
core = data['cores'][0]['polygon']
ol_local = Polygon([to_local(p) for p in data['outline']])
core_local = Polygon([to_local(p) for p in core['exterior']],
                     [[to_local(p) for p in h] for h in core['holes']])

W=[]; L=[]; D=[]
def wall(pts,t): W.append((pts,t))
def lab(p,t,unit=None): L.append((p,t,unit))
def door(p,w,k): D.append((p,w,k))

# ===== core walls =====
wall([[6.80,4.68],[6.80,12.70]],0.15)
wall([[9.232,4.68],[9.232,12.70]],0.15)
wall([[6.80,6.40],[9.232,6.40]],0.15)
# ===== horizontal v=4.68 (corridor bottom / demising) =====
wall([[0.0,4.68],[3.40,4.68]],0.12)
# gap u[3.40,4.40] = open passage spine->entry hall
wall([[4.40,4.68],[12.30,4.68]],0.15)
wall([[12.30,4.68],[18.40,4.68]],0.12)
# ===== unit0/unit1 demising vertical =====
wall([[12.30,0.0],[12.30,4.68]],0.20)

# ===== UNIT 0 =====
wall([[0.0,10.50],[2.40,10.50]],0.15)     # loggia0
wall([[2.40,10.50],[2.40,12.70]],0.15)
wall([[0.0,6.10],[4.40,6.10]],0.12)       # bath top / bedD bottom
wall([[4.40,6.10],[6.80,6.10]],0.0)       # kitchen open to living
wall([[3.40,4.68],[3.40,6.10]],0.12)      # bath right
wall([[0.0,8.60],[4.40,8.60]],0.12)       # bedD top / living
wall([[4.40,8.60],[6.80,8.60]],0.0)       # kitchen open to living
wall([[4.40,6.10],[4.40,8.60]],0.0)       # kitchen left (open)
wall([[0.0,3.60],[12.30,3.60]],0.12)       # spine top / bedrooms
wall([[3.40,0.0],[3.40,3.60]],0.12)       # bedA/bedB
wall([[6.875,0.0],[6.875,3.60]],0.12)     # bedB/bedC
wall([[10.66,0.20],[10.66,3.60]],0.12)    # bedC/storage
wall([[1.66,3.60],[1.66,4.68]],0.12)      # WC right
lab([1.2,11.4],'balcony',0)
lab([2.0,9.8],'living',0)
lab([5.6,7.4],'kitchen',0)
lab([1.3,5.4],'bathroom',0)
lab([0.9,4.1],'bathroom',0)              # WC
lab([6.0,4.15],'corridor',0)
lab([1.7,1.9],'bedroom',0)
lab([5.1,1.9],'bedroom',0)
lab([8.7,1.9],'bedroom',0)
lab([11.3,1.9],'storeroom',0)
lab([2.0,7.4],'bedroom',0)               # bedD
door([6.80,5.45],0.95,'entrance')
door([2.2,4.68],0.8,'room')              # bath
door([1.66,4.1],0.7,'room')              # WC
door([1.8,3.60],0.8,'room')              # bedA
door([5.1,3.60],0.8,'room')              # bedB
door([8.7,3.60],0.8,'room')              # bedC
door([11.3,3.60],0.7,'room')             # storage
door([3.5,6.10],0.8,'room')              # bedD
door([2.40,11.3],0.9,'room')             # loggia0

# ===== UNIT 1 =====
wall([[12.50,4.68],[12.50,12.70]],0.12)   # left strip / right zone
wall([[9.232,6.60],[12.50,6.60]],0.12)    # hall/bath
wall([[9.232,8.60],[12.50,8.60]],0.12)    # bath/bed3
wall([[12.50,7.0],[18.40,7.0]],0.0)       # kitchen open to living
wall([[12.50,10.0],[18.55,10.0]],0.15)    # loggia1
wall([[15.46,0.20],[15.46,4.68]],0.12)    # bed1/bed2
lab([15.5,11.4],'balcony',1)
lab([15.4,8.6],'living',1)
lab([15.4,5.8],'kitchen',1)
lab([10.8,5.6],'corridor',1)
lab([10.8,7.6],'bathroom',1)
lab([10.8,10.6],'bedroom',1)
lab([13.7,2.5],'bedroom',1)
lab([16.9,2.5],'bedroom',1)
door([9.232,5.45],0.95,'entrance')
door([10.8,6.60],0.8,'room')             # bath1
door([12.50,5.6],0.9,'room')             # hall->kitchen
door([12.50,10.5],0.8,'room')            # living->bed3
door([13.9,4.68],0.8,'room')             # bed1
door([16.9,4.68],0.8,'room')             # bed2
door([15.4,10.0],0.9,'room')             # loggia1

# ===== stair =====
door([7.3,6.40],0.95,'room')
lab([8.0,5.6],'corridor')

# ===== evaluate =====
facade_band = ol_local.difference(ol_local.buffer(-FAC))
solid_geoms=[facade_band, core_local]
zero_lines=[]
for pts,t in W:
    if t<=0:
        zero_lines.append(LineString(pts)); continue
    solid_geoms.append(LineString(pts).buffer(t/2,cap_style=2,join_style=2))
solid=unary_union(solid_geoms)
# polygonize all linework: solid boundary + zero lines + outline boundary
lines=[solid.boundary, ol_local.boundary]+zero_lines
cells=list(polygonize(unary_union(lines)))
regions=[]
for c in cells:
    if not ol_local.contains(c.representative_point()): continue
    if c.intersection(solid).area>1e-6: continue
    regions.append(c)
nets={0:0.0,1:0.0}; report=[]; unlabeled=0.0
for reg in regions:
    if reg.area<1e-6: continue
    hit=None
    for p,t,un in L:
        if reg.contains(Point(p)): hit=(t,un); break
    if hit is None:
        unlabeled+=reg.area
        if reg.area>0.15: report.append(('UNLABELED',round(reg.area,3),tuple(round(c,2) for c in reg.centroid.coords[0])))
    else:
        t,un=hit; report.append((t,un,round(reg.area,2)))
        if un is not None and t!='balcony': nets[un]+=reg.area
print('=== rooms (type, unit, area) ===')
for r in sorted(report,key=lambda x:(str(x[1]),str(x[0]))): print(r)
print('net0',round(nets[0],2),'/92   net1',round(nets[1],2),'/78')
print('unlabeled',round(unlabeled,2),'coverage',round((PLATE-unlabeled)/PLATE*100,2),'%')

# door sanity: each door point on a wall centreline
for p,w,k in D:
    on=any(LineString(pts).distance(Point(p))<1e-6 and t>0 for pts,t in W)
    if not on: print('DOOR NOT ON WALL',p,k)

out={'facade':FAC,
     'walls':[{'path':[to_world(q) for q in pts],'thickness':t} for pts,t in W],
     'labels':[{'at':to_world(p),'type':t,**({'unit':un} if un is not None else {})} for p,t,un in L],
     'doors':[{'at':to_world(p),'width':w,'kind':k} for p,w,k in D]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json; walls',len(W),'labels',len(L),'doors',len(D))

# ===== render local frame =====
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
fig,ax=plt.subplots(figsize=(16,11))
ox,oy=ol_local.exterior.xy; ax.plot(ox,oy,'k-',lw=2)
fx,fy=facade_band.exterior.xy; ax.fill(fx,fy,color='0.75')
for g in (facade_band.geoms if hasattr(facade_band,'geoms') else [facade_band]):
    fx,fy=g.exterior.xy; ax.fill(fx,fy,color='0.75')
cx,cy=core_local.exterior.xy; ax.fill(cx,cy,color='0.45')
for pts,t in W:
    if t>0:
        g=LineString(pts).buffer(t/2,cap_style=2,join_style=2)
        for gg in (g.geoms if hasattr(g,'geoms') else [g]):
            gx,gy=gg.exterior.xy; ax.fill(gx,gy,color='0.25')
    else:
        xs,ys=LineString(pts).xy; ax.plot(xs,ys,'--',color='0.5',lw=1)
colors={0:'#cfe3ff',1:'#ffe0c2'}
for reg in regions:
    hit=None
    for p,t,un in L:
        if reg.contains(Point(p)): hit=(t,un); break
    col='white' if hit is None else colors.get(hit[1],'#d8f0d8')
    rx,ry=reg.exterior.xy; ax.fill(rx,ry,color=col,alpha=0.7)
    if hit: ax.text(reg.centroid.x,reg.centroid.y,f'{hit[0]}\n{reg.area:.1f}',ha='center',va='center',fontsize=7)
for p,w,k in D:
    ax.plot(p[0],p[1],'r+' if k=='entrance' else 'b+',ms=8)
ax.set_aspect('equal'); ax.grid(True,ls=':',alpha=0.4)
ax.set_xticks(range(0,20)); ax.set_yticks(range(0,14))
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
print('rendered plan.png')
