import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
CTYPES = [c['type'] for c in D['cores']]
p0 = np.array([0.0, 10.67]); p1 = np.array([58.49, 0.0])
ANG = math.atan2(*(p1 - p0)[::-1]); c, s = math.cos(-ANG), math.sin(-ANG)
R = np.array([[c, -s], [s, c]])
rot = lambda p: tuple(R @ np.array(p))

fac = L['facade']
interior = OUT.buffer(-fac, join_style=2)
def wpoly(w): return LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
WU = unary_union([wpoly(w) for w in L['walls']])
free = interior.difference(WU).difference(unary_union(CORES))
regs = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 1e-6]

# label assignment
lab_of = {}
for l in L['labels']:
    p = Point(l['at'])
    hit = [i for i,r in enumerate(regs) if r.contains(p)]
    assert len(hit)==1, ('label', l, hit)
    lab_of[hit[0]] = l
print('regions', len(regs), 'labeled', len(lab_of))
unused = [(i, r.area) for i,r in enumerate(regs) if i not in lab_of]
print('unused', [(i, round(a,3)) for i,a in unused], 'total %.3f'%sum(a for _,a in unused))

# region adjacency via doors
def side_regions(d):
    p = Point(d['at']); best=None
    for w in L['walls']:
        ls = LineString(w['path']); dist = ls.distance(p)
        if dist <= w['thickness']/2+0.03 and (best is None or dist<best[0]): best=(dist,w)
    if best is None: return None
    w = best[1]; coords=list(LineString(w['path']).coords); seg=None
    for a,b in zip(coords[:-1],coords[1:]):
        if LineString([a,b]).distance(p)<0.05: seg=(a,b); break
    if seg is None: seg=(coords[0],coords[1])
    dx,dy=seg[1][0]-seg[0][0],seg[1][1]-seg[0][1]; n=math.hypot(dx,dy)
    nx,ny=-dy/n,dx/n; off=w['thickness']/2+0.08
    res=[]
    for sgn in (1,-1):
        pp=Point(d['at'][0]+sgn*nx*off, d['at'][1]+sgn*ny*off)
        ri=next((i for i,r in enumerate(regs) if r.contains(pp)), None)
        ci=next((i for i,co in enumerate(CORES) if co.contains(pp) or co.distance(pp)<0.02), None)
        res.append((ri,ci))
    return res

adj={i:set() for i in range(len(regs))}
core_adj={i:set() for i in range(len(regs))}  # region -> core indices
door_info=[]
for d in L['doors']:
    sr = side_regions(d)
    if sr is None:
        print('DOOR NOT ON WALL', d); continue
    (ra,ca),(rb,cb)=sr
    if ra is not None and rb is not None:
        adj[ra].add(rb); adj[rb].add(ra)
    if ca is not None and rb is not None: core_adj[rb].add(ca)
    if cb is not None and ra is not None: core_adj[ra].add(cb)
    door_info.append((d,ra,rb,ca,cb))

# public corridor regions
pub = [i for i,l in lab_of.items() if l['type']=='corridor' and 'unit' not in l]
print('public corridor regions:', pub, 'areas', [round(regs[i].area,2) for i in pub])
# entrance doors must connect a unit room to public corridor
for un in range(D['units']):
    ents=[(d,ra,rb) for (d,ra,rb,ca,cb) in door_info if d['kind']=='entrance']
    ok=False
    for (d,ra,rb) in ents:
        labs=[lab_of.get(x) for x in (ra,rb)]
        us=[l.get('unit') for l in labs if l]
        types=[l['type'] for l in labs if l]
        if un in us and 'corridor' in types and any(l is not None and 'unit' not in l for l in labs):
            ok=True
    print('unit',un,'entrance->public corridor:', ok)

# corridor reaches stairs
stair_idx=[i for i,t in enumerate(CTYPES) if t=='staircase']
for pr in pub:
    seen={pr}; st=[pr]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    reached=set()
    for x in seen: reached |= core_adj.get(x,set())
    print('corridor region',pr,'reaches cores',sorted(reached),'stairs',sorted(reached & set(stair_idx)))

# habitable rooms touch facade band (kitchens may light onto an open loggia)
facband = OUT.difference(interior)
balc_facade = any(regs[i].distance(facband) < 0.02 for i,l in lab_of.items() if l['type']=='balcony')
for i,l in lab_of.items():
    if l['type'] in ('living','bedroom'):
        if regs[i].distance(facband) >= 0.02: print('NO FACADE ACCESS', l, 'area %.2f'%regs[i].area)
    if l['type']=='kitchen':
        if regs[i].distance(facband) >= 0.02:
            # adjacent to a facade-touching balcony?
            adj_balc = any(regs[i].distance(regs[j])<0.25 and lab_of[j]['type']=='balcony' and regs[j].distance(facband)<0.02 for j in lab_of)
            print('kitchen interior (loggia light: %s)'%adj_balc, l, 'area %.2f'%regs[i].area)

# min room areas
for i,l in lab_of.items():
    a=regs[i].area
    mn={'living':12,'bedroom':9,'kitchen':5,'bathroom':3,'corridor':2,'storeroom':1,'balcony':2}.get(l['type'],0)
    if a<mn: print('SMALL ROOM', l, round(a,2))

# door overlap / spacing along walls
for w in L['walls']:
    ls=LineString(w['path'])
    ds=[d for d in L['doors'] if ls.distance(Point(d['at']))<=w['thickness']/2+0.03]
    # project onto wall
    proj=sorted([(ls.project(Point(d['at'])), d['width'], d) for d in ds])
    for (p1_,w1,d1),(p2_,w2,d2) in zip(proj[:-1],proj[1:]):
        if p2_-p1_ < (w1+w2)/2 - 0.01:
            print('DOOR OVERLAP', d1['at'], d2['at'])
    for p_,w_,d_ in proj:
        if p_-w_/2 < -0.01 or p_+w_/2 > ls.length+0.01:
            print('DOOR OFF WALL END', d_['at'], 'proj %.2f len %.2f'%(p_,ls.length))

# walls inside outline
for w in L['walls']:
    ls=LineString(w['path'])
    if not OUT.buffer(0.02).contains(ls):
        print('WALL OUTSIDE OUTLINE', w['path'])

# unit net + room count
nets={}; rc={}
for i,l in lab_of.items():
    un=l.get('unit')
    if un is None: continue
    if l['type']!='balcony': nets[un]=nets.get(un,0)+regs[i].area
    rc.setdefault(un,{'living':0,'bedroom':0,'kitchen':0})
    if l['type'] in rc[un]: rc[un][l['type']]+=1
for un in range(D['units']):
    rooms=rc[un]['living']+rc[un]['bedroom']+0.5*rc[un]['kitchen']
    tgt=D['programme'][un]
    print('unit',un,'net %.2f/%d (%+.1f%%)'%(nets[un],tgt['net_area'],100*(nets[un]-tgt['net_area'])/tgt['net_area']),
          'rooms %.1f/%.1f'%(rooms,tgt['rooms']), 'OK' if abs(rooms-tgt['rooms'])<0.01 else 'ROOMCOUNT MISMATCH')
# demising: unit rooms must not touch a core without a wall between
for i,l in lab_of.items():
    if 'unit' not in l: continue
    for ci,co in enumerate(CORES):
        if regs[i].distance(co) < 0.005:
            contact = regs[i].boundary.intersection(co.boundary.buffer(0.02))
            print('DEMISING TOUCH unit',l['unit'],l['type'],'core',ci,CTYPES[ci],'len %.2f'%contact.length)
print('ALL CHECKS DONE')
