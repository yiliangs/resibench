import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
LAYOUT = json.load(open('/home/agent/work/layout.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) if isinstance(c['polygon'], list)
         else Polygon(c['polygon']['exterior'], c['polygon'].get('holes', []))
         for c in DATA['cores']]
FAC = LAYOUT['facade']
inner = OUTLINE.buffer(-FAC, join_style=2)
core_union = unary_union(CORES)

segs = []
real_polys, hair_polys = [], []
for w in LAYOUT['walls']:
    pts = w['path']; th = w['thickness']
    line = LineString(pts)
    segs.append((pts, th))
    if th > 0:
        real_polys.append(line.buffer(th/2, cap_style=2, join_style=2))
    else:
        hair_polys.append(line.buffer(0.005, cap_style=2))
wall_union = unary_union(real_polys + hair_polys)
real_union = unary_union(real_polys)

door_rects = []
for d in LAYOUT['doors']:
    px, py = d['at']
    best = None
    for pts, th in segs:
        if th == 0: continue
        for i in range(len(pts)-1):
            ax, ay = pts[i]; bx, by = pts[i+1]
            dx, dy = bx-ax, by-ay
            L2 = dx*dx+dy*dy
            if L2 == 0: continue
            u = ((px-ax)*dx+(py-ay)*dy)/L2
            if -0.001 <= u <= 1.001:
                qx, qy = ax+u*dx, ay+u*dy
                dist = math.hypot(px-qx, py-qy)
                if dist < 0.09:
                    ln = math.sqrt(L2); ux, uy = dx/ln, dy/ln
                    hw = d['width']/2; ext = th/2+0.03
                    corners = [(qx-ux*hw-uy*ext, qy-uy*hw+ux*ext),
                               (qx+ux*hw-uy*ext, qy+uy*hw+ux*ext),
                               (qx+ux*hw+uy*ext, qy+uy*hw-ux*ext),
                               (qx-ux*hw+uy*ext, qy-uy*hw-ux*ext)]
                    door_rects.append(Polygon(corners))
                    best = dist; break
        if best is not None: break
    if best is None:
        print("DOOR NOT ON WALL:", d)

residual = inner.difference(unary_union([wall_union, core_union]))
spaces = [g for g in residual.geoms if g.area > 0.02] if residual.geom_type=='MultiPolygon' else [residual]
assigned = {}; unit_areas = {}; problems = []
for lab in LAYOUT['labels']:
    pt = Point(lab['at'])
    hit = [i for i,sp in enumerate(spaces) if sp.contains(pt)]
    if len(hit) != 1:
        problems.append(f"label {lab} hits {len(hit)}"); continue
    i = hit[0]
    if i in assigned: problems.append(f"double label {lab}")
    assigned[i] = lab
    u = lab.get('unit')
    if u is not None: unit_areas[u] = unit_areas.get(u,0)+spaces[i].area
unused = [sp for i,sp in enumerate(spaces) if i not in assigned]
unused_area = sum(sp.area for sp in unused)
coverage = 1-unused_area/OUTLINE.area

wall_cut = real_union.difference(unary_union(door_rects))
res2 = inner.difference(unary_union([wall_cut, core_union]))
comps = [g for g in res2.geoms if g.area > 0.05] if res2.geom_type=='MultiPolygon' else [res2]
def comp_of(pt): return [i for i,cg in enumerate(comps) if cg.contains(pt)]
publab = [lab for lab in LAYOUT['labels'] if lab['type']=='corridor' and 'unit' not in lab]
pub = comp_of(Point(publab[0]['at']))
conn_ok = len(pub)==1
if not conn_ok: problems.append(f"public comps {pub}")
else:
    for u in range(DATA['units']):
        cs = set()
        for lab in LAYOUT['labels']:
            if lab.get('unit')==u:
                cc = comp_of(Point(lab['at']))
                if len(cc)!=1: conn_ok=False; problems.append(f"u{u} {lab['type']} comps {cc}")
                cs.update(cc)
        if len(cs)!=1: conn_ok=False; problems.append(f"u{u} disconnected {cs}")
        elif pub[0] not in cs: conn_ok=False; problems.append(f"u{u} no public access")

# entrance doors must join unit comp to public comp
for d in LAYOUT['doors']:
    if d['kind']!='entrance': continue
    r = None
    px, py = d['at']
    # find door rect by center proximity
    for dr in door_rects:
        if dr.distance(Point(px,py)) < 0.15:
            r = dr; break
    if r is None: problems.append(f"entrance rect missing {d}"); continue
    touch = [i for i,cg in enumerate(comps) if cg.intersects(r)]
    if pub[0] not in touch: problems.append(f"entrance not on public side {d}")

targets = {p['unit_index']: p['net_area'] for p in DATA['programme']}
print("=== FINAL FILE CHECK ===")
for u in sorted(targets):
    a = unit_areas.get(u,0)
    print(f"unit {u}: {a:7.2f} / {targets[u]}  ({100*(a-targets[u])/targets[u]:+.1f}%)")
print(f"coverage {100*coverage:.2f}% (limit 95%)  unused {unused_area:.2f} m2")
print("connectivity:", "OK" if conn_ok else "FAIL")
print("max wall th:", max(w['thickness'] for w in LAYOUT['walls']), " facade:", FAC)
for p in problems: print("PROBLEM:", p)
if not problems: print("ALL CHECKS PASSED")

# render
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig, ax = plt.subplots(figsize=(20,8))
    ax.add_patch(MP(list(OUTLINE.exterior.coords), closed=True, fc='#f5f0e8', ec='k', lw=1.5))
    for g in ([wall_union] if wall_union.geom_type=='Polygon' else wall_union.geoms):
        ax.add_patch(MP(list(g.exterior.coords), closed=True, fc='#444', ec='none'))
    for c in CORES:
        ax.add_patch(MP(list(c.exterior.coords), closed=True, fc='#999', ec='k', lw=0.5))
    colors = {0:'#ffd9b3',1:'#cce5ff',2:'#d5f5d5',3:'#f5d5e8',4:'#fff3b3',5:'#e0d5f5'}
    for i, lab in assigned.items():
        sp = spaces[i]
        u = lab.get('unit')
        fc = colors.get(u, '#eeeeee')
        for g in ([sp] if sp.geom_type=='Polygon' else sp.geoms):
            ax.add_patch(MP(list(g.exterior.coords), closed=True, fc=fc, ec='none', alpha=0.6))
        cx, cy = sp.centroid.coords[0]
        ax.text(cx, cy, f"{lab['type'][:4]}\n{sp.area:.1f}", ha='center', va='center', fontsize=6)
    for d in LAYOUT['doors']:
        ax.plot(*d['at'], 'r+', ms=6)
    ax.set_xlim(-1,62); ax.set_ylim(-1,24); ax.set_aspect('equal')
    fig.savefig('/home/agent/work/preview.png', dpi=130, bbox_inches='tight')
    print("preview written")
except ImportError as e:
    print("no matplotlib:", e)
