import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])
p1 = np.array([1.39,28.73]); p2 = np.array([15.01,34.38])
u = (p2-p1)/np.linalg.norm(p2-p1); v = np.array([-u[1],u[0]])
O = np.array([0.0,28.04]); R = np.array([u,v])
def to_world(pts): return np.asarray(pts,float) @ R + O
def to_local(pts): return (np.asarray(pts,float)-O) @ R.T
FAC = 0.3
L=0.13; Rr=21.0; T=0.1; B=-31.0
XL=10.55; XR=13.59
DT=0.2; PT=0.1

# cell: (name, x0,x1,y0,y1, unit, type, core?)  unit=None for public corridor / core
cells=[]
def C(name,x0,x1,y0,y1,unit,typ,core=False):
    cells.append(dict(name=name,x0=x0,x1=x1,y0=y0,y1=y1,unit=unit,typ=typ,core=core))
# cores
C('stair',7.5,11.23,-15.45,-11.56,None,'core',True)
C('lift',13.34,15.85,-15.45,-11.56,None,'core',True)
C('shaft',9.35,10.3,-21.85,-21.5,None,'core',True)
# public corridor spine
C('corA',XL,XR,T,-11.56,None,'corridor')
C('corB',11.23,13.34,-11.56,-15.45,None,'corridor')
C('corC',XL,XR,-15.45,B,None,'corridor')
# ---- LEFT ----
# unit0
C('u0_liv',L,6.0,T,-3.8,0,'living')
C('u0_kit',6.0,9.0,T,-3.8,0,'kitchen')
C('u0_hall',9.0,XL,T,-1.7,0,'corridor')
C('u0_bath',9.0,XL,-1.7,-3.8,0,'bathroom')
# unit1 main: west rooms + passage + east services
C('u1_liv',L,5.8,-3.8,-8.3,1,'living')
C('u1_bA',L,5.8,-8.3,-11.56,1,'bedroom')
C('u1_bB',L,5.8,-11.56,-15.45,1,'bedroom')
C('u1_pass',5.8,6.9,-3.8,-11.56,1,'corridor')
C('u1_wpass',5.8,7.5,-11.56,-15.45,1,'corridor')
C('u1_kit',6.9,XL,-3.8,-7.6,1,'kitchen')
C('u1_hall',6.9,XL,-7.6,-9.5,1,'corridor')
C('u1_bath',6.9,XL,-9.5,-11.56,1,'bathroom')
# unit2
C('u2_b1',L,4.7,-15.45,-19.2,2,'bedroom')
C('u2_b2',L,4.7,-19.2,-22.92,2,'bedroom')
C('u2_liv',1.83,5.0,-26.4,B,2,'living')
C('u2_b3',5.0,8.0,-26.4,B,2,'bedroom')
C('u2_b4',8.0,XL,-26.4,B,2,'bedroom')
C('u2_hall',4.7,8.0,-15.45,-22.0,2,'corridor')
C('u2_kit',8.0,XL,-15.45,-19.0,2,'kitchen')
C('u2_bath1',8.0,XL,-19.0,-22.0,2,'bathroom')
C('u2_st1',4.7,8.0,-22.0,-26.4,2,'corridor')
C('u2_st2',1.83,4.7,-22.92,-26.4,2,'storeroom')
C('u2_bath2',8.0,XL,-22.0,-26.4,2,'bathroom')
# ---- RIGHT ----
# unit5
C('u5_liv',16.6,Rr,T,-4.9,5,'living')
C('u5_bA',16.6,Rr,-4.9,-8.7,5,'bedroom')
C('u5_bB',16.6,Rr,-8.7,-11.56,5,'bedroom')
C('u5_kit',XR,16.6,T,-3.1,5,'kitchen')
C('u5_hall',XR,16.6,-3.1,-7.7,5,'corridor')
C('u5_pass',15.3,16.6,-7.7,-11.56,5,'corridor')
C('u5_b1',XR,15.3,-7.7,-10.7,5,'bathroom')
C('u5_st',XR,15.3,-10.7,-11.56,5,'storeroom')
C('u5_wpass',15.85,17.25,-11.56,-15.9,5,'corridor')
C('u5_bC',17.25,Rr,-11.56,-15.9,5,'bedroom')
C('u5_b2',15.85,Rr,-15.9,-16.6,5,'bathroom')
C('u5_st3',XR,15.85,-15.45,-16.6,5,'storeroom')
# unit4
C('u4_liv',16.6,Rr,-16.6,-20.6,4,'living')
C('u4_bA',16.6,Rr,-20.6,-24.3,4,'bedroom')
C('u4_kit',XR,16.6,-16.6,-20.6,4,'kitchen')
C('u4_bath',XR,16.6,-20.6,-24.3,4,'bathroom')
# unit3
C('u3_liv',16.6,Rr,-24.3,-27.6,3,'living')
C('u3_bA',16.6,Rr,-27.6,B,3,'bedroom')
C('u3_kit',XR,16.6,-24.3,-27.6,3,'kitchen')
C('u3_bath',XR,16.6,-27.6,B,3,'bathroom')

