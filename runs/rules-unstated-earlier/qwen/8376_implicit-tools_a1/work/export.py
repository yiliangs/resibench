import json
import numpy as np
from shapely.geometry import LineString, Point, Polygon
import design as D

def clip_path(pts):
    ls = LineString([D.xy(*p) for p in pts])
    inter = ls.intersection(D.OUT)
    segs = []
    if inter.geom_type == 'LineString':
        segs = [inter]
    elif inter.geom_type == 'MultiLineString':
        segs = list(inter.geoms)
    elif inter.geom_type == 'GeometryCollection':
        segs = [g for g in inter.geoms if g.geom_type=='LineString']
    if not segs:
        return [[round(x,2),round(y,2)] for x,y in [D.xy(*p) for p in pts]]
    # choose longest segment
    seg = max(segs, key=lambda g:g.length)
    coords = list(seg.coords)
    # pull endpoints that lie on outline boundary inward by 0.12
    def pull(pt, toward):
        p = np.array(pt); t = np.array(toward)
        if D.OUT.boundary.distance(Point(p)) < 0.06:
            d = t-p; n = np.linalg.norm(d)
            if n>0: p = p + d/n*0.12
        return [round(float(p[0]),2), round(float(p[1]),2)]
    out = []
    out.append(pull(coords[0], coords[1]))
    for c in coords[1:-1]:
        out.append([round(c[0],2), round(c[1],2)])
    out.append(pull(coords[-1], coords[-2]))
    # dedupe consecutive
    res=[out[0]]
    for c in out[1:]:
        if c!=res[-1]: res.append(c)
    return res

walls=[]
for pts,th in D.walls:
    cp = clip_path(pts)
    if len(cp)>=2:
        walls.append({"path":cp,"thickness":round(th,2)})
labels=[]
for (s,t),typ,unit in D.labels:
    x,y = D.xy(s,t)
    lab={"at":[round(x,2),round(y,2)],"type":typ}
    if unit is not None: lab["unit"]=unit
    labels.append(lab)
doors=[]
for (s,t),w,kind in D.doors:
    x,y=D.xy(s,t)
    doors.append({"at":[round(x,2),round(y,2)],"width":round(w,2),"kind":kind})

obj={"facade":D.FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(obj, open('/home/agent/work/layout.json','w'))
print("wrote layout.json:", len(walls),"walls",len(labels),"labels",len(doors),"doors")
