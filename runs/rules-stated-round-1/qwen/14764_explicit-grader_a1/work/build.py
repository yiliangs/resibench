import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]

theta = math.atan2(1.53-1.93, 7.59-2.06)
C, S = math.cos(theta), math.sin(theta)
def xy(u, v): return (round(u*C - v*S, 2), round(u*S + v*C, 2))
def uv(p): return (p[0]*C + p[1]*S, -p[0]*S + p[1]*C)

FAC = 0.35
walls_uv = [
    # demising / corridor
    ([(9.37,4.6),(9.37,13.05)], 0.2),      # W1 unit0 | corridor+cores
    ([(13.675,4.6),(13.675,13.7)], 0.2),   # W2 unit1 | corridor+cores
    ([(9.37,4.8),(13.675,4.8)], 0.2),      # corridor south wall
    ([(11.30,9.555),(12.0,9.555)], 0.18),  # shaft-stair gap
    ([(11.035,11.5),(11.035,13.2)], 0.18), # elevator-stair gap E
    ([(9.4,11.545),(11.05,11.545)], 0.18), # elevator-stair gap S
    # unit 0
    ([(4.9,2.0),(4.9,6.3)], 0.15),
    ([(-0.5,6.3),(9.37,6.3)], 0.15),
    ([(3.4,6.3),(3.4,8.4)], 0.15),
    ([(-0.5,8.4),(9.37,8.4)], 0.15),
    ([(5.3,8.4),(5.3,12.7)], 0.15),
    ([(7.3,8.4),(7.3,12.7)], 0.15),
    ([(9.37,2.3),(9.37,4.8)], 0.0),        # living0 | kitchen0 open
    ([(11.5,2.0),(11.5,4.8)], 0.2),        # kitchen0 | kitchen1
    # unit 1
    ([(13.675,6.3),(23.6,6.3)], 0.15),
    ([(18.3,2.0),(18.3,6.3)], 0.15),
    ([(19.6,6.3),(19.6,8.4)], 0.15),
    ([(13.675,8.4),(23.6,8.4)], 0.15),
    ([(15.7,8.4),(15.7,12.7)], 0.15),
    ([(17.7,8.4),(17.7,12.7)], 0.15),
    ([(13.675,2.3),(13.675,4.8)], 0.0),    # kitchen1 | living1 open
]
labels_uv = [
    ((2.8,4.3),'bedroom',0), ((7.0,4.3),'living',0), ((10.4,3.6),'kitchen',0),
    ((1.6,7.35),'bathroom',0), ((6.3,7.35),'corridor',0),
    ((2.8,10.2),'bedroom',0), ((6.3,10.2),'bathroom',0), ((8.3,10.2),'storeroom',0),
    ((12.6,3.6),'kitchen',1), ((16.0,4.3),'living',1), ((20.7,4.3),'bedroom',1),
    ((16.5,7.35),'corridor',1), ((21.3,7.35),'bathroom',1),
    ((14.7,10.2),'storeroom',1), ((16.7,10.2),'bathroom',1), ((20.4,10.2),'bedroom',1),
    ((10.5,8.0),'corridor',None),
]
doors_uv = [
    ((9.37,7.3),1.0,'entrance'), ((4.1,6.3),0.85,'room'), ((6.5,6.3),0.85,'room'),
    ((3.4,7.35),0.85,'room'), ((4.5,8.4),0.85,'room'), ((6.3,8.4),0.85,'room'), ((8.3,8.4),0.85,'room'),
    ((13.675,7.3),1.0,'entrance'), ((15.5,6.3),0.85,'room'), ((18.9,6.3),0.85,'room'),
    ((19.6,7.35),0.85,'room'), ((14.7,8.4),0.85,'room'), ((16.7,8.4),0.85,'room'), ((18.5,8.4),0.85,'room'),
]

layout = {
    'facade': FAC,
    'walls': [{'path':[xy(*p) for p in path], 'thickness': t} for path,t in walls_uv],
    'labels': [{'at': xy(*p), 'type': ty, **({'unit':u} if u is not None else {})} for p,ty,u in labels_uv],
    'doors': [{'at': xy(*p), 'width': w, 'kind': k} for p,w,k in doors_uv],
}
json.dump(layout, open('layout.json','w'), indent=1)

# ---- checker ----
lay = json.load(open('layout.json'))
fac = lay['facade']
inner = outline.buffer(-fac)
facband = outline.difference(inner)
bands, zerolines = [], []
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        zerolines.append(ls)
wallu = unary_union(bands)
coreu = unary_union(cores)
lines = [inner.boundary] + zerolines + [coreu.boundary]
for b in bands:
    lines.append(b.boundary)
faces = list(polygonize(unary_union(lines)))
rooms = []
for f in faces:
    rp = f.representative_point()
    if wallu.contains(rp) or coreu.contains(rp) or not inner.contains(rp):
        continue
    lab = None
    for L in lay['labels']:
        if f.contains(Point(L['at'])):
            lab = L; break
    rooms.append((f, lab))
net = {0:0.0, 1:0.0}
print('--- rooms ---')
for f, lab in sorted(rooms, key=lambda r: -r[0].area):
    if lab:
        print(f"{lab['type']:10s} unit={lab.get('unit')} area={f.area:6.2f}")
        if lab.get('unit') is not None:
            net[lab['unit']] += f.area
    else:
        if f.area > 0.05:
            print(f"UNUSED area={f.area:6.3f} at {f.representative_point()}")
print('net unit0 = %.2f (target 81, range 72.9-89.1)' % net[0])
print('net unit1 = %.2f (target 80, range 72-88)' % net[1])
covered = unary_union([facband, wallu, coreu] + [f for f,l in rooms if l])
print('coverage = %.2f%%' % (100*covered.intersection(outline).area/outline.area))
pub = sum(f.area for f,l in rooms if l and l['type']=='corridor' and 'unit' not in l)
print('public corridor = %.2f (max %.2f)' % (pub, 0.087*data['plate_area']))
unl = sum(f.area for f,l in rooms if not l)
print('unlabeled interior = %.3f' % unl)
