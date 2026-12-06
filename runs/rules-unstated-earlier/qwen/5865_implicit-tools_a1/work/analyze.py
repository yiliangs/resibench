import json, math
import numpy as np

data = json.loads(open('/home/agent/work/prompt.md').read()) if False else None
outline = [[7.59, 2.69], [7.26, 2.75], [7.26, 2.76], [3.86, 3.43], [3.85, 3.42], [3.52, 3.49], [3.47, 3.5], [3.34, 2.82], [0.36, 3.41], [0.5, 4.12], [0.49, 4.13], [0.0, 4.22], [0.2, 5.24], [0.22, 5.23], [1.98, 14.24], [2.05, 14.6], [9.08, 13.19], [10.65, 12.88], [13.26, 12.36], [20.26, 10.95], [20.22, 10.77], [18.33, 1.14], [18.32, 1.15], [18.22, 0.63], [17.86, 0.71], [17.85, 0.71], [17.72, 0.0], [14.69, 0.59], [14.83, 1.3], [14.8, 1.31], [14.4, 1.38], [14.4, 1.39], [10.99, 2.06], [10.99, 2.05], [10.66, 2.11], [10.62, 2.12], [10.49, 1.45], [7.5, 2.03], [7.62, 2.68], [7.59, 2.69]]
core = [[9.14, 8.84], [9.89, 12.65], [12.3, 12.17], [11.55, 8.36]]

O = np.array([2.05, 14.6])
d = np.array([20.26, 10.95]) - O
u = d / np.linalg.norm(d)
v = np.array([-u[1], u[0]])  # left-normal; downward into plate is -v
w = -v

def to_local(p):
    r = np.array(p) - O
    return [round(float(r @ u), 3), round(float(r @ w), 3)]

def to_global(s, t):
    p = O + s * u + t * w
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

print("u =", u, "w =", w)
print("outline local (s,t):")
for p in outline:
    print(p, to_local(p))
print("core local:")
for p in core:
    print(p, to_local(p))
