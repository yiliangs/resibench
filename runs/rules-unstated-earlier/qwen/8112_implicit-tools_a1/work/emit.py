import json
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from geom import to_xy, DATA
from build import build, TARGETS

p=json.load(open('/home/agent/work/params.json'))
walls_st,labels_st,doors_st=build(p)
OUT_st=Polygon([__import__('geom').to_st(q) for q in DATA['outline']])

def clip(path):
    ls=LineString(path).intersection(OUT_st)
    if ls.geom_type=='LineString': return list(ls.coords)
    if ls.geom_type=='MultiLineString':
        return list(max(ls.geoms,key=lambda g:g.length).coords)
    return path

def r2(pt):
    x,y=to_xy(pt); return [round(x,2),round(y,2)]

walls=[]
for path,th in walls_st:
    cp=clip(path)
    walls.append({"path":[r2(q) for q in cp],"thickness":th})
labels=[]
for pt,ty,u in labels_st:
    d={"at":r2(pt),"type":ty}
    if u is not None: d["unit"]=u
    labels.append(d)
doors=[]
for pt,w,kind,orient in doors_st:
    doors.append({"at":r2(pt),"width":w,"kind":kind})

out={"facade":0.30,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'),separators=(',',':'))
print("wrote layout.json:",len(walls),"walls",len(labels),"labels",len(doors),"doors")

# ---- re-simulate the ROUNDED xy output ----
OUT=Polygon(DATA['outline'])
CORES=[Polygon(c['polygon']) for c in DATA['cores']]
CORE_U=unary_union(CORES)
facade=out['facade']
interior=OUT.buffer(-facade,join_style=2)
bands=[LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in walls]
band=unary_union(bands).intersection(OUT)
free=interior.difference(band).difference(CORE_U)
polys=[]
def collect(g):
    if g.geom_type=='Polygon': polys.append(g)
    elif g.geom_type=='MultiPolygon':
        for gg in g.geoms: polys.append(gg)
collect(free)
sums={u:0.0 for u in TARGETS}; missing=[]
for lab in labels:
    pt=Point(lab['at']); hit=None
    for poly in polys:
        if poly.contains(pt): hit=poly;break
    if hit is None: missing.append(lab); continue
    if 'unit' in lab: sums[lab['unit']]+=hit.area
print("\nROUNDED XY RE-SIMULATION:")
for u in sorted(TARGETS):
    print(f"  unit{u}: {sums[u]:6.2f}  target {TARGETS[u]}  diff {sums[u]-TARGETS[u]:+.2f}")
print("  missing labels:",missing)
un=[]
labpts=[Point(l['at']) for l in labels]
for poly in polys:
    if poly.area>0.05 and not any(poly.contains(lp) for lp in labpts):
        un.append(round(poly.area,2))
print("  unused areas:",sorted(un,reverse=True))
print("  total net:",round(sum(sums.values()),2))
