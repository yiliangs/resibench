import itertools, random
from design import envelope_walls, envelope_labels
from check import quiet_areas

TGT = {1:115,3:51,0:92,2:81,4:117,5:119}
OFF = 3.0  # internal wall allowance

def score(P):
    try:
        W = envelope_walls(P); L = envelope_labels(P)
        ar = quiet_areas(W, L)
    except Exception as e:
        return 1e9, None
    s = 0
    for u,t in TGT.items():
        e = (ar.get(u,0) - (t+OFF))/t
        s += e*e
    return s, ar

best = (1e9, None)
random.seed(1)
# coarse random search
for it in range(400):
    v_lo = random.uniform(12.0, 13.2)
    width = random.uniform(1.4, 2.2)
    v_hi = v_lo + width
    if v_hi > 15.0: continue
    Ue = random.uniform(42, 48.5)
    a = random.uniform(13, 19)
    b = random.uniform(a+7, 33)
    c = random.uniform(10.6, 15)
    if Ue - b < 7.5: continue
    P = dict(v_lo=v_lo, v_hi=v_hi, Ue=Ue, a=a, b=b, c=c)
    s, ar = score(P)
    if s < best[0]:
        best = (s, P)
print('coarse best', round(best[0],4), {k:round(v,2) for k,v in best[1].items()})
# local refine
P = dict(best[1])
steps = dict(v_lo=0.1, v_hi=0.1, Ue=0.3, a=0.3, b=0.3, c=0.2)
for rnd in range(60):
    improved = False
    for k in P:
        for d in (+steps[k], -steps[k]):
            Q = dict(P); Q[k] = P[k]+d
            if Q['v_hi']-Q['v_lo'] < 1.3 or Q['v_hi']-Q['v_lo'] > 2.3: continue
            if Q['v_lo'] > 13.37 or Q['v_hi'] > 15.2: continue
            if Q['b']-Q['a'] < 7 or Q['Ue']-Q['b'] < 7.5: continue
            if Q['a'] < 12 or Q['c'] < 10.5 or Q['c'] > 16: continue
            s,_ = score(Q)
            if s < best[0]:
                best = (s, Q); P = Q; improved = True
    if not improved:
        steps = {k:v*0.5 for k,v in steps.items()}
        if max(steps.values()) < 0.02: break
print('refined best', round(best[0],5), {k:round(v,3) for k,v in best[1].items()})
s, ar = score(best[1])
for u,t in TGT.items():
    print(f'unit {u}: env {ar.get(u,0):.2f} target+off {t+OFF} final~{ar.get(u,0)-OFF:.1f} vs {t}')
