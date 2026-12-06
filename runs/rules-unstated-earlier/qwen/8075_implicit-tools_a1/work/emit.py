import json, math
from shapely.geometry import LineString, Point
from design import build, to_global, Pl, F, tC0, tC1, tT, sCL, sCR, ct0

p = json.load(open('/home/agent/work/params.json'))
r = build(**p)
sA, sB, sM = r['sA'], r['sB'], r['sM']
bd0, bd2, b1d = p['bd0'], p['bd2'], p['b1d']
tbed = p['tbed']

def clip(path):
    # clip a 2-point wall to the plate; retract outside ends to mid facade band
    A, B = path
    ls = LineString([A, B])
    inter = ls.intersection(Pl)
    if inter.is_empty:
        return path
    if inter.geom_type == 'MultiLineString':
        inter = max(inter.geoms, key=lambda g: g.length)
    c = list(inter.coords)
    a, b = c[0], c[-1]
    a = list(a); b = list(b)
    d = (b[0]-a[0], b[1]-a[1]); n = math.hypot(*d)
    if n == 0: return path
    ux, uy = d[0]/n, d[1]/n
    if not Pl.contains(Point(A)):
        a = [a[0]+ux*F/2, a[1]+uy*F/2]
    if not Pl.contains(Point(B)):
        b = [b[0]-ux*F/2, b[1]-uy*F/2]
    return [tuple(a), tuple(b)]

walls_out = []
for path, th in r['walls']:
    cp = clip(path)
    walls_out.append({"path": [[round(z, 2) for z in to_global(q)] for q in cp],
                      "thickness": th})
for zl in r['zero']:
    walls_out.append({"path": [[round(z, 2) for z in to_global(q)] for q in zl],
                      "thickness": 0})

labels_out = [{"at": [round(z, 2) for z in to_global(pt)], "type": ty,
               **({} if un is None else {"unit": un})} for pt, ty, un in r['labels']]

doors_local = [
    ((8.70, tC1), 1.00, 'room'),        # corridor -> staircase
    ((sA, 5.70), 0.95, 'entrance'),     # unit0
    ((sB, 5.70), 0.95, 'entrance'),     # unit2
    ((8.70, tC0), 0.95, 'entrance'),    # unit1
    ((2.80, tbed), 0.80, 'room'),       # u0 bedroom
    ((2.80, tC1), 0.80, 'room'),        # u0 hall->living
    ((sA, 7.30), 0.80, 'room'),         # u0 living->storeroom
    ((sA, 9.30), 0.70, 'room'),         # u0 living->bath
    ((3.00, 15.55-bd0), 0.80, 'room'),  # u0 balcony
    ((14.60, tbed), 0.80, 'room'),      # u2 bedroom
    ((14.60, tC1), 0.80, 'room'),       # u2 hall->living
    ((sB, 7.30), 0.80, 'room'),         # u2 living->storeroom
    ((sB, 9.30), 0.70, 'room'),         # u2 living->bath
    ((14.44, 15.55-bd2), 0.80, 'room'), # u2 balcony
    ((7.80, 3.90), 0.70, 'room'),       # u1 bath
    ((8.00, b1d), 0.80, 'room'),        # u1 balcony
]
doors_out = [{"at": [round(z, 2) for z in to_global(at)], "width": w, "kind": k}
             for at, w, k in doors_local]

out = {"facade": F, "walls": walls_out, "labels": labels_out, "doors": doors_out}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json:', len(walls_out), 'walls,', len(labels_out), 'labels,', len(doors_out), 'doors')
