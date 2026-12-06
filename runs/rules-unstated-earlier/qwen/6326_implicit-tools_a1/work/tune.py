import subprocess, re, sys
import numpy as np

def nets(facade, b, c, d):
    r = subprocess.run([sys.executable, 'build.py', str(facade), str(b), str(c), str(d)],
                       capture_output=True, text=True)
    out = {}
    for m in re.finditer(r'^unit (\d) net ([\d.]+)', r.stdout, re.M):
        out[int(m.group(1))] = float(m.group(2))
    return out

targets = {0: 84, 1: 77, 2: 83, 3: 106, 4: 105}
base = (0.34, 17.06, 22.39, 36.32)
n0 = nets(*base)
# Jacobian for b,c,d (units 1..4)
J = np.zeros((5, 3))
for k, idx in enumerate([1, 2, 3]):
    p = list(base); p[idx] += 0.1
    np_ = nets(*p)
    for u in range(5):
        J[u, k] = (np_[u] - n0[u]) / 0.1
print('Jacobian (rows u0..u4, cols b,c,d):')
print(np.round(J, 2))

best = None
for facade in np.arange(0.30, 0.401, 0.01):
    nf = nets(facade, base[1], base[2], base[3])
    # solve for b,c,d to hit units 1,2,3 (3 eqs), unit4 residual
    A = J[1:4, :]
    rhs = np.array([targets[u] - nf[u] for u in (1, 2, 3)])
    sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    b, c, d = base[1] + sol[0], base[2] + sol[1], base[3] + sol[2]
    nn = nets(facade, b, c, d)
    errs = {u: nn[u] - targets[u] for u in range(5)}
    maxerr = max(abs(e) for e in errs.values())
    print(f'facade {facade:.2f} b {b:.3f} c {c:.3f} d {d:.3f} -> ' +
          ' '.join(f'u{u}:{nn[u]:.2f}({errs[u]:+.2f})' for u in range(5)) + f' max {maxerr:.2f}')
    if best is None or maxerr < best[0]:
        best = (maxerr, facade, b, c, d)
print('BEST', best)
