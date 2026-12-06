import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, polygonize
import shapely
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection

data = json.loads(open('/home/agent/work/dev/input.json').read())
lay = json.loads(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/dev/layout_local.json').read())
out = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
coreU = unary_union(cores)
FAC = lay['facade']
inner = out.buffer(-FAC)
facband = out.difference(inner)

bands = []
zero = []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t <= 0:
        zero.append(ls)
    else:
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
wallU = unary_union(bands) if bands else Polygon()
zeroU = unary_union([z.buffer(0.004, cap_style=2) for z in zero]) if zero else Polygon()

free = inner.difference(wallU).difference(coreU).difference(zeroU)
# connected components
regions = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
regions = [r for r in regions if r.area > 1e-6]

# match labels
lab = lay['labels']
assigned = {}
for r in regions:
    for i,l in enumerate(lab):
        if r.contains(Point(l['at'])):
            assigned.setdefault(i, []).append(r)
            break

print('=== REGIONS ===')
unit_area = {0:0.0, 1:0.0}
unused = 0.0
room_report = []
for r in sorted(regions, key=lambda x:-x.area):
    hit = None
    for i,l in enumerate(lab):
        if r.contains(Point(l['at'])):
            hit = l; break
    if hit:
        ty = hit['type']; u = hit.get('unit')
        if u is not None and ty!='balcony':
            unit_area[u] += r.area
        room_report.append((ty,u,round(r.area,2)))
    else:
        unused += r.area
        if r.area > 0.3:
            c = r.representative_point()
            print('UNUSED', round(r.area,2), 'at', round(c.x,2), round(c.y,2))
for ty,u,a in sorted(room_report, key=lambda x:(str(x[1]),x[0])):
    print(f'  unit{u} {ty:10s} {a}')
print('UNIT NET AREAS:', {k:round(v,2) for k,v in unit_area.items()}, 'target 125')
covered = out.area - unused
print('coverage', round(covered/out.area*100,2), '%  unused', round(unused,2))
# label validity: each label inside free?
for l in lab:
    p = Point(l['at'])
    if not free.contains(p):
        print('BAD LABEL (in wall/core/facade):', l)
# door validity: on a wall centreline?
for d in lay['doors']:
    p = Point(d['at'])
    ok = any(LineString(w['path']).distance(p) < 0.06 for w in lay['walls'])
    if not ok:
        print('DOOR NOT ON WALL:', d)

# ---- render ----
fig, ax = plt.subplots(figsize=(14,14))
ax.add_patch(MPoly(np.array(out.exterior.coords), closed=True, fc='#f5f5f5', ec='k', lw=2))
ax.add_patch(MPoly(np.array(facband.exterior.coords) if facband.geom_type=='Polygon' else [], closed=True, fc='#999'))
for g in (facband.geoms if facband.geom_type=='MultiPolygon' else [facband]):
    ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc='#888', ec='none'))
for c in cores:
    ax.add_patch(MPoly(np.array(c.exterior.coords), closed=True, fc='#c00', ec='k', alpha=0.7))
for b in bands:
    for g in (b.geoms if b.geom_type=='MultiPolygon' else [b]):
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc='#333', ec='none'))
col = {'living':'#ffd', 'kitchen':'#fcf','dining':'#fec','bedroom':'#cdf','bathroom':'#cfc','corridor':'#eee','storeroom':'#dcf','balcony':'#cfe'}
for r in regions:
    hit=None
    for l in lab:
        if r.contains(Point(l['at'])): hit=l;break
    fc = col.get(hit['type'],'#fff') if hit else '#fbb'
    ax.add_patch(MPoly(np.array(r.exterior.coords), closed=True, fc=fc, ec='#aaa', alpha=0.8))
    c=r.representative_point()
    if hit:
        ax.text(c.x,c.y,f"{hit['type'][:4]}\n{hit.get('unit','')}\n{r.area:.1f}",ha='center',va='center',fontsize=7)
    else:
        ax.text(c.x,c.y,f"X\n{r.area:.1f}",ha='center',va='center',fontsize=7,color='r')
for d in lay['doors']:
    ax.plot(d['at'][0],d['at'][1],'go',ms=4)
ax.set_aspect('equal'); ax.autoscale_view()
plt.tight_layout(); plt.savefig('/home/agent/work/dev/plan.png', dpi=110)
print('saved plan.png')
