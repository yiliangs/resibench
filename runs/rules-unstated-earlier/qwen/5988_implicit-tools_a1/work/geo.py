import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INP['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in INP['cores']]
CORE_TYPES = [c['type'] for c in INP['cores']]

def wall_band(w):
    t = w['thickness']
    if t <= 0:
        return LineString(w['path']).buffer(0.001, cap_style=2, join_style=2)
    return LineString(w['path']).buffer(t/2.0, cap_style=2, join_style=2)

def facade_band(f):
    return OUTLINE.difference(OUTLINE.buffer(-f, join_style=2))

def interior(f):
    return OUTLINE.buffer(-f, join_style=2)

def spaces(layout):
    f = layout['facade']
    region = interior(f)
    cuts = [Polygon(c.exterior) for c in CORES]
    cuts += [wall_band(w) for w in layout['walls']]
    rem = region
    for c in cuts:
        if c.is_empty or c.area <= 0:
            continue
        if not c.is_valid:
            c = c.buffer(0)
        rem = rem.difference(c)
    polys = list(rem.geoms) if isinstance(rem, (MultiPolygon,)) else [rem]
    polys = [p for p in polys if p.area > 1e-6]
    return polys

def label_space(polys, at):
    pt = Point(at)
    for i, p in enumerate(polys):
        if p.covers(pt):
            return i
    return None

def door_sides(layout, d):
    """find wall containing door point, return two sample points either side"""
    pt = Point(d['at'])
    best = None
    for w in layout['walls']:
        ls = LineString(w['path'])
        if ls.distance(pt) < 0.02:
            # direction at nearest point
            proj = ls.interpolate(ls.project(pt))
            eps = 0.05
            a = ls.interpolate(max(0, ls.project(pt)-eps))
            b = ls.interpolate(min(ls.length, ls.project(pt)+eps))
            dx, dy = b.x-a.x, b.y-a.y
            L = math.hypot(dx, dy)
            nx, ny = -dy/L, dx/L
            off = w['thickness']/2 + 0.06
            best = ((pt.x+nx*off, pt.y+ny*off), (pt.x-nx*off, pt.y-ny*off))
            break
    return best

def analyse(layout, verbose=True):
    polys = spaces(layout)
    labels = layout['labels']
    idx_of = []
    for lab in labels:
        idx_of.append(label_space(polys, lab['at']))
    # area per label
    areas = []
    for lab, i in zip(labels, idx_of):
        areas.append(polys[i].area if i is not None else 0.0)
    unit_area = {}
    for lab, a in zip(labels, areas):
        if 'unit' in lab:
            unit_area[lab['unit']] = unit_area.get(lab['unit'], 0) + a
    # connectivity via doors
    n = len(polys)
    adj = {i: set() for i in range(n)}
    door_info = []
    for d in layout['doors']:
        sides = door_sides(layout, d)
        if sides is None:
            door_info.append((d, None, None)); continue
        i = label_space(polys, sides[0]); j = label_space(polys, sides[1])
        door_info.append((d, i, j))
        if i is not None and j is not None:
            adj[i].add(j); adj[j].add(i)
    if verbose:
        print('spaces:', n)
        for k, (lab, i, a) in enumerate(zip(labels, idx_of, areas)):
            print(f"  label {k} {lab} -> space {i} area {a:.2f}")
        print('unit areas:', {u: round(a,2) for u,a in sorted(unit_area.items())})
        for d, i, j in door_info:
            li = labels[i] if i is not None and i < len(labels) else None
            print('door', d['at'], d['kind'], '->', i, j)
        unl = [ (i, round(p.area,2)) for i,p in enumerate(polys) if i not in idx_of ]
        print('unlabelled spaces:', unl)
    return polys, idx_of, areas, unit_area, adj, door_info

def svg(layout, path, extra=None):
    f = layout['facade'] if layout else 0.3
    minx, miny, maxx, maxy = OUTLINE.bounds
    pad = 1.0
    W = (maxx-minx+2*pad); H = (maxy-miny+2*pad)
    sc = 22
    def T(x, y):
        return ((x-minx+pad)*sc, (maxy+pad-y)*sc)
    def poly_pts(p):
        return ' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in p.exterior.coords)
    def poly_path(p):
        rings = [p.exterior] + list(p.interiors)
        d = ''
        for r in rings:
            pts = [T(x,y) for x,y in r.coords]
            d += 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts) + ' Z '
        return d
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*sc:.0f}" height="{H*sc:.0f}" viewBox="0 0 {W*sc:.0f} {H*sc:.0f}">']
    out.append(f'<rect width="100%" height="100%" fill="white"/>')
    # grid every 5 m
    for gx in range(0, int(maxx)+5, 5):
        a=T(gx,miny-pad); b=T(gx,maxy+pad)
        out.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="{a[0]+2}" y="{H*sc-4}" font-size="10" fill="#999">{gx}</text>')
    for gy in range(0, int(maxy)+5, 5):
        a=T(minx-pad,gy); b=T(maxx+pad,gy)
        out.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="2" y="{a[1]-2}" font-size="10" fill="#999">{gy}</text>')
    out.append(f'<polygon points="{poly_pts(OUTLINE)}" fill="#f7f7f7" stroke="black" stroke-width="2"/>')
    fb = facade_band(f)
    for g in (fb.geoms if hasattr(fb,'geoms') else [fb]):
        out.append(f'<path d="{poly_path(g)}" fill="#444" fill-rule="evenodd"/>')
    for c, t in zip(CORES, CORE_TYPES):
        col = {'staircase':'#b0b0b0','elevator':'#808080','shaft':'#606060'}[t]
        out.append(f'<polygon points="{poly_pts(Polygon(c.exterior))}" fill="{col}" stroke="black" stroke-width="1"/>')
    if layout:
        polys = spaces(layout)
        cols = ['#ffd9d9','#d9e8ff','#d9ffd9','#fff3c9','#ead9ff','#ffe0c9','#d9fff3','#f0f0d0']
        lab_of = {}
        for lab in layout['labels']:
            i = label_space(polys, lab['at'])
            lab_of[i] = lab
        for i, p in enumerate(polys):
            lab = lab_of.get(i)
            fill = '#ffffff'
            if lab is not None:
                if 'unit' in lab: fill = cols[lab['unit'] % len(cols)]
                else: fill = '#c9c9c9'
            out.append(f'<path d="{poly_path(p)}" fill="{fill}" fill-opacity="0.8" fill-rule="evenodd" stroke="#333" stroke-width="0.6"/>')
        for w in layout['walls']:
            pts = ' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in w['path'])
            sw = max(w['thickness']*sc, 0.8)
            out.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{sw:.1f}"/>')
        for d in layout['doors']:
            x,y = T(*d['at'])
            col = 'red' if d['kind']=='entrance' else 'blue'
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{d["width"]*sc/2:.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
        for lab in layout['labels']:
            x,y = T(*lab['at'])
            txt = lab['type'] + (f" u{lab['unit']}" if 'unit' in lab else '')
            out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="11" text-anchor="middle" fill="#000">{txt}</text>')
    if extra:
        out.append(extra(T, sc))
    out.append('</svg>')
    open(path,'w').write('\n'.join(out))
