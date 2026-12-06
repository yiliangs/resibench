import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict

DATA = json.load(open('/home/agent/work/input.json'))
d = np.array([3,-2])/math.sqrt(13); n = np.array([2,3])/math.sqrt(13)
OFF_U = -(np.array([0.28,31.0])@d); OFF_V = np.array([15.38,19.36])@n
def rot(p):
    p=np.asarray(p,float); return np.array([p@d+OFF_U, p@n-OFF_V])
def inv(q):
    q=np.asarray(q,float); u=q[0]-OFF_U; v=q[1]+OFF_V
    return np.array([u*d[0]+v*n[0], u*d[1]+v*n[1]])
ro = Polygon([rot(v) for v in DATA['outline']])
rc = [Polygon([rot(v) for v in c['polygon']]) for c in DATA['cores']]
FAC=0.2
usable = ro.buffer(-FAC)
vC_NW=9.82; vC_SE=11.59
def R(u0,u1,v0,v1): return Polygon([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])

# boundaries
E0=12.8; U2=18.4; U3=23.5; B6=42.0; U5=35.6
spaces=[]
def add(poly,typ,unit=None):
    spaces.append(dict(poly=poly,typ=typ,unit=unit)); return len(spaces)-1
# public corridor (extend up to facade to absorb bays)
add(R(0,8.34,vC_NW,20).intersection(usable),'corridor')
add(R(10.91,27.39,vC_NW,20).intersection(usable),'corridor')
add(R(29.79,38.22,vC_NW,20).intersection(usable),'corridor')
add(R(37.6,46.48,vC_SE,20).intersection(usable),'corridor')
add(R(48.88,57.31,vC_SE,20).intersection(usable),'corridor')
add(R(48.88,49.3,7.95,20).intersection(usable),'corridor')
vm=5.2
# unit1 3.5 (66) u[0,8.34]
add(R(0,1.4,0,vm),'balcony',1); add(R(1.4,4.6,0,vm),'living',1); add(R(4.6,6.5,0,vm),'bedroom',1); add(R(6.5,8.34,0,vm),'bedroom',1)
add(R(0,2.6,vm,vC_NW),'kitchen',1); add(R(2.6,4.6,vm,7.4),'bathroom',1)
add(R(2.6,4.6,7.4,vC_NW),'corridor',1); add(R(4.6,8.34,vm,vC_NW),'corridor',1)
# unit0 1.5 (32) below1 + east
add(R(8.34,10.91,0,3.4),'living',0); add(R(8.34,10.91,3.4,6.10),'kitchen',0)
add(R(10.91,E0,0,vm),'dining',0); add(R(10.91,E0,vm,7.4),'bathroom',0)
add(R(10.91,E0,7.4,vC_NW),'corridor',0)
# unit2 2.5 (55)
a,b=E0,U2
add(R(a,a+3.3,0,vm),'living',2); add(R(a+3.3,b,0,vm),'bedroom',2)
add(R(a,a+2.1,vm,vC_NW),'kitchen',2); add(R(a+2.1,a+3.9,vm,7.4),'bathroom',2)
add(R(a+2.1,b,7.4,vC_NW),'corridor',2); add(R(a+3.9,b,vm,7.4),'corridor',2)
# unit3 2.5 (51)
a,b=U2,U3
add(R(a,a+3.1,0,vm),'living',3); add(R(a+3.1,b,0,vm),'bedroom',3)
add(R(a,a+2.0,vm,vC_NW),'kitchen',3); add(R(a+2.0,a+3.7,vm,7.4),'bathroom',3)
add(R(a+2.0,b,7.4,vC_NW),'corridor',3); add(R(a+3.7,b,vm,7.4),'corridor',3)
# unit4 2.5 (51) u[U3,27.39]+below2
a,b=U3,27.39
add(R(a,b,0,vm),'living',4); add(R(27.39,29.79,0,3.6),'bedroom',4)
add(R(27.39,29.79,3.6,6.06),'bathroom',4); add(R(a,b,vm,7.4),'kitchen',4)
add(R(a,b,7.4,vC_NW),'corridor',4)
# unit5 2.5 (55) u[29.79,U5]+balcony jog
a,b=29.79,U5
add(R(a,a+3.3,0,vm),'living',5); add(R(a+3.3,b,0,vm),'bedroom',5)
add(R(a,a+2.1,vm,vC_NW),'kitchen',5); add(R(a+2.1,a+3.9,vm,7.4),'bathroom',5)
add(R(a+2.1,b,7.4,vC_NW),'corridor',5); add(R(a+3.9,b,vm,7.4),'corridor',5)
add(R(U5,38.18,0,6.0),'balcony',5); add(R(U5,38.18,6.0,vC_NW),'storeroom',5)
# SE
vs0=1.87; vms=7.0
a,b=38.22,B6
add(R(a,b,vs0,4.6),'living',6); add(R(a,a+2.0,4.6,vms),'dining',6)
add(R(a+2.0,b,4.6,9.0),'kitchen',6); add(R(a+2.0,b,9.0,vC_SE),'bathroom',6)
add(R(a,a+2.0,vms,vC_SE),'corridor',6)
a,b=B6,46.48
add(R(a,a+3.0,vs0,vms),'living',7); add(R(a+3.0,b,vs0,vms),'bedroom',7)
add(R(a,a+2.2,vms,9.4),'kitchen',7); add(R(a+2.2,b,vms,9.4),'bathroom',7)
add(R(a,b,9.4,vC_SE),'corridor',7); add(R(46.48,49.3,vs0,5.0),'dining',7)
add(R(46.48,49.3,5.0,7.95),'corridor',7)
a,b=48.88,57.31
add(R(49.3,53.3,vs0,vms),'living',8); add(R(53.3,55.4,vs0,vms),'bedroom',8)
add(R(55.4,b,vs0,vms),'bedroom',8); add(R(49.3,51.7,vms,9.4),'kitchen',8)
add(R(51.7,53.7,vms,9.4),'bathroom',8); add(R(53.7,b,vms,9.4),'corridor',8)
add(R(49.3,b,9.4,vC_SE),'corridor',8)

