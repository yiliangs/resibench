import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from frame import to_local, to_global, u, v, O, data

outline = Polygon(data['outline'])
core = Polygon(data['cores'][0]['polygon'])
FAC = 0.3
facade_band = outline.difference(outline.buffer(-FAC))
interior = outline.buffer(-FAC)

# local outline cleaned for design reference
loc_outline = Polygon([to_local(p) for p in data['outline']])
loc_core = Polygon([to_local(p) for p in data['cores'][0]['polygon']])

def L(poly):
    return Polygon([to_local(p) for p in poly.exterior.coords])

# We design walls in LOCAL coords, then transform to global.
# Represent design as list of walls (local paths, thickness), labels (local pt,type,unit), doors(local pt,width,kind)

def build(walls_local, labels_local, doors_local):
    walls=[]
    for path,t in walls_local:
        walls.append({"path":[to_global(p) for p in path],"thickness":t})
    labels=[]
    for p,typ,un in labels_local:
        g=to_global(p)
        d={"at":g,"type":typ}
        if un is not None: d["unit"]=un
        labels.append(d)
    doors=[]
    for p,w,k in doors_local:
        doors.append({"at":to_global(p),"width":w,"kind":k})
    return {"facade":FAC,"walls":walls,"labels":labels,"doors":doors}

def local_rect(u0,v0,u1,v1):
    return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
