import json, math
from shapely.geometry import Point, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
import design
from analyze import INPUT, outline, cores

lay = json.load(open('/home/agent/work/layout.json'))
net, assigned, comps = design.check(lay, verbose=False)
interior = outline.buffer(-lay['facade'], join_style=2)
core_union = unary_union(cores)

ok = True
def report(cond, msg):
    global ok
    print(('PASS' if cond else 'FAIL'), msg)
    ok = ok and cond

# 1 room convention
from collections import defaultdict
rooms_by_unit = defaultdict(list)
for lab,a,ci,rp in assigned:
    if lab.get('unit') is not None:
        rooms_by_unit[lab['unit']].append((lab['type'],a,ci,rp))
conv = {0:3.5,1:1.5,2:1.5,3:2.5}
for u,rs in rooms_by_unit.items():
    cnt = sum(1 for t,_,_,_ in rs if t in ('living','bedroom')) + 0.5*sum(1 for t,_,_,_ in rs if t=='kitchen')
    report(abs(cnt-conv[u])<1e-6, f'unit {u} room convention {cnt} == {conv[u]}')
    report(any(t=='bathroom' for t,_,_,_ in rs), f'unit {u} has bathroom')
    report(any(t=='living' for t,_,_,_ in rs), f'unit {u} has living')

# 2 entrances
ent = [d for d in lay['doors'] if d['kind']=='entrance']
report(len(ent)==4, f'4 entrance doors (got {len(ent)})')

# 3 all labeled rooms connected to public corridor comp
pub_ci = set(ci for lab,a,ci,rp in assigned if lab['type']=='corridor' and lab.get('unit') is None)
report(len(pub_ci)==1, f'public corridor single component {pub_ci}')
allci = set(ci for lab,a,ci,rp in assigned)
report(allci==pub_ci, f'all labeled rooms in public-corridor component {allci}')

# 4 habitable facade
for lab,a,ci,rp in assigned:
    if lab['type'] in ('living','bedroom'):
        fc = rp.buffer(0.03).intersection(interior.boundary).length
        report(fc>0.8, f"{lab['type']} unit{lab.get('unit')} facade {fc:.2f}")

# 5 extra comps unlabeled
for i,c in enumerate(comps):
    if i in allci: continue
    has_label = any(c.contains(Point(l['at'])) for l in lay['labels'])
    report(not has_label, f'passable comp {i} (area {c.area:.2f}) unlabeled sliver')

# 6 corridor adjacent staircase + door
stair = cores[2]
pubrp = unary_union([rp for lab,a,ci,rp in assigned if lab['type']=='corridor' and lab.get('unit') is None])
report(pubrp.distance(stair)<0.25, f'public corridor adjacent staircase (dist {pubrp.distance(stair):.3f})')

# 7 doors on walls
for d in lay['doors']:
    p=Point(d['at']); bd=min(LineString(w['path']).distance(p) for w in lay['walls'])
    report(bd<0.12, f"door {d['at']} on wall (dist {bd:.3f})")

# 8 labels clear of walls (find room)
report(len(assigned)==len(lay['labels']), f'all {len(lay["labels"])} labels assigned ({len(assigned)})')

# 9 net areas within 2%
for i in range(4):
    tgt=INPUT['programme'][i]['net_area']
    report(abs(net[i]-tgt)/tgt<0.02, f'unit {i} net {net[i]:.2f} within 2% of {tgt}')

# 10 coords 2 decimals
def chk(o):
    if isinstance(o,dict):
        for v in o.values(): chk(v)
    elif isinstance(o,list):
        for v in o: chk(v)
    elif isinstance(o,float):
        assert abs(o-round(o,2))<1e-9, o
chk(lay)
print('PASS coordinates <=2 decimals')

# 11 unused
used=unary_union([rp for lab,a,ci,rp in assigned])
solid=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0]+[core_union])
unused=interior.difference(solid).difference(used)
print('unused floor area:',round(unused.area,2))
print('TOTAL NET:',round(sum(net.values()),2),'target',sum(p['net_area'] for p in INPUT['programme']))
print('ALL OK' if ok else 'SOME FAILURES')
