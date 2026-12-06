import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA
from check import compute_rooms, wall_band

lay = json.load(open("layout.json"))
outline = DATA["outline"]; cores = DATA["cores"]
facade = lay["facade"]; walls = lay["walls"]; labels = lay["labels"]; doors = lay["doors"]
poly = Polygon(outline)
interior = poly.buffer(-facade, join_style=2)
parts = compute_rooms(outline, facade, walls, cores)

S = 42
minx, miny, maxx, maxy = poly.bounds
W = (maxx-minx)*S+40; H = (maxy-miny)*S+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)
def pts(coords): return " ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in coords)

ucol = {0:"#cfe3ff", 1:"#ffe6cc", None:"#e6e6e6"}
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" style="background:#fff">']
# facade band
fb = poly.difference(interior)
for g in (fb.geoms if fb.geom_type=='MultiPolygon' else [fb]):
    svg.append(f'<polygon points="{pts(g.exterior.coords)}" fill="#bbbbbb"/>')
# rooms
lab_by_region = {}
for lab in labels:
    pt = Point(lab["at"])
    for i,p in enumerate(parts):
        if p.covers(pt): lab_by_region[i]=lab; break
for i,p in enumerate(parts):
    lab = lab_by_region.get(i)
    col = ucol.get(lab.get("unit") if lab else None, "#f5f5f5") if lab else "#f0f0f0"
    if lab is None: col="#ffffff"
    svg.append(f'<polygon points="{pts(p.exterior.coords)}" fill="{col}" stroke="#999" stroke-width="0.5"/>')
# cores
for c in cores:
    cp=c["polygon"]
    svg.append(f'<polygon points="{pts(cp)}" fill="#555555"/>')
# walls
for w in walls:
    t=w["thickness"]
    if t>0:
        svg.append(f'<polyline points="{pts(w["path"])}" fill="none" stroke="#222" stroke-width="{t*S:.1f}" stroke-linecap="butt"/>')
    else:
        svg.append(f'<polyline points="{pts(w["path"])}" fill="none" stroke="#222" stroke-width="1" stroke-dasharray="4,3"/>')
# doors
for d in doors:
    x,y=d["at"]; col="#cc0000" if d["kind"]=="entrance" else "#0066cc"
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{col}"/>')
# labels
for lab in labels:
    x,y=lab["at"]; u=lab.get("unit")
    txt=lab["type"][:4]+(f"/{u}" if u is not None else "")
    svg.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#000">{txt}</text>')
svg.append(f'<polygon points="{pts(outline)}" fill="none" stroke="#000" stroke-width="2"/>')
svg.append('</svg>')
open("layout.svg","w").write("\n".join(svg))
print("wrote layout.svg", W, H)
