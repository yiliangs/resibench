import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
from geom import DATA, OUT, CORES, to_st

J=json.load(open('layout.json'))
FACADE=J['facade']
def poly(spec):
    if isinstance(spec,dict): return Polygon(spec['exterior'],spec.get('holes',[]))
    return Polygon(spec)
cores=[(c['type'],poly(c['polygon'])) for c in DATA['cores']]
cu=unary_union([c for _,c in cores])

# wall buffers
wp=[]
for w in J['walls']:
    ls=LineString(w['path'])
    wp.append(ls.buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2))
wu=unary_union(wp)
fb=OUT.difference(OUT.buffer(-FACADE))
free=OUT.difference(fb).difference(wu).difference(cu)
comps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]

# 1. core clearance: wall buffers must not eat core interior
print("== core intrusion (wall area inside core) ==")
for w,buf in zip(J['walls'],wp):
    for typ,core in cores:
        a=buf.intersection(core).area
        if a>0.03:
            print(f"  WARN wall {w['path'][0]}.. th{w['thickness']} intrudes {typ} by {a:.3f} m2")
# walls outside outline
outside=wu.difference(OUT).area
print("wall area outside outline:",round(outside,3))

# 2. labels assignment
cl={}
labprob=[]
for li,lab in enumerate(J['labels']):
    pt=Point(lab['at'])
    if fb.contains(pt) or wu.contains(pt) or cu.contains(pt):
        labprob.append(f"label {li} {lab} inside wall/facade/core")
    found=None
    for i,c in enumerate(comps):
        if c.contains(pt): found=i; break
    if found is None:
        labprob.append(f"label {li} {lab} labels nothing")
    else:
        if found in cl and cl[found]!= (lab['type'],lab.get('unit')):
            labprob.append(f"label {li} duplicate/conflict in comp {found}")
        cl[found]=(lab['type'],lab.get('unit'))
print("== label problems ==", labprob if labprob else "none")
areas={}
unl=[]
for i,c in enumerate(comps):
    if i in cl:
        t,u=cl[i]; areas[(u,t)]=areas.get((u,t),0)+c.area
    elif c.area>0.25:
        unl.append((round(c.area,2),[round(v,2) for v in to_st(c.representative_point().coords[0])]))
print("== net areas ==")
ok=True
for u in range(DATA['units']):
    tot=sum(v for (uu,t),v in areas.items() if uu==u)
    tgt=DATA['programme'][u]['net_area']
    d=tot-tgt
    if abs(d)>4: ok=False
    print(f"unit {u}: {tot:.1f}/{tgt} ({d:+.1f})")
print("public corridor:",round(sum(v for (uu,t),v in areas.items() if uu is None),1))
print("unlabeled (>0.25):",unl)

# 3. room count convention check
for u in range(DATA['units']):
    types=[t for (uu,t),v in areas.items() if uu==u]
    nbed=types.count('bedroom'); nliv=types.count('living'); nkit=types.count('kitchen')
    rooms=nbed+nliv+0.5*nkit
    tgt=DATA['programme'][u]['rooms']
    print(f"unit {u}: beds {nbed} living {nliv} kitchen {nkit} -> {rooms} rooms (target {tgt})")

# 4. doors on walls + sides
def comp_at(pt):
    for i,c in enumerate(comps):
        if c.contains(Point(pt)): return i
    return None
def core_at(pt):
    for typ,core in cores:
        if core.contains(Point(pt)): return typ
    return None
wls=[(LineString(w['path']),w['thickness']) for w in J['walls']]
dprob=[]
for di,dr in enumerate(J['doors']):
    p=dr['at']; pt=Point(p)
    best=None; bd=1e9
    for ls,th in wls:
        dd=ls.distance(pt)
        if dd<bd: bd=dd; best=(ls,th)
    if bd>0.03:
        dprob.append(f"door {di} {p} off wall {bd:.3f}"); continue
    ls,th=best
    proj=ls.project(pt); p0=ls.interpolate(max(0,proj-0.05)); p1=ls.interpolate(min(ls.length,proj+0.05))
    tx,ty=p1.x-p0.x,p1.y-p0.y; ln=math.hypot(tx,ty) or 1; nx,ny=-ty/ln,tx/ln
    off=th/2+0.08
    a=(p[0]+nx*off,p[1]+ny*off); b=(p[0]-nx*off,p[1]-ny*off)
    def side(q):
        ci=comp_at(q)
        if ci is not None: return ('room',)+cl.get(ci,('?','?'))
        ct=core_at(q)
        if ct: return ('core',ct)
        return ('none',)
    sa,sb=side(a),side(b)
    if sa[0]=='none' or sb[0]=='none': dprob.append(f"door {di} {p} empty side {sa} {sb}")
    if sa==sb: dprob.append(f"door {di} {p} same side {sa}")
    if dr['kind']=='entrance':
        unit_side = (sa[0]=='room' and sa[2] is not None) or (sb[0]=='room' and sb[2] is not None)
        pub_side = (sa[0]=='room' and sa[2] is None) or (sb[0]=='room' and sb[2] is None) or (sa[0]=='core' and sa[1]=='staircase') or (sb[0]=='core' and sb[1]=='staircase')
        if not(unit_side and pub_side): dprob.append(f"entrance {di} {p} bad {sa} {sb}")
print("== door problems ==", dprob if dprob else "none")
print("doors:",len(J['doors']),"entrances:",sum(1 for x in J['doors'] if x['kind']=='entrance'))
print("AREA OK" if ok else "AREA OUT OF TOLERANCE")
