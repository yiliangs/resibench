import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from build import outline, coreU, facade_band, cores, xy, uv, FAC

obj = json.load(open('/home/agent/work/layout.json'))

def wall_solids(walls):
    sol=[facade_band, coreU]; zero=[]
    for w in walls:
        pts=[tuple(p) for p in w['path']]; t=w['thickness']
        if t>0: sol.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
        else: zero.append(LineString(pts))
    return unary_union(sol), zero

solid, zero = wall_solids(obj['walls'])
free = outline.difference(solid)
cells=[c for c in polygonize(unary_union([free.boundary]+zero)) if free.contains(c.representative_point())]

def cell_of(pt):
    p=Point(pt)
    for c in cells:
        if c.contains(p): return c
    return None

# label matching + areas
print('=== rooms ===')
tot={}; label_cells=[]
for lab in obj['labels']:
    c=cell_of(lab['at'])
    if c is None: print('  !! label not in room', lab); continue
    label_cells.append((lab,c))
    u=lab.get('unit')
    print(f"  {lab['type']:10s} u={u} {c.area:6.2f}")
    if u is not None: tot[u]=tot.get(u,0)+c.area
print('net totals', {k:round(v,2) for k,v in tot.items()}, 'targets {0:93,1:87}')

# room convention check
from collections import Counter
cnt={0:Counter(),1:Counter()}
for lab,c in label_cells:
    if lab.get('unit') is not None: cnt[lab['unit']][lab['type']]+=1
for u in (0,1):
    rooms=cnt[u]['living']+cnt[u]['bedroom']+0.5*cnt[u]['kitchen']
    print(f'unit {u} convention rooms={rooms} (need {3.5 if u==0 else 2.5}) counts={dict(cnt[u])}')

# doors on walls + connectivity
def door_opening(d):
    p=Point(d['at']); best=None
    for w in obj['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(p) < 0.06:
            # direction: find nearest segment
            coords=list(ls.coords); 
            for a,b in zip(coords[:-1],coords[1:]):
                seg=LineString([a,b])
                if seg.distance(p)<0.06:
                    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
                    best=(dx,dy,w['thickness']); break
        if best: break
    if best is None: return None
    dx,dy,t=best
    nx,ny=-dy,dx
    hw=d['width']/2; ht=t/2+0.02
    cx,cy=d['at']
    poly=Polygon([(cx-dx*hw-nx*ht,cy-dy*hw-ny*ht),(cx+dx*hw-nx*ht,cy+dy*hw-ny*ht),
                  (cx+dx*hw+nx*ht,cy+dy*hw+ny*ht),(cx-dx*hw+nx*ht,cy-dy*hw+ny*ht)])
    return poly

opens=[]
print('=== doors ===')
for d in obj['doors']:
    op=door_opening(d)
    if op is None: print('  !! door not on wall', d); continue
    opens.append(op)
solid2 = solid.difference(unary_union(opens))
free2 = outline.difference(solid2)
cells2=list(free2.geoms) if free2.geom_type=='MultiPolygon' else [free2]
def comp_of(pt):
    p=Point(pt)
    for c in cells2:
        if c.contains(p): return c
    return None
corr=[lab for lab in obj['labels'] if lab['type']=='corridor' and lab.get('unit') is None][0]
cc=comp_of(corr['at'])
print('public corridor comp area', round(cc.area,2) if cc else None)
for u in (0,1):
    ok=True
    for lab in obj['labels']:
        if lab.get('unit')==u:
            c=comp_of(lab['at'])
            if c is None or not c.equals(cc):
                # check intersection equality by area of symmetric difference
                if c is None or c.symmetric_difference(cc).area>0.01:
                    ok=False; print(f'  !! unit {u} {lab["type"]} not connected to public corridor')
    print(f'unit {u} all rooms connected to corridor: {ok}')
# corridor touches stair?
stair=cores[0]
corr_cell=cell_of(corr['at'])
print('corridor touches stair:', corr_cell.distance(stair)<0.02, 'dist', round(corr_cell.distance(stair),3))

# demising: unit rooms must not touch core or other unit without wall
print('=== adjacency ===')
for lab,c in label_cells:
    u=lab.get('unit')
    if u is None: continue
    for i,core in enumerate(cores):
        if c.distance(core)<0.005 and c.intersection(core).length>0.05:
            print(f'  !! unit {u} {lab["type"]} touches core {i} without wall')
unused = unary_union(cells).area - unary_union([c for _,c in label_cells]).area
print('unused area', round(unused,2))
