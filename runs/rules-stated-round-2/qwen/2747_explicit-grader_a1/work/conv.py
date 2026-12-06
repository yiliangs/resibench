import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union, polygonize, split
from shapely import make_valid

f=json.load(open('frame.json'))
OUT=Polygon(f['outline'])
CORES=[(c['type'],Polygon(c['polygon'])) for c in f['cores']]
COREU=unary_union([p for t,p in CORES])
TH=f['theta']; DX=f['dx']; DY=f['dy']
FAC=0.2

def to_orig(p):
    a=math.radians(TH); c,s=math.cos(a),math.sin(a)
    x=p[0]-DX; y=p[1]-DY
    return [round(c*x-s*y,2), round(s*x+c*y,2)]

def wall_band(path,t):
    if t<=0: return None
    return LineString(path).buffer(t/2.0, cap_style=3, join_style=2)

def compute(walls, labels, doors, facade=FAC):
    interior=OUT.buffer(-facade)
    bands=[]
    for w in walls:
        b=wall_band(w['path'],w['thickness'])
        if b: bands.append(b)
    wb=unary_union(bands) if bands else Polygon()
    free=interior.difference(wb).difference(COREU)
    free=make_valid(free)
    polys=[]
    if free.geom_type=='Polygon': polys=[free]
    else:
        for g in free.geoms:
            if g.geom_type=='Polygon': polys.append(g)
    # split by zero-thickness walls (open-plan separators)
    for w in walls:
        if w['thickness']>0: continue
        line=LineString(w['path'])
        new=[]
        for p in polys:
            if p.intersects(line):
                try:
                    parts=split(p,line)
                    new.extend([g for g in parts.geoms if g.geom_type=='Polygon'])
                except Exception:
                    new.append(p)
            else:
                new.append(p)
        polys=new
    # assign labels
    res=[]
    for lab in labels:
        pt=Point(lab['at'])
        hit=[p for p in polys if p.covers(pt)]
        if not hit:
            res.append((lab,None,0.0)); continue
        p=max(hit,key=lambda q:q.area)
        res.append((lab,p,p.area))
    used=unary_union([p for _,p,_ in res if p])
    covered=used.area+wb.intersection(interior).area+COREU.intersection(OUT).area
    return res, polys, covered/OUT.area

def unit_net(res):
    d={}
    seen={}
    for lab,p,a in res:
        if p is None: continue
        if lab['type']=='balcony': continue
        u=lab.get('unit')
        if u is None: continue
        key=id(p)
        if key in seen:
            continue
        seen[key]=u
        d[u]=d.get(u,0)+a
    return d
