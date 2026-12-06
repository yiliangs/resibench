import json, copy, math
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import build as B
from geom import OUT, CORES, DATA

P = json.load(open('params.json'))
layout, W, L, D = B.build(copy.deepcopy(P))
json.dump(layout, open('layout.json', 'w'), indent=1)
info, adj, dr = B.analyse(layout, W, L, D, verbose=False)
FAC = layout['facade']
interior = OUT.buffer(-FAC)
bands = [LineString([B.xy(*p) for p in pts]).buffer(th/2, cap_style=3, join_style=2)
         for pts, th in W if th > 0]
wallband = unary_union(bands)
TARGET = {p['unit_index']: p['net_area'] for p in DATA['programme']}
ROOMS = {p['unit_index']: p['rooms'] for p in DATA['programme']}

print('facade', FAC)
# 1 labels
faces_by_label = {}
prob = []
for (s, t), ty, u in L:
    hits = [it['i'] for it in info if it['face'].contains(Point(B.xy(s, t)))]
    if len(hits) != 1:
        prob.append(('label hits', (s, t), ty, u, hits))
    else:
        faces_by_label.setdefault(hits[0], []).append((ty, u))
for i, labs in faces_by_label.items():
    if len(labs) > 1:
        prob.append(('multi label face', i, labs))
print('label problems:', prob)

# areas + room counts
tot = {}; cnt = {}
for it in info:
    lb = it['label']
    if lb and lb[1] is not None:
        u = lb[1]
        tot[u] = tot.get(u, 0) + it['area']
        cnt.setdefault(u, []).append(lb[0])
print('--- units ---')
for u in sorted(TARGET):
    rooms = cnt[u].count('living') + cnt[u].count('bedroom') + 0.5 * cnt[u].count('kitchen')
    print(f"unit {u}: net={tot[u]:.2f} target={TARGET[u]} dev={tot[u]-TARGET[u]:+.2f} "
          f"rooms={rooms} target={ROOMS[u]} spaces={sorted(cnt[u])}")

# windows + min size
print('--- rooms (area / facade contact / min width) ---')
def min_width(f):
    r = f.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    return min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
for it in sorted(info, key=lambda x: (str(x['label']))):
    lb = it['label']
    if not lb:
        continue
    f = it['face']
    mw = min_width(f)
    flag = ''
    if lb[0] in ('living', 'bedroom', 'kitchen') and it['win'] < 0.8:
        flag += ' NO-WINDOW!'
    if lb[0] == 'bedroom' and it['area'] < 9.5:
        flag += ' SMALL-BED!'
    if lb[0] == 'living' and it['area'] < 13:
        flag += ' SMALL-LIVING!'
    if lb[0] in ('living', 'bedroom') and mw < 2.4:
        flag += ' NARROW!'
    if lb[0] == 'bathroom' and it['area'] < 3.0:
        flag += ' SMALL-BATH!'
    print(f"{str(lb):28s} area={it['area']:6.2f} win={it['win']:5.2f} minw={mw:4.2f}{flag}")

# demising: unit faces must not touch cores openly
print('--- core contact ---')
for it in info:
    lb = it['label']
    if lb and lb[1] is not None:
        for k, c in enumerate(CORES):
            shared = it['face'].boundary.intersection(c.boundary.buffer(0.01)).difference(wallband.buffer(0.01))
            if shared.length > 0.05:
                p = shared.representative_point()
                st = np.round(B.R @ np.array([p.x, p.y]), 2)
                print('UNIT TOUCHES CORE OPENLY', lb, 'core', k, round(shared.length, 3), 'at st', st)
print('core contact check done')

# entrances
print('--- entrances ---')
for s, t, k, s1, s2 in dr:
    if k == 'entrance':
        print((s, t), s1, s2)
corr = [it['i'] for it in info if it['label'] == ('corridor', None)]
print('public corridor faces', corr, 'adj', [adj.get(('face', i)) for i in corr])

# corridor width
for i in corr:
    f = info[i]['face']
    print('public corridor area', round(f.area, 2), 'min width', round(min_width(f), 2))

# door sanity
print('--- door issues ---')
for s, t, k, s1, s2 in dr:
    if s1 is None or s2 is None or s1 == s2:
        print('BAD DOOR', (s, t), k, s1, s2)
print('door check done; total doors', len(dr))

# unlabelled
print('unlabelled faces', [(it['i'], round(it['area'], 3)) for it in info if it['label'] is None])
print('total labelled net', round(sum(tot.values()), 2), 'corridor',
      round(sum(info[i]['area'] for i in corr), 2))
