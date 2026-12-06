import json
from common import to_xy, to_ab, simulate, unit_net
import gen, doors

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

walls = []
for a, b, t in gen.WALLS:
    walls.append({"path": [r2(to_xy(a)), r2(to_xy(b))], "thickness": round(t, 2)})

# labels from matched components
walls_ab = [([a, b], t) for a, b, t in gen.WALLS]
_, comps0, _ = simulate(walls_ab, [], doors.doors)
LABELS = gen.build_labels(comps0)
labels = []
for at, typ, u in LABELS:
    d = {"at": r2(to_xy(at)), "type": typ}
    if u is not None:
        d["unit"] = u
    labels.append(d)

doors_out = []
for at, w, k in doors.doors:
    doors_out.append({"at": r2(to_xy(at)), "width": round(w, 2), "kind": k})

out = {"facade": 0.3, "walls": walls, "labels": labels, "doors": doors_out}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors_out))

# round-trip validation
inp = json.load(open('/home/agent/work/layout.json'))
w_ab = [([to_ab(p) for p in w['path']], w['thickness']) for w in inp['walls']]
l_ab = [(to_ab(l['at']), l['type'], l.get('unit')) for l in inp['labels']]
d_ab = [(to_ab(d['at']), d['width'], d['kind']) for d in inp['doors']]
res, comps, bar = simulate(w_ab, l_ab, d_ab)
tgt = {0:32,1:66,2:55,3:51,4:51,5:55,6:32,7:49,8:66}
print('--- round-trip unit nets ---')
ok = True
for u in range(9):
    n = unit_net(res, u)
    dev = (n - tgt[u]) / tgt[u] * 100
    print(u, round(n, 2), 'tgt', tgt[u], f'{dev:+.1f}%')
    if abs(dev) > 10: ok = False
bad = [ (t,u) for t,u,a,i in res if a is None ]
print('bad labels', bad)
from shapely.geometry import Point
baddoor = sum(1 for at,w,k in d_ab if not bar.contains(Point(to_xy(at))))
print('bad doors', baddoor)
print('OK' if ok and not bad and baddoor==0 else 'CHECK')
