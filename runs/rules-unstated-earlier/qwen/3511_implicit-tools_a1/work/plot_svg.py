import json, math
import build
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.load(open("layout.json"))
outline=Polygon(build.INPUT["outline"]); cores=[Polygon(c["polygon"]) for c in build.INPUT["cores"]]
fac=data["facade"]; interior=outline.buffer(-fac)
def band(path,t):
    ls=LineString(path)
    if t==0: return ls.buffer(0.0005)
    return ls.buffer(t/2,cap_style=1 if path[0]==path[-1] else 2,join_style=2)
wu=unary_union([band(x["path"],x["thickness"]) for x in data["walls"]])
free=interior.difference(unary_union([wu]+cores))
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.03]
lab_of={}
for lab in data["labels"]:
    p=Point(lab["at"])
    for i,g in enumerate(cells):
        if g.contains(p): lab_of[i]=lab
col={"living":"#f4c77a","kitchen":"#a8d5a2","dining":"#e8e0a0","bedroom":"#a9c7e8","bathroom":"#c9b3e0","corridor":"#dddddd","storeroom":"#d8c8a8"}
S=28; Wd=22*S; Hd=20*S
def X(x): return x*S
def Y(y): return Hd-y*S
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}"><rect width="{Wd}" height="{Hd}" fill="white"/>']
def poly(g,fill,stroke="#333",sw=0.5,op=1):
    pts=" ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in g.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(outline,"#ffffff","#000",2)
for i,g in enumerate(cells):
    lab=lab_of.get(i); fill=col.get(lab["type"],"#ff9999") if lab else "#ffcccc"
    if lab and lab.get("unit")==1: fill=col.get(lab["type"],"#ff9999")
    poly(g,fill)
for c in cores: poly(c,"#888888","#000",1)
# walls
for w in data["walls"]:
    b=band(w["path"],w["thickness"])
    for g in (b.geoms if hasattr(b,'geoms') else [b]):
        if g.area>0: poly(g,"#222222","#222222",0.3)
# doors
for d in data["doors"]:
    x,y=d["at"]; svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
# labels
for i,g in enumerate(cells):
    lab=lab_of.get(i)
    if lab:
        cx,cy=g.centroid.coords[0]
        t=lab["type"][:4]+(str(lab["unit"]) if lab.get("unit") is not None else "P")
        svg.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="11" text-anchor="middle" fill="#000">{t} {g.area:.1f}</text>')
svg.append('</svg>')
open("layout.svg","w").write("\n".join(svg))
print("svg written")
