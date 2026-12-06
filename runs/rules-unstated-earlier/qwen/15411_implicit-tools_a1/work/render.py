import json
from layout_build import OUT, CORES, band
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, polygonize

layout=json.load(open('layout.json'))
fac=layout['facade']
usable=OUT.buffer(-fac,join_style=2,cap_style=3)
bands=[band(w['path'],w['thickness']) for w in layout['walls']]
S=22; OX=1; OY=1
W=int(42*S+2*OX); H=int(28*S+2*OY)
def X(x): return OX+x*S
def Y(y): return H-OY-y*S
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:#fff">']
def poly(g,fill,stroke="#333",sw=0.5,op=1):
    pts=" ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in g.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(OUT,"#eee")
poly(usable,"#fff")
for c in CORES: poly(c,"#bbb")
for b in bands:
    if b.geom_type=='Polygon': poly(b,"#444",sw=0)
    else:
        for g in b.geoms: poly(g,"#444",sw=0)
# labels
col={'living':'#cfe8cf','bedroom':'#cfe0f0','kitchen':'#f5e0c0','bathroom':'#e0d0f0','corridor':'#f0f0c0','storeroom':'#ddd','dining':'#d0f0e0'}
for L in layout['labels']:
    x,y=L['at']; svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2" fill="red"/>')
    svg.append(f'<text x="{X(x)+3:.1f}" y="{Y(y)-3:.1f}" font-size="7" font-family="sans-serif">{L["type"][:4]}{L.get("unit","")}</text>')
for d in layout['doors']:
    x,y=d['at']; svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2.5" fill="none" stroke="{"#d00" if d["kind"]=="entrance" else "#06c"}" stroke-width="1.2"/>')
svg.append('</svg>')
open('layout.svg','w').write("\n".join(svg))
print("svg written")

# door audit
faces=[f for f in polygonize(unary_union([usable.boundary]+[c.boundary for c in CORES]+[b.boundary for b in bands])) if f.area>1e-6]
def face_of(pt):
    for f in faces:
        if f.contains(pt): return f
    return None
def flab(f):
    if f is None: return None
    rp=f.representative_point()
    if not usable.contains(rp) or any(c.contains(rp) for c in CORES) or any(b.contains(rp) for b in bands): return "WALL"
    for L in layout['labels']:
        if f.contains(Point(L['at'])): return (L['type'],L.get('unit'))
    return "UNUSED"
import math
print("=== DOOR AUDIT ===")
for d in layout['doors']:
    p=Point(d['at']); best=None
    for w in layout['walls']:
        if LineString(w['path']).distance(p)<0.06: best=w; break
    if best is None: print("  NOT ON WALL",d); continue
    ls=LineString(best['path']); pr=ls.project(p); pt=ls.interpolate(pr)
    p2=ls.interpolate(min(pr+0.05,ls.length)); p1=ls.interpolate(max(pr-0.05,0))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    off=best['thickness']/2+0.12
    a=flab(face_of(Point(pt.x+nx*off,pt.y+ny*off))); b=flab(face_of(Point(pt.x-nx*off,pt.y-ny*off)))
    flag=""
    if d['kind']=='entrance':
        ok = (isinstance(a,tuple) and a[1] is None) or (isinstance(b,tuple) and b[1] is None) or a=="WALL" or b=="WALL"
        if not ok: flag="  <-- ENTRANCE not to public?"
    print(f"  {d['kind']:8s} {d['at']} w{d['width']} :: {a} | {b}{flag}")
