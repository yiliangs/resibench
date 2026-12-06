import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/dev')
from model import xy, st, OUT, CORE_U, CORES, facade_band, simulate

FACADE=0.10
def seg(a,b,th): return {"path":[xy(a),xy(b)],"thickness":th}
W=[]
def w(a,b,th=0.06): W.append(seg(a,b,th))
def zero(a,b): W.append(seg(a,b,0.0))
# ---- U0 internal ----
w((8.4,6.9),(8.4,11.2))          # bed|living
zero((5.0,6.9),(5.0,9.6))        # kitchen|living open
w((5.0,9.6),(5.0,12.22))         # bath|living/hall
w((5.0,11.2),(12.2,11.2))        # hall|living/bed
w((2.8,9.6),(5.0,9.6))           # kitchen|bath
w((8.4,5.73),(8.4,6.9))          # bed protrusion|living protrusion
w((6.7,5.73),(6.7,6.9))          # living protrusion|kitchen protrusion
# U0 boundary
w((2.8,5.73),(2.8,12.22),0.08)   # U0|U2 (through protrusion W)
w((1.8,5.73),(1.8,6.9))          # U2 bed1 sliver|hall protrusion
w((2.8,12.22),(12.2,12.22),0.08) # U0|stair bar south (core)
w((12.2,6.9),(12.2,12.22),0.08)  # U0|U1
# ---- U2 internal ----
w((1.8,6.9),(1.8,15.5))          # beds|hall
w((-1.69,11.4),(1.8,11.4))       # bed1|bed2
w((-1.69,16.2),(1.0,16.2))       # bed2|bath
w((1.0,15.5),(2.8,15.5))         # hall|living
w((1.0,16.2),(1.0,19.19))        # bath|living
w((1.8,15.5),(1.8,16.2))         # bed2|living
zero((2.8,15.5),(6.0,15.5))      # kitchen|living open
w((6.0,15.5),(7.04,15.5))        # hall2|living
w((6.0,12.22),(6.0,15.5))        # kitchen|hall2
w((2.8,12.22),(2.8,15.5))        # hall|kitchen
# U2 boundary
w((7.04,12.22),(7.04,19.19),0.08)# U2|stair/pocket (core)
w((8.44,19.19),(11.74,19.19),0.08)# close top protrusion (stair head) from bedA/pocket
w((2.8,12.22),(7.04,12.22),0.08) # U2|stair bar south (core)
w((-1.69,9.03),(-1.69,11.8),0.15) # balcony|unit
# ---- U1 internal ----
zero((17.6,6.9),(17.6,9.6))      # kitchen|living open
w((15.6,8.2),(15.6,9.6))         # kitchen|hall
w((14.18,8.2),(15.6,8.2))        # kitchen ext|hall
w((14.18,6.9),(14.18,8.2))       # kitchen ext|bath2
w((14.18,8.2),(14.18,12.22))     # hall|bath2/bath1
w((12.2,9.6),(14.18,9.6))        # bath1|bath2
w((15.6,9.6),(17.6,9.6))         # kitchen|hall
w((17.6,9.6),(17.6,12.8))        # hall|living
w((17.6,12.8),(18.21,12.8))      # hall|living
w((18.21,12.8),(21.86,12.8))     # living|bedC
w((18.21,12.8),(18.21,19.19))    # hall/bedB|bedC
w((11.41,13.79),(18.21,13.79))    # bedA/bedB|hall
w((14.81,13.79),(14.81,19.19))   # bedA|bedB
# U1 boundary
w((12.2,6.9),(12.2,12.22),0.08)  # U1|U0
w((14.18,12.22),(14.18,13.79),0.08) # U1|stair bar east (core)
w((11.41,13.79),(11.41,19.19),0.08) # U1 bedA|stair spine (core)
w((21.86,10.17),(21.86,12.95),0.15)  # balcony|living
# core walls already drawn along faces above.

# labels (rotated -> xy)
labels=[]
def lab(u,t,p): labels.append({"at":xy(p),"type":t,**({"unit":u} if u is not None else {})})
lab(0,'bedroom',(10.3,9.0)); lab(0,'living',(6.7,9.0)); lab(0,'kitchen',(3.9,8.0))
lab(0,'bathroom',(3.9,11.0)); lab(0,'corridor',(8.5,11.7))
lab(2,'bedroom',(0.0,9.0)); lab(2,'bedroom',(0.0,13.5)); lab(2,'corridor',(2.3,12.0))
lab(2,'bathroom',(-0.3,17.7)); lab(2,'living',(4.0,17.3)); lab(2,'kitchen',(4.4,13.8))
lab(2,'corridor',(6.5,13.8)); lab(2,'balcony',(-2.27,10.4))
lab(1,'kitchen',(16.6,8.2)); lab(1,'bathroom',(13.2,11.0)); lab(1,'bathroom',(13.2,8.2))
lab(1,'corridor',(15.5,11.5)); lab(1,'living',(19.7,9.5))
lab(1,'bedroom',(13.1,16.5)); lab(1,'bedroom',(16.5,16.5)); lab(1,'bedroom',(20.0,16.5))
lab(1,'balcony',(22.4,11.5))

doors=[]
def door(p,wd,k): doors.append({"at":xy(p),"width":wd,"kind":k})
# entrances (direct to staircase)
door((11.0,12.22),1.0,'entrance')   # U0 hall -> bar south
door((7.04,12.8),1.0,'entrance')    # U2 hall2 -> bar west
door((14.18,13.0),1.0,'entrance')   # U1 hall -> bar east
# U0 room doors
door((10.0,11.2),0.9,'room')  # bed->hall
door((6.5,11.2),0.9,'room')   # living->hall
door((5.0,11.7),0.9,'room')   # bath->hall
# U2
door((1.8,9.0),0.9,'room')    # bed1->hall
door((1.8,13.5),0.9,'room')   # bed2->hall
door((2.3,15.5),0.9,'room')   # hall->living
door((1.0,17.0),0.9,'room')   # bath->living
door((6.5,15.5),0.9,'room')   # hall2->living
door((-1.69,10.4),0.9,'room') # balcony->bed2
# U1
door((14.18,11.0),0.9,'room') # bath1->hall
door((14.18,8.8),0.9,'room')  # bath2->hall
door((14.5,13.79),0.9,'room') # bedA->hall
door((16.0,13.79),0.9,'room') # bedB->hall
door((18.21,13.3),0.9,'room') # bedC->hall
door((21.86,11.5),0.9,'room') # balcony->living

# round coords
def rnd(o):
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    if isinstance(o,list): return [rnd(v) for v in o]
    if isinstance(o,float): return round(o,2)
    return o
out={"facade":FACADE,"walls":rnd(W),"labels":rnd(labels),"doors":rnd(doors)}
json.dump(out,open('/home/agent/work/layout.json','w'))
# simulate
res,comps,free=simulate(None,W,labels,doors,facade=FACADE)
tot={}
for l,p in res:
    a=p.area if p else 0
    u=l.get('unit','-')
    print(u,l['type'],round(a,2))
    if u!='-': tot[u]=tot.get(u,0)+a
print('nets', {k:round(v,1) for k,v in tot.items()})
claimed=unary_union([p for _,p in res if p])
print('unused', round(free.difference(claimed).area,2), 'coverage', round((OUT.area-free.difference(claimed).area)/OUT.area,4))
