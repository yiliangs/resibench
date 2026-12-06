import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import numpy as np
import build as B

res, unlab, net, cov = B.evaluate(False)
WALLS, LABELS, DOORS = B.WALLS, B.LABELS, B.DOORS

COL = {'living': '#cde6c7', 'kitchen': '#f6e2b3', 'bedroom': '#cfe0f3',
       'bathroom': '#e3d3ef', 'corridor': '#efe9dc', 'storeroom': '#e8e2d0',
       'balcony': '#d9efe9'}

def plot(fname, transform=None):
    from shapely.ops import transform as st
    T = (lambda g: st(transform, g)) if transform else (lambda g: g)
    fig, ax = plt.subplots(figsize=(17, 14))
    O = T(B.O)
    ax.add_patch(MPoly(list(O.exterior.coords), closed=True, fc='#f7f7f7', ec='k', lw=2))
    for typ, u, a, f in res:
        f = T(f)
        c = COL.get(typ, '#ddd')
        if u is None:
            c = '#d8d8d8'
        ax.add_patch(MPoly(list(f.exterior.coords), closed=True, fc=c, ec='0.4', lw=0.6))
        cx, cy = f.centroid.x, f.centroid.y
        ax.text(cx, cy, f'{typ}\n{u if u is not None else "pub"}\n{a:.1f}', ha='center', va='center', fontsize=7)
    for p, t in WALLS:
        if t > 0:
            g = T(B.wall_poly(p, t))
            if g.geom_type == 'Polygon':
                gs = [g]
            else:
                gs = list(g.geoms)
            for gg in gs:
                ax.add_patch(MPoly(list(gg.exterior.coords), closed=True, fc='#333', ec='none'))
                for h in gg.interiors:
                    ax.add_patch(MPoly(list(h.coords), closed=True, fc='#f7f7f7', ec='none'))
        else:
            xs = [q[0] for q in p]; ys = [q[1] for q in p]
            ax.plot(xs, ys, ls=':', c='0.3', lw=1)
    for c in B.CORE:
        c = T(c)
        ax.add_patch(MPoly(list(c.exterior.coords), closed=True, fc='#f3b8b8', ec='r', lw=0.8))
        for h in c.interiors:
            ax.add_patch(MPoly(list(h.coords), closed=True, fc='#f7f7f7', ec='r', lw=0.8))
    for pt, w, kind in DOORS:
        q = T(Point(pt))
        ax.plot(q.x, q.y, 'o', ms=4, mfc='none', mec='b' if kind == 'entrance' else 'g')
    for f in unlab:
        f = T(f)
        ax.add_patch(MPoly(list(f.exterior.coords), closed=True, fc='none', ec='m', lw=0.8, ls='--'))
    ax.set_aspect('equal')
    ax.grid(True, lw=0.25, color='0.9')
    if transform is None:
        ax.set_xticks(np.arange(6, 33, 1)); ax.set_yticks(np.arange(-6, 16, 1))
        ax.set_xlim(5.5, 32); ax.set_ylim(-6.5, 15.5)
    fig.savefig(fname, dpi=110, bbox_inches='tight')
    plt.close(fig)

plot('/home/agent/work/plan_rot.png')
from geom import R
def back(x, y):
    x = np.asarray(x); y = np.asarray(y)
    return (R.T[0, 0]*x + R.T[0, 1]*y, R.T[1, 0]*x + R.T[1, 1]*y)
plot('/home/agent/work/plan_orig.png', transform=back)
print('net', {k: round(v, 2) for k, v in net.items()}, 'cov', round(cov*100, 2))
