import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
out = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
core_union = unary_union(cores)
F = out['facade']
facade_band = outline.difference(outline.buffer(-F))

solid, zero = [], []
for w in out['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        solid.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        zero.append(ls.buffer(0.005))
wall_union = unary_union(solid + zero)
space = outline.difference(facade_band).difference(wall_union).difference(core_union)
polys = list(space.geoms) if space.geom_type=='MultiPolygon' else [space]

print('== labels (rounded, original frame) ==')
unit_areas = {0:0.0, 1:0.0}
labelled = 0.0
label_poly = {}
for lab in out['labels']:
    pt = Point(lab['at'])
    found = [g for g in polys if g.contains(pt)]
    if not found:
        print('  BAD LABEL (in wall/void):', lab); continue
    g = found[0]; a = g.area; labelled += a
    u = lab.get('unit')
    if u is not None: unit_areas[u] += a
    label_poly[tuple(lab['at'])] = g
    print('  %-10s u=%s %6.2f' % (lab['type'], u, a))
unlab = [g for g in polys if not any(Point(l['at']).within(g) for l in out['labels'])]
print('unlabelled total: %.3f' % sum(g.area for g in unlab))
print('unit net:', {k:round(v,2) for k,v in unit_areas.items()}, 'targets 95/110')
cov = (labelled + core_union.area + wall_union.union(facade_band).area)/outline.area
print('coverage: %.4f' % cov)

print('== doors on walls ==')
for d in out['doors']:
    pt = Point(d['at'])
    ok = any(LineString(w['path']).distance(pt) < 0.03 and w['thickness']>0 for w in out['walls'])
    if not ok: print('  DOOR OFF WALL:', d)

print('== demising: unit spaces must not touch cores ==')
for lab in out['labels']:
    u = lab.get('unit')
    if u is None: continue
    g = label_poly.get(tuple(lab['at']))
    if g is None: continue
    if g.distance(core_union) < 0.005:
        print('  UNIT TOUCHES CORE:', lab)

print('== connectivity (doors cut, zero walls open) ==')
door_geoms = []
for d in out['doors']:
    p = d['at']; pt = Point(p)
    done = False
    for w in out['walls']:
        if w['thickness']<=0: continue
        ls = LineString(w['path'])
        if ls.distance(pt) < 0.03:
            coords = list(ls.coords)
            for a,b in zip(coords[:-1],coords[1:]):
                seg = LineString([a,b])
                if seg.distance(pt) < 0.03:
                    dx,dy = b[0]-a[0], b[1]-a[1]; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
                    ext = w['thickness']/2+0.03
                    door_geoms.append(LineString([(p[0]-dx*ext,p[1]-dy*ext),(p[0]+dx*ext,p[1]+dy*ext)]).buffer(d['width']/2, cap_style=2))
                    done=True; break
        if done: break
    if not done: print('  DOOR WALL MISSING:', d)
walls_cut = unary_union(solid).difference(unary_union(door_geoms))
space2 = outline.difference(facade_band).difference(walls_cut).difference(core_union)
polys2 = list(space2.geoms) if space2.geom_type=='MultiPolygon' else [space2]
comp = {}
for lab in out['labels']:
    for i,g in enumerate(polys2):
        if g.contains(Point(lab['at'])): comp[(lab['type'],lab.get('unit'),tuple(lab['at']))]=i; break
u0 = set(v for (t,u,p),v in comp.items() if u==0)
u1 = set(v for (t,u,p),v in comp.items() if u==1)
pub = set(v for (t,u,p),v in comp.items() if u is None)
print('  unit0 comps:', u0, 'unit1 comps:', u1, 'public comps:', pub)
# entrance connectivity: door geom must intersect both the unit comp and (public comp or stair core)
stair = cores[2]
for d in out['doors']:
    if d['kind']!='entrance': continue
    dg = [g for g in door_geoms if g.distance(Point(d['at']))<0.02][0]
    upub = any(dg.intersects(polys2[i]) for i in pub)
    ustair = dg.intersects(stair)
    u0c = any(dg.intersects(polys2[i]) for i in u0)
    u1c = any(dg.intersects(polys2[i]) for i in u1)
    print('  entrance', d['at'], '-> public:', upub, 'stair:', ustair, 'unit0:', u0c, 'unit1:', u1c)
# stair/lift doors
for p in [(14.0,-8.51),(14.82,-11.3)]:
    pass
print('== thickness limits ==')
print('  max wall:', max(w['thickness'] for w in out['walls']), 'facade:', F)
