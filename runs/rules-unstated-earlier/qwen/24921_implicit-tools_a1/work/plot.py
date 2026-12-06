import json, sys
from shapely.geometry import Polygon, Point
from check import INPUT, core_poly, analyse, wall_poly
from shapely.ops import unary_union

S = 40  # px per metre


def svg_poly(p, fill, stroke="#333", sw=1, op=1.0):
    out = []
    rings = [p.exterior] + list(p.interiors) if hasattr(p, "exterior") else []
    d = ""
    for r in rings:
        pts = " ".join(f"{x*S:.1f},{(H-y)*S:.1f}" for x, y in r.coords)
        d += f"M {pts} Z "
    out.append(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" fill-rule="evenodd"/>')
    return "".join(out)


def render(layout=None, fname="plan.svg"):
    global H
    outline = Polygon(INPUT["outline"])
    H = outline.bounds[3] + 0.5
    W = outline.bounds[2] + 0.5
    els = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S:.0f}" height="{H*S:.0f}" viewBox="0 0 {W*S:.0f} {H*S:.0f}">',
           f'<rect width="100%" height="100%" fill="white"/>']
    for i in range(int(W) + 1):
        els.append(f'<line x1="{i*S}" y1="0" x2="{i*S}" y2="{H*S}" stroke="#eee"/>')
        els.append(f'<text x="{i*S+2}" y="12" font-size="10" fill="#999">{i}</text>')
    for j in range(int(H) + 1):
        els.append(f'<line x1="0" y1="{(H-j)*S}" x2="{W*S}" y2="{(H-j)*S}" stroke="#eee"/>')
        els.append(f'<text x="2" y="{(H-j)*S-2}" font-size="10" fill="#999">{j}</text>')
    els.append(svg_poly(outline, "#f7f7f7", "#000", 2))
    if layout:
        interior = outline.buffer(-layout["facade"], join_style=2)
        els.append(svg_poly(interior, "#ffffff", "#bbb", 1))
    for c in INPUT["cores"]:
        els.append(svg_poly(core_poly(c), "#c9c9c9", "#555", 1))
    if layout:
        parts, out, interior, cores, walls = analyse(layout, verbose=False)
        colors = {"living": "#ffe9b0", "kitchen": "#ffd0a0", "dining": "#ffe0c0", "bedroom": "#cfe4ff",
                  "bathroom": "#c9f0ef", "corridor": "#e6e6e6", "storeroom": "#e3d5f0", "balcony": "#d8f5c8"}
        for p, hits in out:
            if len(hits) == 1:
                l = layout["labels"][hits[0]]
                col = colors.get(l["type"], "#fff")
                if l.get("unit") is None:
                    col = "#d0d0d0"
                els.append(svg_poly(p, col, "#999", 0.5))
                cx, cy = p.representative_point().coords[0]
                els.append(f'<text x="{cx*S:.0f}" y="{(H-cy)*S:.0f}" font-size="11" text-anchor="middle" fill="#222">{l["type"][:4]}{l.get("unit","")}</text>')
                els.append(f'<text x="{cx*S:.0f}" y="{(H-cy)*S+12:.0f}" font-size="10" text-anchor="middle" fill="#555">{p.area:.1f}</text>')
            else:
                els.append(svg_poly(p, "#ffbbbb", "#999", 0.5))
                cx, cy = p.representative_point().coords[0]
                els.append(f'<text x="{cx*S:.0f}" y="{(H-cy)*S:.0f}" font-size="11" text-anchor="middle" fill="#900">?{p.area:.1f}</text>')
        for w in layout["walls"]:
            els.append(svg_poly(wall_poly(w), "#333", "#333", 0.5))
        for l in layout["labels"]:
            x, y = l["at"]
            els.append(f'<circle cx="{x*S}" cy="{(H-y)*S}" r="2" fill="red"/>')
        for d in layout["doors"]:
            x, y = d["at"]
            els.append(f'<circle cx="{x*S}" cy="{(H-y)*S}" r="{d["width"]*S/2:.0f}" fill="none" stroke="#0a0" stroke-width="2"/>')
    els.append("</svg>")
    open(fname, "w").write("\n".join(els))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        render(json.load(open(sys.argv[1])), sys.argv[2] if len(sys.argv) > 2 else "plan.svg")
    else:
        render(None, "outline.svg")