# open-plan edges (same unit, thickness 0): pairs of cell names
OPEN={('u0_liv','u0_kit'),('u4_kit','u4_liv'),('u3_kit','u3_liv'),('u1_pass','u1_wpass'),('u1_hall','u1_pass'),('u5_pass','u5_wpass'),('u5_kit','u5_liv')}

def edge_key(orient,coord,a,b):
    return (orient,round(coord,4),round(min(a,b),4),round(max(a,b),4))

# gather edges
from collections import defaultdict
edges=defaultdict(list)  # (orient,coord) -> list of (a,b,cell)
for c in cells:
    x0,x1,y0,y1=c['x0'],c['x1'],c['y0'],c['y1']
    edges[('v',x0)].append((min(y0,y1),max(y0,y1),c))
    edges[('v',x1)].append((min(y0,y1),max(y0,y1),c))
    edges[('h',y0)].append((min(x0,x1),max(x0,x1),c))
    edges[('h',y1)].append((min(x0,x1),max(x0,x1),c))

def thickness(ca,cb):
    if ca['core'] and cb['core']: return None
    if ca['core'] or cb['core']:
        # unit vs core -> wall; corridor vs core -> open
        other = cb if ca['core'] else ca
        if other['unit'] is None: return None
        return DT
    ua,ub=ca['unit'],cb['unit']
    if ua is None and ub is None:
        return None  # public corridor continuous
    if ua is None or ub is None:
        return DT  # corridor vs unit
    if ua!=ub: return DT
    if (ca['name'],cb['name']) in OPEN or (cb['name'],ca['name']) in OPEN: return 0.0
    return PT

walls=[]  # (orient,coord,a,b,th)
for (orient,coord),lst in edges.items():
    # build coverage intervals with the cells on each side
    pts=sorted(set([a for a,b,c in lst]+[b for a,b,c in lst]))
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        if b-a<1e-6: continue
        mid=(a+b)/2
        covering=[c for aa,bb,c in lst if aa-1e-6<=mid<=bb+1e-6]
        if len(covering)==2:
            th=thickness(covering[0],covering[1])
            if th is None: continue
            walls.append((orient,coord,a,b,th))
        elif len(covering)==1:
            # boundary: facade if on outer rectangle, else exposed (notch/core gap) -> skip
            c=covering[0]
            onfacade=(orient=='v' and (abs(coord-L)<1e-6 or abs(coord-Rr)<1e-6)) or \
                     (orient=='h' and (abs(coord-T)<1e-6 or abs(coord-B)<1e-6))
            if onfacade: continue
            # exposed internal edge (e.g., notch) -> facade wall too
            walls.append((orient,coord,a,b,DT))
        else:
            pass

# merge collinear contiguous same-thickness
walls.sort(key=lambda w:(w[0],round(w[1],4),w[4],w[2]))
merged=[]
for w in walls:
    o,c,a,b,th=w
    if merged and merged[-1][0]==o and abs(merged[-1][1]-c)<1e-6 and abs(merged[-1][4]-th)<1e-6 and abs(merged[-1][3]-a)<1e-6:
        merged[-1][3]=b
    else:
        merged.append([o,c,a,b,th])
