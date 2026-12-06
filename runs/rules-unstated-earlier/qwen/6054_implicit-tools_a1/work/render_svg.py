import json
from shapely.geometry import Polygon
from analyze import DATA, outline

lay = json.load(open("/home/agent/work/layout.json"))
S = 22.0  # px per metre
# global bbox
xs = [p[0] for p in DATA["outline"]]; ys = [p[1] for p in DATA["outline"]]
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
W = (maxx-minx)*S+40; H = (maxy-miny)*S+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)   # flip y
def pts_str(pts): return " ".join("%.1f,%.1f"%(X(x),Y(y)) for x,y in pts)
col = {"living":"#ffe9a8","kitchen":"#cfe8ff","bedroom":"#d8f0d0","bathroom":"#e6d8f5",
       "corridor":"#f0f0f0","storeroom":"#f5d8c0","dining":"#fff0c0","balcony":"#c8e8e0"}
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">'%(W,H)]
out.append('<rect width="100%%" height="100%%" fill="white"/>')
out.append('<polygon points="%s" fill="#fafafa" stroke="black" stroke-width="3"/>'%pts_str(DATA["outline"]))
try:
    cells = json.load(open("/home/agent/work/cells.json"))
    for c in cells:
        t = c["type"] or "unused"
        fill = col.get(t, "#ffffff")
        out.append('<polygon points="%s" fill="%s" stroke="none"/>'%(pts_str(c["poly"]), fill))
except FileNotFoundError:
    pass
for c in DATA["cores"]:
    out.append('<polygon points="%s" fill="#b8b8b8" stroke="black" stroke-width="1"/>'%pts_str(c["polygon"]))
for w in lay["walls"]:
    t=w["thickness"]; sw=max(t*S,0.8)
    out.append('<polyline points="%s" fill="none" stroke="black" stroke-width="%.1f" stroke-linecap="butt"/>'%(pts_str(w["path"]),sw))
for l in lay["labels"]:
    x,y=l["at"]; t=l["type"]
    lbl=t[:4]+(str(l["unit"]) if "unit" in l else "")
    out.append('<circle cx="%.1f" cy="%.1f" r="2" fill="black"/>'%(X(x),Y(y)))
    out.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle" font-family="sans-serif">%s</text>'%(X(x),Y(y)-4,lbl))
for d in lay["doors"]:
    x,y=d["at"]; c="red" if d["kind"]=="entrance" else "orange"
    out.append('<rect x="%.1f" y="%.1f" width="5" height="5" fill="%s"/>'%(X(x)-2.5,Y(y)-2.5,c))
out.append('</svg>')
open("/home/agent/work/plan.svg","w").write("\n".join(out))
print("saved plan.svg", W, H)
