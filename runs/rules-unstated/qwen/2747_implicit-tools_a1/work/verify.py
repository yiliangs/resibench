import json
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from collections import defaultdict
data=json.load(open('/home/agent/work/input.json'));outline=Polygon(data['outline'])
out=json.load(open('/home/agent/work/layout.json'));FAC=out['facade']
inner=outline.buffer(-FAC,join_style=2)
facade_band=outline.difference(inner)
cores=unary_union([Polygon(c['polygon']) for c in data['cores']])
core_polys=[Polygon(c['polygon']) for c in data['cores']]
walls=out['walls']
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=1) for w in walls if w['thickness']>0])
sp=inner.difference(wb).difference(cores)
parts=[p for p in getattr(sp,'geoms',[sp]) if p.area>0.02]
labmap={}
for i,p in enumerate(parts):
    for L in out['labels']:
        if p.contains(Point(L['at'])):labmap[i]=L;break
ok=True
# 1 max thickness
mt=max(w['thickness'] for w in walls);print('max wall th',mt,'facade',FAC,'<=0.45:',mt<=0.45 and FAC<=0.45)
# 2 label clearance
for L in out['labels']:
    pt=Point(L['at'])
    if wb.contains(pt) or facade_band.contains(pt):
        print('LABEL IN WALL/FACADE',L);ok=False
    if not any(p.contains(pt) for p in parts):
        print('LABEL NOT IN SPACE',L);ok=False
# 3 door on wall centerline
for dr in out['doors']:
    pt=Point(dr['at']);dmin=min(LineString(w['path']).distance(pt) for w in walls)
    if dmin>0.02:print('DOOR OFF WALL',dr['at'],round(dmin,3));ok=False
# 4 coords 2dp
for w in walls:
    for x,y in w['path']:
        if round(x,2)!=x or round(y,2)!=y:print('COORD>2dp',x,y);ok=False
# door cuts + components
cuts=[]
for dr in out['doors']:
    pt=Point(dr['at']);best=None;bd=1e9
    for w in walls:
        ls=LineString(w['path']);dd=ls.distance(pt)
        if dd<bd:bd=dd;best=w
    ls=LineString(best['path']);pr=ls.project(pt)
    p0=ls.interpolate(max(0,pr-0.05));p1=ls.interpolate(min(ls.length,pr+0.05))
    tan=np.array([p1.x-p0.x,p1.y-p0.y]);tan=tan/np.linalg.norm(tan);nrm=np.array([-tan[1],tan[0]])
    c=np.array(dr['at']);hw=dr['width']/2;ht=best['thickness']/2+0.03
    cuts.append((dr,Polygon([c-tan*hw-nrm*ht,c+tan*hw-nrm*ht,c+tan*hw+nrm*ht,c-tan*hw+nrm*ht])))
# 5 no door connects two different units (direct)
for dr,c in cuts:
    touched=[i for i,p in enumerate(parts) if p.intersection(c).area>0.01]
    units=set(labmap[i]['unit'] for i in touched if i in labmap and 'unit' in labmap[i])
    if len(units)>1:print('CROSS-UNIT DOOR',dr['at'],units);ok=False
# 6 per-unit internal reachability from entrance
ob=wb.difference(unary_union([c for _,c in cuts]))
sp2=inner.difference(ob).difference(cores)
parts2=[p for p in getattr(sp2,'geoms',[sp2]) if p.area>0.02]
comp={}
for i,p in enumerate(parts):
    for j,q in enumerate(parts2):
        if q.contains(p.representative_point()):comp[i]=j;break
for uu in range(7):
    ids=[i for i in labmap if labmap[i].get('unit')==uu]
    comps=set(comp[i] for i in ids)
    if len(comps)!=1:print('UNIT',uu,'DISCONNECTED rooms',comps);ok=False
# 7 entrance connects unit to public corridor or stair core
for dr in out['doors']:
    if dr['kind']!='entrance':continue
    c=[cc for dd,cc in cuts if dd is dr][0]
    touched=[i for i,p in enumerate(parts) if p.intersection(c).area>0.01]
    has_unit=any('unit' in labmap[i] for i in touched if i in labmap)
    has_pub=any('unit' not in labmap[i] for i in touched if i in labmap)
    touches_core=any(cp.intersects(c) and cp.intersection(c).area>0.01 for cp in core_polys)
    if not has_unit or not (has_pub or touches_core):
        print('ENTRANCE BAD',dr['at'],'unit',has_unit,'pub',has_pub,'core',touches_core);ok=False
# 8 every unit has entrance
ent_units=set()
for dr in out['doors']:
    if dr['kind']=='entrance':
        c=[cc for dd,cc in cuts if dd is dr][0]
        for i,p in enumerate(parts):
            if p.intersection(c).area>0.01 and i in labmap and 'unit' in labmap[i]:ent_units.add(labmap[i]['unit'])
print('units with entrance',sorted(ent_units))
if ent_units!=set(range(7)):print('MISSING ENTRANCE');ok=False
# coverage
cov=unary_union(parts+[cores,wb,facade_band])
print('coverage %.4f'%(cov.area/outline.area),'>=0.95:',cov.area/outline.area>=0.95)
print('ALL OK' if ok else 'ISSUES FOUND')