# convert to paths (local), overshoot ends into facade/perpendicular walls
def seg_path(o,c,a,b,th):
    ext=0.0 if th==0 else 0.0
    if o=='v':
        return [[c,a],[c,b]]
    else:
        return [[a,c],[b,c]]

wall_paths=[(seg_path(o,c,a,b,th),th) for o,c,a,b,th in merged]

# ---- measure ----
facade_band=OUTLINE.difference(OUTLINE.buffer(-FAC))
cores=[]
for c in DATA['cores']:
    poly=c['polygon']
    cores.append(Polygon(poly['exterior'],poly.get('holes',[])) if isinstance(poly,dict) else Polygon(poly))
core_u=unary_union(cores)
def band(path,th):
    ls=LineString(to_world(path))
    return ls.buffer(max(th,0.002)/2,cap_style=2,join_style=2)
wu=unary_union([band(p,th) for p,th in wall_paths])
free=OUTLINE.difference(facade_band).difference(core_u).difference(wu)
polys=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]
# assign each region to cell containing its representative point (local)
def cell_at(lx,ly):
    for c in cells:
        if c['core']: continue
        if c['x0']-0.05<=lx<=c['x1']+0.05 and min(c['y0'],c['y1'])-0.05<=ly<=max(c['y0'],c['y1'])+0.05:
            return c
    return None
unit_area=defaultdict(float)
unmatched=[]
report=[]
for g in polys:
    rp=g.representative_point(); lx,ly=to_local([[rp.x,rp.y]])[0]
    c=cell_at(lx,ly)
    if c is None:
        unmatched.append((round(g.area,2),round(lx,2),round(ly,2)))
    else:
        report.append((c['name'],c['unit'],c['typ'],round(g.area,2)))
        if c['unit'] is not None: unit_area[c['unit']]+=g.area
print('REGIONS',len(polys))
for r in sorted(report,key=lambda r:(r[1] if r[1] is not None else -1,r[0])):
    print(r)
print('UNMATCHED',unmatched)
print('UNIT NET AREAS:')
targets={0:34,1:99,2:134,3:43,4:53,5:101}
for k in sorted(unit_area):
    print(k,round(unit_area[k],2),'target',targets[k],'diff',round(unit_area[k]-targets[k],2))
print('corridor area',round(sum(g.area for g in polys if (cell_at(*to_local([[g.representative_point().x,g.representative_point().y]])[0]) or {}).get('unit') is None and not (cell_at(*to_local([[g.representative_point().x,g.representative_point().y]])[0]) or {}).get('core')),2))

# ================= DOORS (local coords) =================
doors_local=[
 (XL,-0.9,1.0,'entrance'),(9.0,-0.9,0.8,'room'),(10.0,-1.7,0.7,'room'),
 (XL,-8.5,1.0,'entrance'),(9.0,-7.6,0.8,'room'),(5.8,-6.0,0.8,'room'),
 (5.8,-10.0,0.8,'room'),(5.8,-13.5,0.8,'room'),(9.0,-9.5,0.7,'room'),
 (XL,-17.0,1.0,'entrance'),(8.0,-17.0,0.9,'room'),(4.7,-17.5,0.8,'room'),
 (4.7,-20.5,0.8,'room'),(8.0,-20.5,0.7,'room'),(6.0,-22.0,0.9,'room'),
 (4.7,-24.0,0.8,'room'),(4.85,-26.4,0.9,'room'),(5.0,-28.5,0.8,'room'),
 (8.0,-28.5,0.8,'room'),(9.0,-22.0,0.7,'room'),(9.0,-26.4,0.7,'room'),
 (XR,-5.5,1.0,'entrance'),(15.0,-3.1,0.8,'room'),(16.6,-4.0,0.9,'room'),
 (16.6,-6.5,0.8,'room'),(16.0,-7.7,0.9,'room'),(16.6,-10.0,0.8,'room'),
 (15.3,-9.0,0.7,'room'),(14.0,-10.7,0.7,'room'),(17.25,-13.5,0.8,'room'),
 (16.5,-15.9,0.7,'room'),(15.85,-15.7,0.7,'room'),
 (XR,-18.5,1.0,'entrance'),(18.5,-20.6,0.8,'room'),(15.0,-20.6,0.7,'room'),
 (XR,-26.0,1.0,'entrance'),(18.5,-27.6,0.8,'room'),(15.0,-27.6,0.7,'room'),
]

