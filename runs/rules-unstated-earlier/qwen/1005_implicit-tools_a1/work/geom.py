import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

DATA = {"floor_id": 1005, "units": 3, "outline": [[8.19, 3.43], [8.42, 4.58], [7.68, 4.81], [6.33, 5.23], [5.95, 4.22], [5.92, 4.15], [3.23, 5.0], [3.49, 6.13], [0.46, 7.09], [0.57, 7.44], [0.77, 8.07], [1.06, 9.01], [0.0, 9.47], [0.83, 12.11], [1.96, 11.85], [4.08, 18.59], [4.09, 18.58], [4.16, 18.81], [8.31, 17.5], [13.82, 15.76], [14.05, 16.48], [15.96, 15.88], [17.19, 15.49], [16.96, 14.77], [26.19, 11.86], [26.62, 11.73], [25.39, 7.82], [24.78, 5.89], [25.83, 5.43], [25.23, 3.51], [25.0, 2.78], [23.88, 3.03], [22.92, 0.0], [22.75, 0.06], [22.51, 0.13], [19.16, 1.19], [19.15, 1.19], [11.29, 3.67], [11.12, 3.24], [10.85, 2.59]], "plate_area": 305.41, "cores": [{"type": "shaft", "polygon": [[13.0, 13.16], [12.93, 12.93], [12.36, 13.11], [12.43, 13.33]]}, {"type": "shaft", "polygon": [[12.34, 12.5], [12.47, 12.9], [12.75, 12.81], [12.62, 12.42]]}, {"type": "staircase", "polygon": [[17.67, 8.89], [17.2, 7.39], [13.51, 8.56], [13.56, 8.71], [13.17, 8.83], [13.13, 8.68], [10.39, 9.54], [10.77, 10.74], [12.47, 10.21], [12.57, 10.51], [13.0, 11.87], [13.0, 11.88], [14.31, 16.03], [16.77, 15.25], [15.02, 9.72], [15.34, 9.62], [15.34, 9.63]]}, {"type": "elevator", "polygon": [[12.67, 11.98], [12.25, 10.63], [10.91, 11.05], [11.33, 12.4], [12.63, 11.99]]}], "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 53}, {"unit_index": 1, "rooms": 4.5, "net_area": 90}, {"unit_index": 2, "rooms": 3.5, "net_area": 72}]}

OUTLINE = Polygon(DATA["outline"])
CORES = [Polygon(c["polygon"]) for c in DATA["cores"]]
CORE_U = unary_union(CORES)

def wall_band(w):
    t = w["thickness"]
    ls = LineString(w["path"])
    if t == 0:
        return ls.buffer(0.001)  # hairline for splitting
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def wall_band_real(w):
    t = w["thickness"]
    ls = LineString(w["path"])
    if t == 0:
        return Polygon()
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def spaces(layout):
    facade = layout["facade"]
    inner = OUTLINE.buffer(-facade, join_style=2)
    bands = [wall_band(w) for w in layout["walls"]]
    fband = OUTLINE.difference(inner)
    solid = unary_union([fband] + CORES + bands)
    free = OUTLINE.difference(solid)
    polys = [g for g in (free.geoms if hasattr(free, "geoms") else [free]) if isinstance(g, Polygon)]
    return polys

def door_cut(d, layout):
    p = Point(d["at"])
    w = d["width"]
    # find wall whose centreline contains p (nearest)
    best = None; bd = 1e9
    for wl in layout["walls"]:
        ls = LineString(wl["path"])
        dd = ls.distance(p)
        if dd < bd:
            bd = dd; best = wl
    if best is None or bd > 0.3:
        # maybe facade door: cut through facade band along outline normal
        return facade_door_cut(d, layout)
    ls = LineString(best["path"])
    s = ls.project(p)
    eps = 0.01
    a = ls.interpolate(max(0, s-eps)); b = ls.interpolate(min(ls.length, s+eps))
    dx, dy = b.x-a.x, b.y-a.y
    L = math.hypot(dx, dy); dx, dy = dx/L, dy/L
    t = max(best["thickness"], 0.02) + 0.06
    cx, cy = ls.interpolate(s).x, ls.interpolate(s).y
    # rectangle along wall direction, width w, across thickness t
    hw = w/2; ht = t/2
    nx, ny = -dy, dx
    pts = [(cx-dx*hw-nx*ht, cy-dy*hw-ny*ht), (cx+dx*hw-nx*ht, cy+dy*hw-ny*ht),
           (cx+dx*hw+nx*ht, cy+dy*hw+ny*ht), (cx-dx*hw+nx*ht, cy-dy*hw+ny*ht)]
    return Polygon(pts)

def facade_door_cut(d, layout):
    p = Point(d["at"])
    b = OUTLINE.boundary
    s = b.project(p)
    eps = 0.01
    a = b.interpolate(s-eps); c = b.interpolate(s+eps)
    dx, dy = c.x-a.x, c.y-a.y
    L = math.hypot(dx, dy); dx, dy = dx/L, dy/L
    nx, ny = -dy, dx
    cx, cy = b.interpolate(s).x, b.interpolate(s).y
    hw = d["width"]/2; ht = layout["facade"]/2 + 0.05
    pts = [(cx-dx*hw-nx*ht, cy-dy*hw-ny*ht), (cx+dx*hw-nx*ht, cy+dy*hw-ny*ht),
           (cx+dx*hw+nx*ht, cy+dy*hw+ny*ht), (cx-dx*hw+nx*ht, cy-dy*hw+ny*ht)]
    return Polygon(pts)

def label_spaces(layout):
    polys = spaces(layout)
    out = []
    for lab in layout["labels"]:
        pt = Point(lab["at"])
        hit = None
        for g in polys:
            if g.contains(pt):
                hit = g; break
        out.append((lab, hit))
    return out, polys

def svg(layout=None, fname="plan.svg", extra=None):
    W, H = 900, 700
    minx, miny, maxx, maxy = OUTLINE.bounds
    sc = min((W-40)/(maxx-minx), (H-40)/(maxy-miny))
    def T(x, y):
        return (20+(x-minx)*sc, H-20-(y-miny)*sc)
    def path_of(g):
        s = ""
        rings = [g.exterior] + list(g.interiors)
        for r in rings:
            pts = [T(*c) for c in r.coords]
            s += "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + " Z "
        return s
    els = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
    els.append(f'<path d="{path_of(OUTLINE)}" fill="#eee" stroke="black" stroke-width="1"/>')
    if layout:
        inner = OUTLINE.buffer(-layout["facade"], join_style=2)
        fb = OUTLINE.difference(inner)
        for g in (fb.geoms if hasattr(fb, "geoms") else [fb]):
            if isinstance(g, Polygon):
                els.append(f'<path d="{path_of(g)}" fill="#444" fill-rule="evenodd"/>')
    for c in CORES:
        els.append(f'<path d="{path_of(c)}" fill="#999" stroke="#333"/>')
    if layout:
        labs, polys = label_spaces(layout)
        colors = {"living":"#ffe9a8","kitchen":"#ffd0a0","dining":"#ffe0c0","bedroom":"#c8e6c9","bathroom":"#bbdefb","corridor":"#e1bee7","storeroom":"#d7ccc8","balcony":"#f8bbd0"}
        for lab, g in labs:
            if g is not None:
                col = colors.get(lab["type"], "#fff")
                els.append(f'<path d="{path_of(g)}" fill="{col}" fill-rule="evenodd" stroke="none"/>')
        for w in layout["walls"]:
            t = w["thickness"]
            pts = [T(*c) for c in w["path"]]
            d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
            sw = max(t*sc, 0.8)
            col = "#000" if t > 0 else "#0a0"
            els.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.1f}"/>')
        for d in layout["doors"]:
            cut = door_cut(d, layout)
            els.append(f'<path d="{path_of(cut)}" fill="white" stroke="red" stroke-width="1"/>')
        for lab, g in labs:
            x, y = T(*lab["at"])
            u = lab.get("unit", "-")
            txt = lab["type"][:4] + (f" u{u}" if u != "-" else "")
            area = f"{g.area:.1f}" if g is not None else "MISS"
            els.append(f'<circle cx="{x}" cy="{y}" r="2" fill="black"/>')
            els.append(f'<text x="{x+3}" y="{y}" font-size="10" font-family="sans-serif">{txt} {area}</text>')
    if extra:
        els.extend(extra)
    # grid
    els.append("</svg>")
    with open(fname, "w") as f:
        f.write("\n".join(els))

if __name__ == "__main__":
    print("plate", OUTLINE.area)
    print("cores", [round(c.area,2) for c in CORES], "union", CORE_U.area)
    inner = OUTLINE.buffer(-0.3, join_style=2)
    free = inner.difference(CORE_U)
    print("inner(0.3)", inner.area, "free", free.area)
    svg()
