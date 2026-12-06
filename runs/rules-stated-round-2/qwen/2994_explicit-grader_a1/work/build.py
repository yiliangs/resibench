import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/input.json').read())
th = math.radians(25.0)
C, S = math.cos(th), math.sin(th)
def loc(p): return (p[0]*C+p[1]*S, -p[0]*S+p[1]*C)
def glob(p): return (round(p[0]*C-p[1]*S,2), round(p[0]*S+p[1]*C,2))
O = Polygon([loc(p) for p in data['outline']])
cores = [Polygon([loc(p) for p in c['polygon']]) for c in data['cores']]
FAC = 0.35
inner = O.buffer(-FAC, join_style=2)

walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append((pts,t))
def L(p,ty,un=None): labels.append((p,ty,un))
def D(p,w,k): doors.append((p,w,k))
def ring(core_idx, t=0.10):
    pts=[loc(p) for p in data['cores'][core_idx]['polygon']]
    pts=pts+[pts[0]]
    W(pts,t)

# ---- public corridor pockets (open to staircase) ----
W([[13.2,-1.6],[13.2,8.1]],0.15)
W([[13.2,-0.5],[15.04,-0.5]],0.15)
W([[13.2,7.4],[15.04,7.4]],0.15)
W([[19.1,-1.6],[19.1,8.1]],0.15)
W([[17.62,-0.5],[19.1,-0.5]],0.15)
W([[17.62,7.4],[19.1,7.4]],0.15)
L([14.1,5.0],'corridor'); L([18.35,5.0],'corridor')
D([13.2,3.5],1.0,'entrance'); D([19.1,3.7],1.0,'entrance')

# ---- UNIT 0 (west) ----
W([[11.5,-1.6],[11.5,8.1]],0.12)           # rooms | right strip (full height, into facade)
W([[11.5,1.5],[13.2,1.5]],0.12)           # hall south end
W([[11.5,6.0],[13.2,6.0]],0.12)           # hall north end
W([[3.0,3.0],[8.0,3.0]],0.12)             # living | bedroom
W([[8.0,3.0],[11.5,3.0]],0.0)             # living | kitchen OPEN
W([[8.0,3.0],[8.0,8.1]],0.12)             # bedroom | kitchen/bath
W([[8.0,5.1],[11.5,5.1]],0.12)            # kitchen | bath (solid)
L([7.0,1.0],'living',0); L([5.2,5.5],'bedroom',0)
L([9.8,4.1],'kitchen',0); L([9.8,6.2],'bathroom',0)
L([12.35,3.9],'corridor',0); L([12.35,0.2],'storeroom',0); L([12.35,6.9],'storeroom',0)
D([5.2,3.0],0.9,'room')    # living->bedroom
D([11.5,2.0],0.9,'room')   # living->hall
D([11.5,4.2],0.9,'room')   # kitchen->hall
D([11.5,5.7],0.9,'room')   # bath->hall
D([12.35,1.5],0.9,'room')  # hall->store_s
D([12.35,6.0],0.9,'room')  # hall->store_n
ring(4)                      # shaft4 in bath

# ---- UNIT 1 (east) ----
W([[19.1,3.0],[36.6,3.0]],0.12)           # hall south (stops at east end)
W([[19.1,4.5],[36.6,4.5]],0.12)           # hall north
W([[36.6,3.0],[36.6,4.5]],0.12)           # hall east end (bed4 closes)
# north partitions
W([[24.6,4.5],[24.6,8.0]],0.12)           # bath2|bed1
W([[28.5,4.5],[28.5,8.0]],0.12)           # bed1|bed2
W([[32.0,4.5],[32.0,8.0]],0.12)           # bed2|bath1
W([[34.5,4.5],[34.5,8.0]],0.12)           # bath1|bed3
W([[36.6,4.5],[38.3,4.5]],0.12)           # bed3|bed4 (east end)
# south partitions
W([[26.0,-1.2],[26.0,3.0]],0.12)          # living|dining
W([[31.0,-1.2],[31.0,3.0]],0.12)          # dining|kitchen
W([[34.5,-1.2],[34.5,3.0]],0.12)          # kitchen|bed4
L([22.5,1.0],'living',1); L([28.5,1.0],'dining',1); L([33.0,1.2],'kitchen',1)
L([36.6,1.2],'bedroom',1)                 # bed4 south-east (master)
L([21.5,6.0],'bathroom',1)                # bath2 (shaft cluster)
L([26.5,6.0],'bedroom',1)                 # bed1
L([30.0,6.0],'bedroom',1)                 # bed2
L([33.2,6.0],'bathroom',1)                # bath1 (shaft3)
L([37.0,6.2],'bedroom',1)                 # bed3
L([28.0,3.7],'corridor',1)
D([21.5,4.5],0.9,'room')   # bath2
D([26.5,4.5],0.9,'room')   # bed1
D([30.0,4.5],0.9,'room')   # bed2
D([33.2,4.5],0.9,'room')   # bath1
D([35.5,4.5],0.9,'room')   # bed3 (hall north)
D([36.6,3.7],0.9,'room')   # bed4 (hall east end)
D([22.5,3.0],0.9,'room')   # living
D([28.5,3.0],0.9,'room')   # dining
D([33.0,3.0],0.9,'room')   # kitchen
D([26.0,1.0],1.4,'room')   # living->dining
D([31.0,1.0],1.4,'room')   # dining->kitchen
for ci in (2,3,6,8): ring(ci)

# ---- estimate ----
coreU=unary_union(cores)
def est(r): return box(*r).intersection(inner).difference(coreU).area
rooms0={'living':(3.6,-1,11.5,3.3),'bedroom':(3.6,3.3,8.6,7.9),'kitchen':(8.6,3.3,11.5,5.1),
        'bath':(8.6,5.1,11.5,7.9),'hall':(11.5,1.5,13.6,6.0),'store_s':(11.5,-1,13.6,1.5),'store_n':(11.5,6.0,13.6,7.9)}
rooms1={'living':(19.1,-1,26,3),'dining':(26,-1,31,3),'kitchen':(31,-1,35,3),'bath2':(35,0.64,38.3,3),
        'store':(35,-1,38.3,0.64),'hall':(19.1,3,36.6,4.2),'bed1':(19.1,4.2,24,7.9),'bed2':(24,4.2,28,7.9),
        'bed3':(28,4.2,32,7.9),'bath1':(32,4.2,35,7.9),'bed4':(35,4.2,38.3,7.9)}
for nm,rooms in (('U0',rooms0),('U1',rooms1)):
    print(nm, {k:round(est(r),1) for k,r in rooms.items()}, 'sum',round(sum(est(r) for r in rooms.values()),1))

out={'facade':FAC,
     'walls':[{'path':[glob(p) for p in pts],'thickness':t} for pts,t in walls],
     'labels':[{'at':glob(p),'type':ty,**({'unit':un} if un is not None else {})} for p,ty,un in labels],
     'doors':[{'at':glob(p),'width':w,'kind':k} for p,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote',len(walls),'walls',len(labels),'labels',len(doors),'doors')
