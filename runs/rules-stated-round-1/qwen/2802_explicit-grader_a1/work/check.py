import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, transform
from shapely.strtree import STRtree

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
FAC = lay['facade']
inner = OUT.buffer(-FAC)
facade_band = OUT.difference(inner)

# wall polys
wp=[]
for w in lay['walls']:
    if w['thickness']<=0: continue
    ls = LineString(w['path'])
    wp.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
walls = unary_union(wp)
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])

# doors as openings (subtract from walls)
dpolys=[]
for d in lay['doors']:
    # find wall direction near door: sample nearest wall segment
    p=Point(d['at'])
    best=None;bd=1e9
    for w in lay['walls']:
        ls=LineString(w['path'])
        dd=ls.distance(p)
        if dd<bd: bd=dd;best=w
    ls=LineString(best['path'])
    # project to get tangent
    pr=ls.project(p); pt=ls.interpolate(pr)
    eps=0.05
    a=ls.interpolate(max(0,pr-eps)); b=ls.interpolate(min(ls.length,pr+eps))
    tx,ty=b.x-a.x,b.y-a.y; n=math.hypot(tx,ty); tx,ty=tx/n,ty/n
    nx,ny=-ty,tx
    hw=d['width']/2; ht=best['thickness']/2+0.02
    cx,cy=d['at']
    corners=[(cx+tx*hw+nx*ht,cy+ty*hw+ny*ht),(cx+tx*hw-nx*ht,cy+ty*hw-ny*ht),
             (cx-tx*hw-nx*ht,cy-ty*hw-ny*ht),(cx-tx*hw+nx*ht,cy-ty*hw+ny*ht)]
    dpolys.append(Polygon(corners))
doors=unary_union(dpolys)

solid = unary_union([facade_band, walls, cores])
free = OUT.difference(solid)
# connected components
comps=[]
if free.geom_type=='Polygon': comps=[free]
else: comps=[g for g in free.geoms if g.geom_type=='Polygon']
comps=[g for g in comps if g.area>0.05]
print('num spaces',len(comps),'total free area',round(sum(g.area for g in comps),2))

# assign labels
lab=lay['labels']
assigned={}
unit_area={}
for g in comps:
    hit=None
    for l in lab:
        if g.contains(Point(l['at'])):
            hit=l;break
    if hit is None:
        # nearest label
        continue
    key=(hit['type'],hit.get('unit'))
    assigned.setdefault(key,0)
    assigned[key]+=g.area
    if 'unit' in hit:
        unit_area.setdefault(hit['unit'],0)
        unit_area[hit['unit']]+=g.area
print('coverage %', round(100*(OUT.area-free.area+sum(g.area for g in comps))/OUT.area,2))
# coverage = claimed spaces + solids
claimed=sum(g.area for g in comps if any(g.contains(Point(l['at'])) for l in lab))
cov=(claimed + (OUT.area-free.area))/OUT.area
print('claimed+solid coverage %', round(100*cov,2))
for u in sorted(unit_area): print('unit',u,'net',round(unit_area[u],2))
for k,v in sorted(assigned.items(), key=lambda kv:str(kv[0])): print(k, round(v,2))
# unlabeled spaces
unl=[g for g in comps if not any(g.contains(Point(l['at'])) for l in lab)]
print('unlabeled spaces', len(unl), 'area', round(sum(g.area for g in unl),2))
for g in sorted(unl,key=lambda g:-g.area)[:10]:
    print('  unlabeled', round(g.area,3), g.centroid.x, g.centroid.y)
