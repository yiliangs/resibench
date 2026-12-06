import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from geom import OUT, CORES, programme

obj=json.load(open('/home/agent/work/layout.json'))
facade=obj['facade']
I=OUT.buffer(-facade, join_style=2)
regs=[]; zeros=[]
for w in obj['walls']:
    ls=LineString(w['path']); th=w['thickness']
    if th>0: regs.append(ls.buffer(th/2,cap_style=2,join_style=2))
    else: zeros.append(ls)
wallreg=unary_union(regs)
free=I.difference(wallreg)
for c in CORES: free=free.difference(c)
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    if g.geom_type in ('MultiPolygon','GeometryCollection'):
        o=[]
        for gg in g.geoms: o.extend(polys(gg))
        return o
    return []
parts=polys(free)
for zl in zeros:
    nxt=[]
    for g in parts:
        try: nxt.extend(polys(split(g,zl)))
        except Exception: nxt.append(g)
    parts=nxt
cells=[c for c in parts if c.area>0.02]

# label matching
net={0:0,1:0,2:0}; cnt={0:{},1:{},2:{}}
used=set(); problems=[]
for lab in obj['labels']:
    p=Point(lab['at']); found=None
    for i,c in enumerate(cells):
        if c.contains(p): found=i;break
    if found is None: problems.append(('label not in any cell',lab)); continue
    if found in used: problems.append(('dup cell',lab))
    used.add(found)
    u=lab.get('unit'); typ=lab['type']
    if u is not None:
        cnt[u][typ]=cnt[u].get(typ,0)+1
        if typ!='balcony': net[u]+=cells[found].area
unl=[i for i in range(len(cells)) if i not in used]
print("cells",len(cells),"labeled",len(used),"unlabeled",len(unl))
for i in unl:
    print("  unlabeled area",round(cells[i].area,2),"at",cells[i].representative_point().coords[0])
for u in (0,1,2):
    print(f"unit{u} net={net[u]:.2f} target={programme[u]['net_area']} rooms={cnt[u]}")
# room count check
def swiss(c):
    return c.get('living',0)+c.get('bedroom',0)+0.5*c.get('kitchen',0)
for u in (0,1,2):
    print("unit",u,"swiss rooms",swiss(cnt[u]),"expected",programme[u]['rooms'])
# doors on walls?
for d in obj['doors']:
    p=Point(d['at'])
    on = wallreg.buffer(0.02).contains(p) or any(z.distance(p)<0.06 for z in zeros)
    if not on: problems.append(('door not on wall',d))
# labels clear of walls (already cell interiors)
print("problems:",problems)
