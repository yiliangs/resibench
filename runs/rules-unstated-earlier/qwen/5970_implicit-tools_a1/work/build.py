import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union, split, transform
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
PLATE = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
FACADE = 0.3
ANG = math.radians(10.0)
U = (math.cos(ANG), math.sin(ANG)); V = (-math.sin(ANG), math.cos(ANG))
def loc(p): return (p[0]*U[0]+p[1]*U[1], p[0]*V[0]+p[1]*V[1])
def glob(p): return (p[0]*U[0]+p[1]*V[0], p[0]*U[1]+p[1]*V[1])
def L2G_shape(g): return transform(lambda x,y: glob((x,y)), g)

INTERIOR = PLATE.buffer(-FACADE, join_style=2)

# layout defined in local coords: walls list of (path, thickness)
def build(walls_local, labels_local, doors_local):
    walls=[]; labels=[]; doors=[]
    for path,th in walls_local:
        line = LineString([glob(p) for p in path])
        if th>0:
            clipped = line.intersection(PLATE)
            geoms = list(clipped.geoms) if clipped.geom_type=='MultiLineString' else ([clipped] if clipped.geom_type=='LineString' else [])
            for g in geoms:
                if g.length<0.02: continue
                gp=list(g.coords)
                walls.append({"path":[[round(x,2),round(y,2)] for x,y in gp],"thickness":th})
        else:
            line=LineString([glob(p) for p in path])
            clipped=line.intersection(PLATE)
            geoms=list(clipped.geoms) if clipped.geom_type=='MultiLineString' else ([clipped] if clipped.geom_type=='LineString' else [])
            for g in geoms:
                if g.length<0.02: continue
                walls.append({"path":[[round(x,2),round(y,2)] for x,y in g.coords],"thickness":0})
    for at,typ,unit in labels_local:
        g=glob(at); d={"at":[round(g[0],2),round(g[1],2)],"type":typ}
        if unit is not None: d["unit"]=unit
        labels.append(d)
    for at,w,kind in doors_local:
        g=glob(at); doors.append({"at":[round(g[0],2),round(g[1],2)],"width":w,"kind":kind})
    return {"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}

def regions(layout):
    plate=PLATE
    interior=plate.buffer(-layout['facade'], join_style=2)
    bands=[]
    zero=[]
    for w in layout['walls']:
        line=LineString(w['path'])
        if w['thickness']>0:
            bands.append(line.buffer(w['thickness']/2.0, cap_style=2, join_style=2))
        else:
            zero.append(line)
    solid=unary_union(bands+[c for c in CORES])
    free=interior.difference(solid)
    # split by zero-thickness walls
    for z in zero:
        # extend zero line slightly to ensure split
        free=free.difference(z.buffer(1e-6, cap_style=2))
    polys=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    return polys

def build_auto(walls_local, seeds, doors_local):
    layout=build(walls_local, [], doors_local)
    polys=regions(layout)
    labels=[]; used={}
    for (s,t),typ,u in seeds:
        p=Point(glob((s,t)))
        hits=[i for i,pol in enumerate(polys) if pol.covers(p)]
        if len(hits)!=1:
            print('SEED BAD',(s,t),typ,u,'hits',len(hits)); continue
        i=hits[0]
        if i in used:
            print('SEED DUP region',i,typ,u,'prev',used[i]); 
        used[i]=(typ,u)
        rp=polys[i].representative_point()
        d={"at":[round(rp.x,2),round(rp.y,2)],"type":typ}
        if u is not None: d["unit"]=u
        labels.append(d)
    layout['labels']=labels
    return layout

def door_graph(layout):
    polys=regions(layout)
    import numpy as np
    n=len(polys); adj={i:set() for i in range(n)}
    for d in layout['doors']:
        p=Point(d['at'])
        # find wall direction: nearest wall segment
        best=None;bd=1e9
        for w in layout['walls']:
            ls=LineString(w['path'])
            dd=ls.distance(p)
            if dd<bd: bd=dd;best=w
        if best is None or bd>0.3: 
            print('DOOR not on wall',d['at'],round(bd,2)); continue
        ls=LineString(best['path'])
        # tangent at projection
        pr=ls.interpolate(ls.project(p))
        eps=0.05
        p2=ls.interpolate(min(ls.length,ls.project(p)+eps))
        p0=ls.interpolate(max(0,ls.project(p)-eps))
        tx,ty=p2.x-p0.x,p2.y-p0.y
        L=math.hypot(tx,ty) or 1; tx,ty=tx/L,ty/L
        nx,ny=-ty,tx
        off=0.25
        a=Point(d['at'][0]+nx*off,d['at'][1]+ny*off)
        bpoint=Point(d['at'][0]-nx*off,d['at'][1]-ny*off)
        ia=[i for i,pol in enumerate(polys) if pol.covers(a)]
        ib=[i for i,pol in enumerate(polys) if pol.covers(bpoint)]
        if ia and ib:
            adj[ia[0]].add(ib[0]); adj[ib[0]].add(ia[0])
        else:
            print('DOOR sides missing',d['at'],len(ia),len(ib))
    return polys,adj

def check(layout, verbose=True):
    polys=regions(layout)
    # assign labels
    assign={}
    for lab in layout['labels']:
        p=Point(lab['at'])
        hits=[i for i,pol in enumerate(polys) if pol.covers(p)]
        if len(hits)!=1:
            if verbose: print('LABEL BAD', lab, 'hits',len(hits))
            continue
        assign[hits[0]]=lab
    unit_area={}; unit_rooms={}
    report=[]
    for i,pol in enumerate(polys):
        lab=assign.get(i)
        if lab is None:
            report.append(('UNUSED', round(pol.area,2), pol.centroid.x, pol.centroid.y))
            continue
        u=lab.get('unit'); t=lab['type']
        report.append((t,u,round(pol.area,2)))
        if u is not None:
            unit_area[u]=unit_area.get(u,0)+pol.area
            unit_rooms.setdefault(u,[]).append(t)
    if verbose:
        for r in sorted(report, key=lambda r:(str(r[1]),r[0])): print(r)
        print('--- unit nets ---')
        for pr in inp['programme']:
            u=pr['unit_index']; got=unit_area.get(u,0)
            print('unit',u,'rooms',pr['rooms'],'target',pr['net_area'],'got',round(got,2),'diff%',round(100*(got-pr['net_area'])/pr['net_area'],1), unit_rooms.get(u))
        print('unused total', round(sum(r[1] for r in report if r[0]=='UNUSED'),2))
    return polys, assign, unit_area, unit_rooms

if __name__=='__main__':
    pass
