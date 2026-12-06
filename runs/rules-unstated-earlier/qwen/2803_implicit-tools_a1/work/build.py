import json, math
from shapely.geometry import Polygon, Point, LineString, MultiLineString, box
from shapely.ops import unary_union, transform, polygonize
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores=[]
for c in inp['cores']:
    p=c['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],poly))
th=math.radians(9.4); ct,st=math.cos(th),math.sin(th)
def rot(x,y,z=None): return (x*ct+y*st,-x*st+y*ct)
def inv(u,v,z=None): return (u*ct-v*st,u*st+v*ct)
O=transform(rot,outline)
C=[(t,transform(rot,p)) for t,p in cores]
# envelope of each core (fill internal lattice voids) used as barrier; actual cores unchanged in output
envs=[]
for t,p in C:
    if t=='staircase':
        envs.append(p.convex_hull)
    else:
        envs.append(p.buffer(0.4,join_style=2).buffer(-0.4,join_style=2))
coreU=unary_union(envs)
FAC=0.3
inner=O.buffer(-FAC,join_style=2)

# ---- region clip polygons in (u,v) ----
P0=Polygon([(0,-2),(11.33,-2),(11.33,4),(10,4),(10,10),(0,10)])
P2=Polygon([(0,10),(10,10),(10,18.3),(8.0,18.3),(8.0,25),(0,25)])
P1=Polygon([(8.0,18.3),(8.0,25),(21.5,25),(21.5,14.5),(15.86,14.5),(15.86,18.3)])
P3=Polygon([(11.33,-2),(21.5,-2),(21.5,5.9),(11.33,5.9)])
PC=Polygon([(10,4),(11.33,4),(11.33,18.3),(10,18.3)])
regions={'U0':P0,'U2':P2,'U1':P1,'U3':P3,'COR':PC}
reg={k:(v.intersection(inner).difference(coreU)) for k,v in regions.items()}
for k,v in reg.items():
    print(k,'gross',round(v.area,2))

# ---- demising walls: shared boundaries between regions ----
def boundary_lines(g):
    b=g.boundary
    segs=[]
    parts=b.geoms if b.geom_type=='MultiLineString' else [b]
    for p in parts:
        cs=list(p.coords)
        for i in range(len(cs)-1):
            segs.append(LineString([cs[i],cs[i+1]]))
    return segs
keys=list(regions)
walls_uv=[]  # (LineString, thickness)
for i in range(len(keys)):
    for j in range(i+1,len(keys)):
        a,b=regions[keys[i]],regions[keys[j]]
        inter=a.boundary.intersection(b.boundary)
        if inter.is_empty: continue
        ls=inter.geoms if inter.geom_type in ('MultiLineString','GeometryCollection') else [inter]
        for g in ls:
            if g.geom_type=='LineString' and g.length>0.05:
                walls_uv.append((g,0.15))
# unit-core demising walls (use clipped region boundary which contains core edges)
for k in ['U0','U1','U2','U3']:
    inter=reg[k].boundary.intersection(coreU.boundary)
    if inter.is_empty: continue
    ls=inter.geoms if inter.geom_type in ('MultiLineString','GeometryCollection') else [inter]
    for g in ls:
        if g.geom_type=='LineString' and g.length>0.05:
            walls_uv.append((g,0.12))
walls_uv.append((LineString([(11.33,17.3),(11.33,18.5)]),0.15))
print('demising wall count',len(walls_uv),'total len',round(sum(w.length for w,_ in walls_uv),2))
coreObst=coreU

# ---- internal partitions (u,v) ----
internal=[]
def W(pts,t=0.1): internal.append((LineString(pts),t))
# corridor right wall (seal; egress door into stair)
W([(11.33,4.0),(11.33,18.3)],0.15)
# U0: south block u4.2..11.33 v<4 ; strip u5.35..10 v4..10
W([(8.0,-2),(8.0,4)])
W([(8.0,1.6),(11.33,1.6)])
W([(4.0,6.4),(10,6.4)])
W([(7.6,4),(7.6,6.4)])
W([(4.0,4.0),(8.0,4.0)])
# U2: strip u5.35..10 v10..18.3 ; nub u4.2..7.5 v18.3..24
W([(4.0,14.2),(10,14.2)])
W([(7.4,14.2),(7.4,18.3)])
W([(7.4,16.5),(10,16.5)])
W([(4.0,18.3),(8.0,18.3)])
# U1: north u8..21.35 v18.3..24 ; pocket u15.86..20.2 v14.5..18.3
W([(12.0,18.3),(12.0,25)])
W([(12.0,21.0),(21.5,21.0)])
W([(16.5,21.0),(16.5,25)])
W([(8.0,20.5),(12.0,20.5)])
W([(10.0,18.3),(10.0,20.5)])
W([(15.86,17.34),(21.5,17.34)])
W([(15.86,17.34),(15.86,18.3)])
W([(15.86,14.5),(15.86,17.34),(20.2,17.34)],0)
# U3: u11.33..21.35 v<5.9
W([(11.33,5.9),(21.5,5.9)],0.15)
W([(16.0,-2),(16.0,5.9)])
W([(16.0,2.6),(21.5,2.6)])
W([(18.8,2.6),(18.8,5.9)])
W([(11.33,2.2),(16.0,2.2)])

allw=walls_uv+internal
# clip walls to interior so none extend outside the outline
def clip(l):
    g=l.intersection(inner)
    out=[]
    parts=g.geoms if g.geom_type in ('MultiLineString','GeometryCollection') else [g]
    for p in parts:
        if p.geom_type=='LineString' and p.length>0.02: out.append(p)
    return out
allw=[(p,t) for l,t in allw for p in clip(l)]
# transform to xy
def to_xy(ls): return transform(inv,ls)
walls_xy=[(to_xy(l),t) for l,t in allw]

# ---- free space model ----
facade_band=O.difference(inner)
free=inner.difference(unary_union([l.buffer(t/2,cap_style=2,join_style=2) for l,t in allw]+[coreObst]))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
comps=[c for c in comps if c.area>0.3]
comps.sort(key=lambda c:-c.area)
print('--- rooms (xy centroid, area) ---')
for c in comps:
    cen=c.representative_point()
    u,v=rot(cen.x,cen.y)
    print(f'  area={c.area:6.2f}  uv=({u:5.2f},{v:5.2f})  xy=({cen.x:5.2f},{cen.y:5.2f})')
print('total free',round(free.area,2),'nrooms',len(comps))
json.dump({'walls_uv':[[list(l.coords),t] for l,t in allw]},open('/home/agent/work/walls_uv.json','w'))
