def extend(path,m=0.25):
    p=list(path)
    def ext(a,b):
        dx,dy=a[0]-b[0],a[1]-b[1]; L=math.hypot(dx,dy)
        return (a[0]+dx/L*m, a[1]+dy/L*m)
    p[0]=ext(p[0],p[1]); p[-1]=ext(p[-1],p[-2])
    return p

def build():
    facade=OL.difference(OL.buffer(-F))
    bands=[]; splits=[]
    for path,t in WALLS:
        pp=extend(path)
        ls=LineString(pp)
        if t>0: bands.append(ls.buffer(t/2,cap_style=2,join_style=2))
        else: splits.append(ls)
    solid=unary_union([facade]+bands+CORES)
    free=OL.difference(solid)
    from shapely.ops import split as ssplit
    faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
    for zl in splits:
        nf=[]
        for g in faces:
            if g.intersects(zl):
                try:
                    parts=ssplit(g,zl)
                    nf.extend([p for p in parts.geoms if p.area>0.02])
                except Exception:
                    nf.append(g)
            else: nf.append(g)
        faces=nf
    return faces,solid

def assign(faces):
    res=[]
    for g in faces:
        hit=None
        for (u,v,typ,unit) in LABELS:
            if g.contains(Point(u,v)):
                hit=(typ,unit); break
        res.append((g,hit))
    return res

if __name__=='__main__':
    faces,solid=build()
    res=assign(faces)
    from collections import defaultdict
    net=defaultdict(float); rooms=defaultdict(list)
    unused=0
    for g,hit in res:
        if hit is None:
            unused+=g.area
            print('UNUSED',round(g.area,2),tuple(round(b,2) for b in g.bounds))
        else:
            typ,unit=hit
            if unit is not None and typ!='balcony': net[unit]+=g.area
            rooms[unit].append((typ,round(g.area,2)))
    for u in sorted(net): print('unit',u,'net',round(net[u],2),rooms[u])
    print('unused',round(unused,2))
    cov=unary_union([g for g,_ in res]+[solid]).intersection(OL).area
    print('coverage',round(cov/OL.area*100,2))
