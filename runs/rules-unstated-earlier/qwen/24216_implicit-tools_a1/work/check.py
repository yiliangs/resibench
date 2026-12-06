import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(DATA['outline'])
def core_poly(c):
    p=c['polygon']
    return Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
core_solid = unary_union([core_poly(c) for c in DATA['cores']])
F = OUT['facade']
facade_band = outline.difference(outline.buffer(-F))

bands=[facade_band]; zl=[]; wls=[]
for w in OUT['walls']:
    ls=LineString(w['path']); wls.append((ls,w['thickness']))
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=3,join_style=2))
    else: zl.append(ls)
solid0 = unary_union(bands+[core_solid]).intersection(outline)
free0 = outline.difference(solid0)
regs=[p for p in polygonize(unary_union([free0.boundary]+zl)) if free0.contains(p.representative_point())]

labreg=[]
for l in OUT['labels']:
    hit=[p for p in regs if p.contains(Point(l['at']))]
    if len(hit)!=1: print("LABEL PROBLEM:",l,len(hit)); continue
    labreg.append((l,hit[0]))

def reg_of(pt):
    for i,p in enumerate(regs):
        if p.contains(Point(pt)) or p.distance(Point(pt))<1e-9: return i
    return None

# door graph
edges=[]
for d in OUT['doors']:
    p=Point(d['at']); best=None
    for ls,t in wls:
        if t<=0: continue
        if ls.distance(p) <= t/2+0.02:
            cs=list(ls.coords)
            for a,b in zip(cs,cs[1:]):
                if LineString([a,b]).distance(p)<0.06:
                    ang=math.atan2(b[1]-a[1],b[0]-a[0]); best=(t,ang); break
        if best: break
    if best is None:
        print("DOOR NOT ON WALL:", d); continue
    t,ang=best
    nx,ny=-math.sin(ang),math.cos(ang)
    off=t/2+0.08
    r1=reg_of((d['at'][0]+nx*off, d['at'][1]+ny*off))
    r2=reg_of((d['at'][0]-nx*off, d['at'][1]-ny*off))
    if r1 is None or r2 is None:
        # one side may be core
        side1 = 'core' if r1 is None and core_solid.distance(Point((d['at'][0]+nx*off,d['at'][1]+ny*off)))<0.3 else r1
        side2 = 'core' if r2 is None and core_solid.distance(Point((d['at'][0]-nx*off,d['at'][1]-ny*off)))<0.3 else r2
        print("DOOR SIDE MISSING:", d, side1, side2)
        if side1=='core' or side2=='core':
            edges.append((r1 if r1 is not None else 'core', r2 if r2 is not None else 'core', d))
        continue
    edges.append((r1,r2,d))

# zero-line adjacency (open plan)
for i in range(len(regs)):
    for j in range(i+1,len(regs)):
        if regs[i].touches(regs[j]):
            sh=regs[i].boundary.intersection(regs[j].boundary)
            if sh.length>0.05 and any(z.distance(sh)<0.02 for z in zl):
                edges.append((i,j,None))

adj={}
for a,b,d in edges:
    adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)

def lab_of(i):
    for l,p in labreg:
        if p.equals(regs[i]): return l
    return None

targets={p['unit_index']:p['net_area'] for p in DATA['programme']}
rooms={p['unit_index']:p['rooms'] for p in DATA['programme']}
print("== units ==")
allok=True
for u in sorted(targets):
    ls=[(l,p) for l,p in labreg if l.get('unit')==u]
    types=[l['type'] for l,_ in ls]
    net=sum(p.area for _,p in ls)
    nb=types.count('bedroom'); nl=types.count('living'); nk=types.count('kitchen')
    expect_b=int(round(rooms[u]-1.5))
    ok=(nl==1 and nk==1 and nb==expect_b)
    # connectivity within unit via doors
    idxs=[i for i,p in enumerate(regs) if any(p.equals(q) for _,q in ls)]
    start=idxs[0]
    seen={start}; stack=[start]
    while stack:
        c=stack.pop()
        for n in adj.get(c,[]):
            if n in idxs and n not in seen: seen.add(n); stack.append(n)
    conn = len(seen)==len(idxs)
    # entrance edge to public corridor
    pubidx=[i for i,p in enumerate(regs) if any(p.equals(q) for l,q in labreg if l.get('unit') is None)]
    ent=[(a,b,d) for a,b,d in edges if d and d['kind']=='entrance' and ((a in idxs and b in pubidx) or (b in idxs and a in pubidx))]
    print(f"unit {u}: net {net:.2f}/{targets[u]} ({net-targets[u]:+.2f}) bed{nb} liv{nl} kit{nk} rooms{'OK' if ok else 'FAIL'} conn{'OK' if conn else 'FAIL'} entrance{len(ent)}")
    if not(ok and conn and len(ent)==1): allok=False
    for l,p in ls:
        if l['type'] in ('living','bedroom'):
            fac=p.distance(facade_band)<0.05
            if not fac: allok=False
            print(f"   {l['type']:9s} {p.area:6.2f} facade={'Y' if fac else 'NO WINDOW!'}")
        else:
            print(f"   {l['type']:9s} {p.area:6.2f}")
# stair connection
pubidx=[i for i,p in enumerate(regs) if any(p.equals(q) for l,q in labreg if l.get('unit') is None)]
stair=[(a,b,d) for a,b,d in edges if d and 'core' in (a,b) and (a in pubidx or b in pubidx)]
print("stair doors from public corridor:", len(stair))
print("public corridor area:", round(sum(p.area for l,p in labreg if l.get('unit') is None),2))
print("unlabeled:", [(round(p.area,2),[round(v,2) for v in p.bounds]) for p in regs if not any(p.equals(q) for _,q in labreg)])
print("ALL OK" if allok and stair else "ISSUES FOUND")

# SVG
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 30 31" width="900" height="930">',
     '<g transform="scale(1,-1) translate(0,-29.6)">',
     f'<polygon points="{" ".join(f"{x},{y}" for x,y in outline.exterior.coords)}" fill="#f5f0e8" stroke="black" stroke-width="0.08"/>']
for b in bands[1:]:
    gs=[b] if b.geom_type=='Polygon' else list(b.geoms)
    for g in gs:
        svg.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in g.exterior.coords)}" fill="#444"/>')
gs=[core_solid] if core_solid.geom_type=='Polygon' else list(core_solid.geoms)
for g in gs:
    svg.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in g.exterior.coords)}" fill="#999"/>')
cols={'living':'#ffe9b0','bedroom':'#cfe3ff','kitchen':'#d8f0d0','bathroom':'#e4d4f0','corridor':'#eeeeee','storeroom':'#f0e0d0'}
for l,p in labreg:
    col='#bbbbbb' if l.get('unit') is None else cols.get(l['type'],'#fff')
    svg.append(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in p.exterior.coords)}" fill="{col}" fill-opacity="0.7" stroke="#888" stroke-width="0.03"/>')
for d in OUT['doors']:
    svg.append(f'<circle cx="{d["at"][0]}" cy="{d["at"][1]}" r="0.12" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
for l in OUT['labels']:
    svg.append(f'<text x="{l["at"][0]}" y="{l["at"][1]}" font-size="0.42" text-anchor="middle" transform="scale(1,-1) translate(0,{-2*l["at"][1]})">{l["type"][:4]}{l.get("unit","")}</text>')
svg.append('</g></svg>')
open('/home/agent/work/render.svg','w').write('\n'.join(svg))
print("render.svg written")
