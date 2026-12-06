import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
from geom import INP, OUT, to_local, to_global, poly_local

FACADE = 0.3
OUTL = poly_local(INP['outline'])
W=[];L=[];D=[]
def wall(pts,t): W.append(([(float(x),float(y)) for x,y in pts],t))
def label(p,typ,unit=None): L.append(((float(p[0]),float(p[1])),typ,unit))
def door(p,w,kind): D.append(((float(p[0]),float(p[1])),w,kind))
def ring(u0,v0,u1,v1,t):
    a=t/2
    wall([(u0-a,v0-a),(u1+a,v0-a),(u1+a,v1+a),(u0-a,v1+a),(u0-a,v0-a)],t)

# core enclosures: rectangular ring abutting each core bbox
for c in INP['cores']:
    b=poly_local(c['polygon']).bounds
    ring(b[0],b[1],b[2],b[3],0.15)

# demising walls
wall([(9.36,0),(9.36,12.6)],0.2)     # unit1 | zoneA
wall([(13.85,0),(13.85,9.6)],0.2)    # zoneA | unit0
wall([(21.75,0),(21.75,9.6)],0.2)    # unit0 | unit2
wall([(27.45,0),(27.45,9.6)],0.2)    # unit2 | zoneB
wall([(31.95,1.7),(31.95,9.6)],0.2)  # zoneB | unit3 (bottom corridor passes below)
wall([(38.80,1.7),(38.80,9.6)],0.2)  # unit3 | unit5
wall([(45.55,1.7),(45.55,9.6)],0.2)  # unit5 | zoneC
wall([(50.05,0),(50.05,12.8)],0.2)   # zoneC | unit4
wall([(31.95,1.7),(45.55,1.7)],0.15) # S2 bottom corridor top edge

# ===== UNIT 1 (3.5rm,97) u[~0.3,8.90] =====
wall([(5.0,0),(5.0,12.6)],0.1)
wall([(0,5.2),(5.0,5.2)],0.1)
wall([(0,9.0),(5.0,9.0)],0.1)
wall([(5.0,3.6),(9.36,3.6)],0.0)     # kitchen open to hall
wall([(5.0,5.2),(9.36,5.2)],0.1)
wall([(7.0,5.2),(7.0,7.6)],0.1)
wall([(5.0,7.6),(9.36,7.6)],0.1)
label((2.6,2.8),'living',1)
label((2.6,7.0),'bedroom',1)
label((2.6,10.6),'bedroom',1)
label((7.0,2.0),'kitchen',1)
label((7.0,4.4),'corridor',1)
label((6.0,6.4),'bathroom',1)
label((8.0,6.4),'storeroom',1)
label((7.0,8.8),'dining',1)
label((11.5,8.6),'storeroom',1)   # strip above stair A
door((9.36,4.4),1.0,'entrance')
door((5.0,2.8),0.9,'room')
door((5.0,8.2),0.9,'room')   # bedroom1 | dining
door((5.0,4.4),0.9,'room')
door((6.0,5.2),0.8,'room')
door((8.0,5.2),0.8,'room')
door((2.6,5.2),0.9,'room')
door((2.6,9.0),0.9,'room')
door((8.0,7.6),0.8,'room')   # dining | storeroom
door((9.36,8.6),0.8,'room')  # dining | strip storeroom

# ===== UNIT 0 (2.5rm,64) u[13.95,21.45] =====
wall([(17.6,0),(17.6,9.6)],0.1)
wall([(13.85,4.6),(17.6,4.6)],0.1)
wall([(17.6,3.4),(21.75,3.4)],0.1)
wall([(17.6,5.6),(21.75,5.6)],0.1)
wall([(19.6,5.6),(19.6,9.6)],0.1)
label((15.7,2.4),'living',0)
label((15.7,6.6),'bedroom',0)
label((19.5,1.9),'kitchen',0)
label((19.5,4.5),'corridor',0)
label((18.5,7.0),'bathroom',0)
label((20.5,7.0),'storeroom',0)
door((13.85,2.5),1.0,'entrance')
door((17.6,2.4),0.9,'room')
door((17.6,4.5),0.9,'room')
door((17.6,7.0),0.9,'room')
door((15.7,4.6),0.9,'room')
door((19.5,3.4),0.8,'room')
door((18.5,5.6),0.8,'room')
door((20.5,5.6),0.8,'room')

# ===== UNIT 2 (1.5rm,47) u[21.65,27.35] =====
wall([(21.75,4.8),(27.45,4.8)],0.1)
wall([(24.6,4.8),(24.6,9.6)],0.1)
wall([(21.75,3.0),(27.45,3.0)],0.0)   # kitchen open to living
label((24.5,1.6),'living',2)
label((24.5,3.9),'kitchen',2)
label((23.0,6.6),'bathroom',2)
label((26.0,6.6),'corridor',2)
door((27.45,2.5),1.0,'entrance')
door((26.0,4.8),0.9,'room')
door((23.0,4.8),0.8,'room')
door((24.6,6.6),0.8,'room')