def segs(geom):
    if geom.is_empty: return []
    if isinstance(geom,LineString): return [geom]
    out=[]
    for g in getattr(geom,'geoms',[]): out+=segs(g)
    return out
walls=[]
for i,j in itertools.combinations(range(len(spaces)),2):
    ui,uj=spaces[i]['unit'],spaces[j]['unit']
    if ui is None or ui!=uj: continue
    sh=spaces[i]['poly'].boundary.intersection(spaces[j]['poly'].boundary)
    for s in segs(sh):
        if s.length>0.05: walls.append((list(s.coords),0.08))
for s in spaces:
    if s['unit'] is None: continue
    for c in rc:
        for g in segs(s['poly'].boundary.intersection(c.boundary)):
            if g.length>0.05: walls.append((list(g.coords),0.12))
walls.append(([(0,vC_NW),(38.22,vC_NW)],0.18))
walls.append(([(38.18,vC_SE),(57.31,vC_SE)],0.18))
for uu in (E0,U2,U3): walls.append(([(uu,-0.3),(uu,vC_NW)],0.1))
walls.append(([(8.34,-0.3),(8.34,6.10)],0.1))
walls.append(([(29.79,-0.3),(29.79,6.06)],0.1))
walls.append(([(38.2,-0.3),(38.2,13.2)],0.1))
walls.append(([(B6,1.5),(B6,vC_SE)],0.1))
walls.append(([(49.3,1.5),(49.3,vC_SE)],0.1))

# analytic net
wb=unary_union([LineString(p).buffer(t/2,cap_style=2) for p,t in walls if t>0])
coreu=unary_union(rc)
net=defaultdict(float); balc=0
for s in spaces:
    if s['unit'] is None: continue
    g=s['poly'].difference(wb).difference(coreu).intersection(usable)
    if s['typ']=='balcony': balc+=g.area
    else: net[s['unit']]+=g.area
print('ANALYTIC net:')
for k in range(9):
    t=DATA['programme'][k]['net_area']; print(k,round(net[k],1),'target',t,'err%',round(100*(net[k]-t)/t,1))
print('sum',round(sum(net.values()),1),'balcony',round(balc,1))

# doors
doors=[]
def shared_edge(i,j):
    return [s for s in segs(spaces[i]['poly'].boundary.intersection(spaces[j]['poly'].boundary)) if s.length>0.05]
for i,s in enumerate(spaces):
    if s['unit'] is None: continue
    for j,t in enumerate(spaces):
        if t['unit'] is not None or t['typ']!='corridor': continue
        for g in shared_edge(i,j):
            if g.length>=0.9:
                m=g.interpolate(0.5,normalized=True); doors.append(((m.x,m.y),0.9,'entrance'))
    for c in rc:
        for g in segs(s['poly'].boundary.intersection(c.boundary)):
            if g.length>=0.9 and s['typ'] in ('corridor','living','kitchen','dining'):
                m=g.interpolate(0.5,normalized=True); doors.append(((m.x,m.y),0.9,'entrance'))
for i,j in itertools.combinations(range(len(spaces)),2):
    a,b=spaces[i],spaces[j]
    if a['unit'] is None or a['unit']!=b['unit']: continue
    if a['typ']=='balcony' or b['typ']=='balcony':
        for g in shared_edge(i,j):
            if g.length>=0.9:
                m=g.interpolate(0.5,normalized=True); doors.append(((m.x,m.y),0.9,'room'))
        continue
    for g in shared_edge(i,j):
        if g.length>=0.8:
            m=g.interpolate(0.5,normalized=True); doors.append(((m.x,m.y),0.8,'room'))

# coverage: outline minus unlabeled gap (facade+walls+cores+spaces cover)
spu=unary_union([s['poly'] for s in spaces]+[c for c in rc])
gap=ro.difference(spu).difference(wb)
print('gap (unused) area',round(gap.area,2),'coverage',round(1-gap.area/ro.area,3))

# ---- output ----
def r2(x): return round(float(x),2)
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for p,t in walls:
    if t<=0: continue
    out['walls'].append({'path':[[r2(x) for x in inv(c)] for c in p],'thickness':r2(t)})
for s in spaces:
    rp=s['poly'].representative_point()
    lab={'at':[r2(x) for x in inv((rp.x,rp.y))],'type':s['typ']}
    if s['unit'] is not None: lab['unit']=s['unit']
    out['labels'].append(lab)
for at,w,k in doors:
    out['doors'].append({'at':[r2(x) for x in inv(at)],'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
