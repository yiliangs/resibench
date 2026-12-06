import build as b

target = {'u0': 66.0, 'u1': 104.0, 'u2': 113.5, 'u3': 119.5, 'u4': 101.0}
best = None
for F in (0.25, 0.3):
    for cw in (1.25, 1.35):
        for a in (4.4, 4.8, 5.2):
            for e in (0.0, 0.6, 1.2):
                for m in (11.3, 11.6, 11.9, 12.2):
                    for bb in (39.4, 40.0, 40.6):
                        P = dict(b.P, F=F, a=a, m=m, b=bb, e=e, cw=cw)
                        try:
                            s = b.shells(P)
                        except Exception:
                            continue
                        err = sum((s[k]-target[k])**2 for k in target)
                        if best is None or err < best[0]:
                            best = (err, P, s)
err, P, s = best
print('best err', round(err, 2))
print('P', {k: P[k] for k in ('F', 'a', 'm', 'b', 'cw', 'e')})
for k in sorted(s):
    print(k, round(s[k], 1), 'target', target[k], 'diff', round(s[k]-target[k], 1))
