import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from data import OUTLINE, CORES

A = np.arctan(0.096)
CA, SA = np.cos(A), np.sin(A)
O = np.array([0.0, 10.41])

def to_uv(pts):
    p = np.asarray(pts, dtype=float) - O
    return np.stack([p[:, 0] * CA - p[:, 1] * SA, p[:, 0] * SA + p[:, 1] * CA], axis=1)

def to_xy(pts):
    p = np.asarray(pts, dtype=float)
    return np.stack([p[:, 0] * CA + p[:, 1] * SA, -p[:, 0] * SA + p[:, 1] * CA], axis=1) + O

def r2(pts):
    return [[round(float(x), 2), round(float(y), 2)] for x, y in np.asarray(pts)]

if __name__ == "__main__":
    uv = to_uv(OUTLINE)
    print("angle deg", np.degrees(A))
    print("outline uv:")
    for p in uv:
        print(f"  ({p[0]:7.2f}, {p[1]:7.2f})")
    print("cores uv bounds:")
    for i, c in enumerate(CORES):
        q = to_uv(c["polygon"])
        print(i, c["type"], np.round(q.min(axis=0), 2), np.round(q.max(axis=0), 2))
    # simplify: snap
    print("\nunique u:", sorted(set(np.round(uv[:, 0], 1))))
    print("unique v:", sorted(set(np.round(uv[:, 1], 1))))
