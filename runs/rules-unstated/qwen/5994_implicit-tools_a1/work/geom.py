import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(D['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in D['cores']]

S_DEG, S_ORG = 26.5, (17.61, 0.0)
N_DEG, N_ORG = 21.3, (0.15, 38.04)

def make_frame(deg, org):
    a = math.radians(deg)
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-math.sin(a), math.cos(a)])
    o = np.array(org)
    def to(p):
        q = np.asarray(p, dtype=float) - o
        return (float(q @ u), float(q @ v))
    def back(s, t):
        p = o + s * u + t * v
        return (float(p[0]), float(p[1]))
    return to, back

s_to, s_back = make_frame(S_DEG, S_ORG)
n_to, n_back = make_frame(N_DEG, N_ORG)

def clip_halfplane(poly, frame_to, axis, value, keep_below=True):
    # axis 's' or 't' in local frame; build big box in local coords and transform back
    to, back = (s_to, s_back) if frame_to == 's' else (n_to, n_back)
    if axis == 't':
        b = box(-100, -100 if keep_below else value, 200, value if keep_below else 200)
    else:
        b = box(-100 if keep_below else value, -100, value if keep_below else 200, 200)
    gp = Polygon([back(*p) for p in b.exterior.coords])
    return poly.intersection(gp)

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for t in [10, 14, 18, 22, 24, 26, 30]:
        a = clip_halfplane(OUTLINE, 's', 't', t, True).area
        print('south t<=%g area %.1f' % (t, a))
    for t in [-30, -24, -20, -16, -14, -10, -6]:
        a = clip_halfplane(OUTLINE, 'n', 't', t, False).area
        print('north t>=%g area %.1f' % (t, a))
    fig, ax = plt.subplots(figsize=(11, 13))
    x, y = OUTLINE.exterior.xy
    ax.plot(x, y, 'k-', lw=2)
    for c, p in zip(D['cores'], CORES):
        xx, yy = p.exterior.xy
        ax.fill(xx, yy, color='0.6')
        ax.plot(xx, yy, 'k-', lw=1)
        for h in p.interiors:
            hx, hy = h.xy
            ax.fill(hx, hy, color='white')
            ax.plot(hx, hy, 'k-', lw=1)
        cen = p.representative_point()
        ax.text(cen.x, cen.y, c['type'][:5], ha='center', fontsize=8)
    # south grid
    for s in range(0, 25):
        pts = [s_back(s, t) for t in np.arange(-2, 45, 0.5)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs, ys, color='red', lw=0.3, alpha=0.5)
        ax.text(*s_back(s, -1.2), str(s), color='red', fontsize=6)
    for t in range(0, 45):
        pts = [s_back(s, t) for s in np.arange(-2, 26, 0.5)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs, ys, color='red', lw=0.3, alpha=0.5)
        ax.text(*s_back(-1.5, t), str(t), color='red', fontsize=6)
    for s in range(0, 25, 2):
        pts = [n_back(s, t) for t in np.arange(-45, 3, 0.5)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs, ys, color='blue', lw=0.3, alpha=0.5)
        ax.text(*n_back(s, 1.0), str(s), color='blue', fontsize=6)
    for t in range(-44, 2, 2):
        pts = [n_back(s, t) for s in np.arange(-2, 26, 0.5)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs, ys, color='blue', lw=0.3, alpha=0.5)
        ax.text(*n_back(-1.8, t), str(t), color='blue', fontsize=6)
    ax.set_aspect('equal')
    ax.set_xlim(-4, 40); ax.set_ylim(-4, 47)
    fig.savefig('/home/agent/work/base.png', dpi=110)
    print('saved base.png')
