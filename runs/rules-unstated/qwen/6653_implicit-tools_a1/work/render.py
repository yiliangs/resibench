import json, math, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import D, OUT, CORES
from frame import to_local, to_world

SHIFT = np.array([9.63, -4.90])

def uv(p):
    return to_local(p) - SHIFT

def poly_uv(poly):
    ext = uv(np.array(poly.exterior.coords))
    holes = [uv(np.array(h.coords)) for h in poly.interiors]
    return ext, holes

def add_poly(ax, p, **kw):
    e, hs = poly_uv(p)
    ax.add_patch(MPoly(e, closed=True, **kw))
    for h in hs:
        ax.add_patch(MPoly(h, closed=True, facecolor='white', edgecolor='none'))

def draw(fname, lay, title=''):
    fig, ax = plt.subplots(figsize=(11, 16))
    F = lay['facade']
    add_poly(ax, OUT, facecolor='#e8e4da', edgecolor='k', lw=1.5)
    inner = OUT.buffer(-F, join_style=2)
    fb = OUT.difference(inner)
    add_poly(ax, fb, facecolor='#7a7a7a', edgecolor='none')
    for t, c in CORES:
        add_poly(ax, c, facecolor='#b9c6d6', edgecolor='#33506e', lw=1.0)
        cen = uv(np.array(c.representative_point().coords)[0])
        ax.text(cen[0], cen[1], t, fontsize=7, ha='center', color='#22364a')
    for wl in lay['walls']:
        ln = LineString(wl['path'])
        if wl['thickness'] > 0:
            b = ln.buffer(wl['thickness'] / 2, cap_style=2, join_style=2)
            for g in (b.geoms if hasattr(b, 'geoms') else [b]):
                add_poly(ax, g, facecolor='#3a3a3a', edgecolor='none')
        else:
            p = uv(np.array(wl['path']))
            ax.plot(p[:, 0], p[:, 1], '--', color='#888', lw=0.8)
    # doors as white gaps
    for dr in lay['doors']:
        p = np.array(dr['at'], dtype=float)
        best = None
        for wl in lay['walls']:
            ln = LineString(wl['path'])
            if ln.distance(Point(p)) <= max(wl['thickness'], 0) / 2 + 0.03:
                cs = list(ln.coords)
                for a, c in zip(cs[:-1], cs[1:]):
                    if LineString([a, c]).distance(Point(p)) <= max(wl['thickness'], 0) / 2 + 0.03:
                        d = np.array(c) - np.array(a); d /= np.linalg.norm(d)
                        best = (d, wl['thickness']); break
            if best: break
        if best:
            d, t = best
            n = np.array([-d[1], d[0]])
            hw = dr['width'] / 2
            rect = np.array([p - d * hw - n * (t / 2 + 0.01), p + d * hw - n * (t / 2 + 0.01),
                             p + d * hw + n * (t / 2 + 0.01), p - d * hw + n * (t / 2 + 0.01)])
            ax.add_patch(MPoly(uv(rect), closed=True, facecolor='white', edgecolor='#0a0', lw=0.8))
    for lb in lay['labels']:
        q = uv(np.array(lb['at'], dtype=float))
        ax.plot(q[0], q[1], 'o', ms=2, color='r')
        ax.text(q[0], q[1] + 0.15, lb['type'] + ('' if 'unit' not in lb else f" u{lb['unit']}"),
                fontsize=7, ha='center', color='#900')
    ax.set_xticks(np.arange(-1, 14, 1)); ax.set_yticks(np.arange(-1, 28, 1))
    ax.grid(True, lw=0.3, color='#bbb')
    ax.set_xlim(-1.5, 13.5); ax.set_ylim(-1.5, 28)
    ax.set_aspect('equal'); ax.set_title(title)
    fig.tight_layout(); fig.savefig(fname, dpi=110); plt.close(fig)

if __name__ == '__main__':
    lay = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json'))
    draw('/home/agent/work/plan.png', lay, 'floor plan (local u,v frame)')
    print('ok')
