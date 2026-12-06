import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from geom import OUT, CORES, xy2ab
from build import analyse, D, ab2xy

walls_xy, bands, fb, faces, assigned, tot, problems = analyse(False)
COL = {'living': '#ffe9c7', 'kitchen': '#ffd9d9', 'bedroom': '#d9e8ff',
       'bathroom': '#d6f0ee', 'corridor': '#ececec', 'storeroom': '#e6dcc8',
       'balcony': '#dff0d0'}

fig, ax = plt.subplots(figsize=(11, 15))


def draw(g, fc, ec='none', lw=0.5, z=1):
    ax.add_patch(MP(list(g.exterior.coords), closed=True, facecolor=fc,
                    edgecolor=ec, linewidth=lw, zorder=z))


draw(OUT, '#f7f7f7', '#000', 1.0, 0)
draw(fb, '#8a8a8a', z=1)
for i, f in enumerate(faces):
    if i in assigned:
        ty, un = assigned[i]
        draw(f, COL[ty] if un is not None else '#c9c9c9', '#666', 0.5, 2)
    else:
        draw(f, '#ffffff', '#666', 0.5, 2)
for b in bands:
    for g in (b.geoms if hasattr(b, 'geoms') else [b]):
        draw(g, '#333', z=3)
for c in CORES:
    draw(c, '#555', '#000', 0.8, 4)
for (ab, w, kind) in D:
    x, y = ab2xy(*ab)
    ax.plot([x], [y], 'o', ms=3, color='#c62828', zorder=6)
for i, f in enumerate(faces):
    if i not in assigned:
        continue
    ty, un = assigned[i]
    p = f.representative_point()
    lbl = ty if un is None else f'{ty}\nu{un}'
    ax.text(p.x, p.y, f'{lbl}\n{f.area:.1f}', ha='center', va='center',
            fontsize=6.5, zorder=7)
ax.set_aspect('equal')
ax.autoscale_view()
ax.set_title('floor 45839  —  net u0 %.1f/88   u1 %.1f/97' % (tot[0], tot[1]))
ax.axis('off')
plt.tight_layout()
plt.savefig('/home/agent/work/plan.png', dpi=130)
print('ok')