# ===== UNIT 3 (1.5rm,47) u[32.05,38.55] v[1.55,9.2] living top =====
wall([(31.95,3.2),(38.80,3.2)],0.1)
wall([(31.95,5.0),(35.3,5.0)],0.1)   # bath | living
wall([(35.3,5.0),(38.80,5.0)],0.0)   # kitchen open to living
wall([(35.3,3.2),(35.3,5.0)],0.1)
label((35.3,7.0),'living',3)
label((36.9,4.1),'kitchen',3)
label((33.6,4.1),'bathroom',3)
label((35.3,2.45),'corridor',3)
door((36.9,1.7),1.0,'entrance')
door((36.9,3.2),0.9,'room')
door((33.6,3.2),0.8,'room')
door((35.3,4.1),0.8,'room')

# ===== UNIT 5 (1.5rm,47) u[38.75,45.45] living top =====
wall([(38.80,3.2),(45.55,3.2)],0.1)
wall([(38.80,5.0),(42.0,5.0)],0.1)
wall([(42.0,5.0),(45.55,5.0)],0.0)
wall([(42.0,3.2),(42.0,5.0)],0.1)
label((42.1,7.0),'living',5)
label((43.7,4.1),'kitchen',5)
label((40.3,4.1),'bathroom',5)
label((42.1,2.45),'corridor',5)
door((43.7,1.7),1.0,'entrance')
door((43.7,3.2),0.9,'room')
door((40.3,3.2),0.8,'room')
door((42.0,4.1),0.8,'room')

# ===== UNIT 4 (3.5rm,97) u[50.45,~59.0] =====
wall([(54.3,0),(54.3,12.8)],0.1)
wall([(54.3,5.2),(59.5,5.2)],0.1)
wall([(54.3,9.0),(59.5,9.0)],0.1)
wall([(50.05,3.6),(54.3,3.6)],0.0)
wall([(50.05,5.2),(54.3,5.2)],0.1)
wall([(52.2,5.2),(52.2,7.6)],0.1)
wall([(50.05,7.6),(54.3,7.6)],0.1)
label((56.6,2.8),'living',4)
label((56.6,7.0),'bedroom',4)
label((56.6,10.6),'bedroom',4)
label((52.2,2.0),'kitchen',4)
label((52.2,4.4),'corridor',4)
label((51.2,6.4),'bathroom',4)
label((53.2,6.4),'storeroom',4)
label((52.2,8.8),'dining',4)
label((47.8,8.6),'storeroom',4)   # strip above stair C
door((50.05,4.4),1.0,'entrance')
door((54.3,2.8),0.9,'room')
door((54.3,7.0),0.9,'room')
door((54.3,4.4),0.9,'room')
door((51.2,5.2),0.8,'room')
door((53.2,5.2),0.8,'room')
door((56.6,5.2),0.9,'room')
door((56.6,9.0),0.9,'room')
door((53.2,7.6),0.8,'room')   # dining | storeroom
door((50.05,8.6),0.8,'room')  # dining | strip storeroom

# public corridors
label((11.5,2.0),'corridor')     # zone A lobby
label((33.0,0.85),'corridor')    # zoneB + S2 bottom + zoneC (one face)

# core doors (stair + elevator) from corridor
door((12.4,4.565),0.9,'room')
door((10.2,6.255),0.9,'room')
door((28.8,4.675),0.9,'room')
door((30.8,6.365),0.9,'room')
door((47.0,4.715),0.9,'room')
door((49.0,6.415),0.9,'room')

# clip every wall to outline (local) so endpoints sit on facade boundary
def clip(path):
    ls=LineString(path)
    inter=ls.intersection(OUTL)
    segs=[]
    if inter.is_empty: return []
    if inter.geom_type=='LineString': segs=[list(inter.coords)]
    elif inter.geom_type=='MultiLineString': segs=[list(g.coords) for g in inter.geoms]
    else: return [path]
    return segs

Wc=[]
for path,t in W:
    if t==0:
        # zero walls: clip too
        for s in clip(path): Wc.append((s,t))
    else:
        cs=clip(path)
        if not cs: Wc.append((path,t))
        for s in cs: Wc.append((s,t))

def r2(p): return [round(float(p[0]),2),round(float(p[1]),2)]
out={"facade":FACADE,
     "walls":[{"path":[r2(to_global(q)) for q in path],"thickness":t} for path,t in Wc],
     "labels":[], "doors":[{"at":r2(to_global(p)),"width":w,"kind":k} for p,w,k in D]}
for p,typ,unit in L:
    lab={"at":r2(to_global(p)),"type":typ}
    if unit is not None: lab["unit"]=unit
    out["labels"].append(lab)
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote',len(Wc),'walls',len(L),'labels',len(D),'doors')