def r2(p): return [round(float(p[0]),2),round(float(p[1]),2)]
out={'facade':FAC,
     'walls':[{'path':[r2(to_world([pt])[0]) for pt in path],'thickness':th} for path,th in wall_paths],
     'labels':[],
     'doors':[{'at':r2(to_world([[x,y]])[0]),'width':w,'kind':k} for x,y,w,k in doors_local]}
# labels: one per extracted region
for g in polys:
    rp=g.representative_point(); lx,ly=to_local([[rp.x,rp.y]])[0]
    c=cell_at(lx,ly)
    if c is None: continue
    lab={'at':r2([rp.x,rp.y]),'type':c['typ']}
    if c['unit'] is not None: lab['unit']=c['unit']
    out['labels'].append(lab)
json.dump(out,open('/home/agent/work/layout.json','w'))
print('WROTE layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))

# ================= VERIFY =================
# door -> pair of cells via shared edge containing door point
def cells_at_edge(x,y):
    # find two cells whose shared boundary contains (x,y)
    res=[]
    for c in cells:
        if c['core']: continue
        x0,x1=c['x0'],c['x1']; y0,y1=min(c['y0'],c['y1']),max(c['y0'],c['y1'])
        onv=(abs(x-x0)<1e-6 or abs(x-x1)<1e-6) and y0-1e-6<=y<=y1+1e-6
        onh=(abs(y-c['y0'])<1e-6 or abs(y-c['y1'])<1e-6) and x0-1e-6<=x<=x1+1e-6
        if onv or onh: res.append(c)
    return res
import itertools
adj=defaultdict(set)
for x,y,w,k in doors_local:
    cs=cells_at_edge(x,y)
    names=[c['name'] for c in cs]
    if len(cs)!=2:
        print('DOOR WARN',x,y,k,names)
    for a,b in itertools.combinations(names,2):
        adj[a].add(b); adj[b].add(a)
for a,b in OPEN:
    adj[a].add(b); adj[b].add(a)
# connectivity per unit
cell_by_name={c['name']:c for c in cells}
corridor_names=[c['name'] for c in cells if c['unit'] is None and not c['core']]
def connected(start,goals):
    seen={start}; stack=[start]
    while stack:
        n=stack.pop()
        for m in adj[n]:
            if m not in seen: seen.add(m); stack.append(m)
    return all(g in seen for g in goals)
print('--- connectivity ---')
for u in range(6):
    names=[c['name'] for c in cells if c['unit']==u]
    # entrance cell = cell touching corridor via entrance door
    ok=all(connected(names[0],[n]) for n in names)
    # link to corridor: find entrance door cell
    link=False
    for x,y,w,k in doors_local:
        if k!='entrance': continue
        cs=cells_at_edge(x,y)
        us=[c for c in cs if c['unit']==u]
        cor=[c for c in cs if c['unit'] is None]
        if us and cor:
            if connected(us[0]['name'],names): link=True
    print('unit',u,'rooms',len(names),'internal_connected',ok,'corridor_link',link)
# room counts
print('--- room counts ---')
for u in range(6):
    liv=sum(1 for c in cells if c['unit']==u and c['typ']=='living')
    bed=sum(1 for c in cells if c['unit']==u and c['typ']=='bedroom')
    kit=sum(1 for c in cells if c['unit']==u and c['typ']=='kitchen')
    print('unit',u,'living',liv,'bed',bed,'kitchen',kit,'rooms=',liv+bed+0.5*kit)
