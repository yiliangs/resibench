import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
TH=math.radians(22.56951721065301);C,S=math.cos(TH),math.sin(TH)
def uv(p):x,y=p;return(x*C+y*S,-x*S+y*C)
out=Polygon([uv(p) for p in inp['outline']])
cores=[Polygon([uv(p) for p in c['polygon']]) for c in inp['cores']]
core_u=unary_union(cores)
inner=out.buffer(-lay['facade'])
# wall bands in uv
def band(w):
    pts=[uv(p) for p in w['path']]
    return LineString(pts).buffer(w['thickness']/2,cap_style=2,join_style=2)
walls=[band(w) for w in lay['walls'] if w['thickness']>0]
walls_u=unary_union(walls)
free=inner.difference(core_u).difference(walls_u)
lines=unary_union([inner.boundary,core_u.boundary,walls_u.boundary])
cells=[c for c in polygonize(lines) if c.area>1e-6 and c.intersection(free).area>0.99*c.area]
# label cells
lab={}
for L in lay['labels']:
    p=Point(uv(L['at']))
    cc=[c for c in cells if c.contains(p)]
    lab[(L['type'],L.get('unit'))]=cc[0] if cc else None
# door openings -> connect cells
openings=[]
for d in lay['doors']:
    u,v=uv(d['at']); w=d['width']
    # determine orientation from nearest wall: try both, pick the one along a wall
    openings.append((u,v,w,d['kind']))
# build connectivity by cutting doors
def cut(u,v,w,orient):
    if orient=='h': return box(u-w/2,v-0.3,u+w/2,v+0.3)
    return box(u-0.3,v-w/2,u+0.3,v+w/2)
# find orientation: door lies on a wall centreline; test which orientation overlaps wall band
wall_uv_lines=[LineString([uv(p) for p in w['path']]) for w in lay['walls'] if w['thickness']>0]
conn=[]
for u,v,w,kind in openings:
    best=None
    for orient in ('h','v'):
        b=cut(u,v,w,orient)
        # overlap with wall band
        ov=b.intersection(walls_u).area
        if best is None or ov>best[0]: best=(ov,orient)
    orient=best[1]
    conn.append(cut(u,v,w,orient))
walls_open=walls_u.difference(unary_union(conn))
free_o=inner.difference(core_u).difference(walls_open)
lines_o=unary_union([inner.boundary,core_u.boundary,walls_open.boundary])
cells_o=[c for c in polygonize(lines_o) if c.area>1e-6 and c.intersection(free_o).area>0.99*c.area]
# map each original label to its open-cell
def cell_of(pt,cells):
    for c in cells:
        if c.contains(pt): return c
    return None
# group labels by open cell
from collections import defaultdict
groups=defaultdict(list)
for L in lay['labels']:
    p=Point(uv(L['at']))
    c=cell_of(p,cells_o)
    groups[id(c)].append((L['type'],L.get('unit')))
print('OPEN CONNECTIVITY GROUPS:')
for k,g in groups.items():
    print('  ',g)
# check each unit connected & entrance to corridor/stair
print()
for un in range(6):
    spaces=[(t,u) for (t,u) in [(L['type'],L.get('unit')) for L in lay['labels']] if u==un]
    # find open cells containing this unit's labels
    ids=set()
    for L in lay['labels']:
        if L.get('unit')==un:
            c=cell_of(Point(uv(L['at'])),cells_o); ids.add(id(c))
    print('unit',un,'open cells:',len(ids),'(should be 1)')
