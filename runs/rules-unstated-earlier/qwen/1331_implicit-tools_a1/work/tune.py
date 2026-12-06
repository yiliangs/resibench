import itertools, time
from build import P0, evaluate

best = None
t0 = time.time()
P = dict(P0)
def score(P):
    res, comps, unlab, tot = evaluate(P, verbose=False)
    a0 = tot.get(0, 0); a1 = tot.get(1, 0)
    bad = sum(1 for lab, i, a in res if i is None)
    ul = sum(a for _, a in unlab)
    return (a0-94)**2 + (a1-102)**2 + 100*bad + 50*ul, a0, a1

for CU0 in [13.4, 13.7, 14.0, 14.3]:
    for CV in [-2.4, -2.2, -2.0, -1.8]:
        for SU in [14.95, 15.3, 15.7, 16.1]:
            P = dict(P0, CU0=CU0, CV=CV, SU=SU)
            s, a0, a1 = score(P)
            if best is None or s < best[0]:
                best = (s, dict(P), a0, a1)
print('coarse', best[0], round(best[2],2), round(best[3],2), {k:best[1][k] for k in ('CU0','CV','SU')}, time.time()-t0)

# coordinate refinement
cur = best
for step in [0.1, 0.05, 0.02]:
    improved = True
    while improved:
        improved = False
        for k, deltas in [('CU0', (-step, step)), ('CV', (-step, step)), ('SU', (-step, step)), ('CU1', (-step, step))]:
            for dd in deltas:
                P = dict(cur[1]); P[k] = round(P[k] + dd, 3)
                if P['CU0'] < 13.3 or P['CU1'] > 18.4 or P['CU1'] < 17.9: continue
                if P['SU'] < 14.95 or P['SU'] > 18.0: continue
                if P['CV'] > -1.75 or P['CV'] < -2.6: continue
                s, a0, a1 = score(P)
                if s < cur[0] - 1e-9:
                    cur = (s, P, a0, a1); improved = True
print('fine', round(cur[0],4), round(cur[2],3), round(cur[3],3), {k:cur[1][k] for k in ('F','CU0','CU1','CV','SU')}, time.time()-t0)
evaluate(cur[1])
