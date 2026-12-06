import json, copy
import build as B
from geom import DATA

TARGET = {p['unit_index']: p['net_area'] for p in DATA['programme']}

def nets(P):
    layout, W, L, D = B.build(copy.deepcopy(P))
    info, adj, dr = B.analyse(layout, W, L, D, verbose=False)
    tot = {}
    for it in info:
        lb = it['label']
        if lb and lb[1] is not None:
            tot[lb[1]] = tot.get(lb[1], 0) + it['area']
    return tot, layout, W, L, D, info, adj, dr

def err(P):
    tot, *_ = nets(P)
    return sum((tot.get(u, 0) - TARGET[u]) ** 2 for u in TARGET)

P = copy.deepcopy(B.P)
steps = {'s0': 0.10, 'split': 0.10, 'dem0': 0.08, 'dem1': 0.08, 'facade': 0.02}
bounds = {'s0': (9.0, 10.6), 'split': (-3.0, -0.6), 'dem0': (17.82, 18.30),
          'dem1': (17.82, 18.30), 'facade': (0.30, 0.42)}
best = err(P)
print('start', round(best, 3), {k: P[k] for k in steps})
for it in range(6):
    improved = False
    for k in steps:
        for sgn in (+1, -1):
            while True:
                Q = copy.deepcopy(P)
                Q[k] = round(P[k] + sgn * steps[k], 3)
                if not (bounds[k][0] <= Q[k] <= bounds[k][1]):
                    break
                e = err(Q)
                if e < best - 1e-4:
                    P, best = Q, e
                    improved = True
                else:
                    break
    print('iter', it, 'err', round(best, 4), {k: P[k] for k in steps})
    if not improved:
        steps = {k: v / 2 for k, v in steps.items()}
        if max(steps.values()) < 0.01:
            break
tot, layout, W, L, D, info, adj, dr = nets(P)
print('final nets', {u: round(tot.get(u, 0), 2) for u in TARGET}, 'targets', TARGET)
json.dump(P, open('params.json', 'w'), indent=1)
json.dump(layout, open('layout.json', 'w'), indent=1)
