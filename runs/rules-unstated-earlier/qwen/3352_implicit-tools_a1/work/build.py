import json
from shapely.geometry import Polygon
import geom

walls=[]
def W(path,t=0.12):
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in path],"thickness":t})
def ring(core_index, off=0.075, t=0.15):
    c=geom.cores[core_index]; b=c.buffer(off,join_style=2)
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in b.exterior.coords],"thickness":t})

# ---- macro unit/corridor boundaries (t=0.2) ----
W([(12.5,0),(12.5,11.6)],0.2)
W([(12.5,11.6),(21,11.6)],0.2)
W([(7.2,11.6),(12.5,11.6)],0.2)
W([(7.2,11.6),(7.2,13.0)],0.2)
W([(0,13.0),(7.2,13.0)],0.2)
W([(7.2,21),(11,21)],0.2)
W([(11,21),(11,31)],0.2)
W([(0,18),(7.2,18)],0.2)
W([(7.2,18),(7.2,21)],0.2)
W([(11,19.3),(11,31)],0.2)
W([(11,19.3),(15.6,19.3)],0.2)
W([(15.6,15.3),(15.6,19.3)],0.2)
W([(15.6,15.3),(21,15.3)],0.2)
for ci in [0,5,6,2,3]:
    ring(ci)

# ---- UNIT 0 (2.5) ----
W([(16.3,0.4),(16.3,11.6)])
W([(14.6,4.2),(14.6,11.6)])
W([(16.3,6.8),(21,6.8)])
W([(12.5,4.2),(14.6,4.2)])
W([(12.5,8.5),(14.6,8.5)])
W([(14.6,4.2),(16.3,4.2)],0)     # kitchen | hall open

# ---- UNIT 1 (3.5) ----
W([(6,0.4),(6,6.5)])            # bed1 | living
W([(10,0.4),(10,6.5)],0)        # living | kitchen open
W([(2.6,6.5),(12.5,6.5)])       # south | north
W([(7.2,6.5),(7.2,11.6)])       # bed2 | hall
W([(9.2,6.5),(9.2,11.6)])       # hall | bath/store
W([(9.2,8.4),(12.5,8.4)])       # bath | store

# ---- UNIT 2 (3.5) ----
W([(7.2,18),(7.2,30)])
W([(0.5,25),(7.2,25)])
W([(0.5,21),(7.2,21)])
W([(7.2,27),(11,27)])
W([(8.5,21),(8.5,27)])
W([(8.5,24),(11,24)])

# ---- UNIT 3 (4.5) ----
W([(15.6,19.3),(15.6,27.5)])    # east bedrooms | hall
W([(15.6,21),(21,21)])          # bed1 | bed2
W([(15.6,24),(21,24)])          # bed2 | bed3
W([(11,27.5),(21,27.5)])        # living south
W([(13.5,19.3),(13.5,27.5)])    # hall west
W([(11,24),(13.5,24)])          # kitchen | bath
W([(11,21),(13.5,21)])          # bath | store
W([(11,27.5),(13.5,27.5)],0)    # kitchen open to living
W([(13.43,19.35),(13.58,17.18),(13.82,17.19),(15.51,17.31),(15.66,15.17)],0.15)

labels=[
 {"at":[18.6,3.5],"type":"living","unit":0},
 {"at":[18.6,9.2],"type":"bedroom","unit":0},
 {"at":[14,3.3],"type":"kitchen","unit":0},
 {"at":[15.45,8],"type":"corridor","unit":0},
 {"at":[13.5,10],"type":"bathroom","unit":0},
 {"at":[13.5,6.3],"type":"storeroom","unit":0},
 {"at":[4.3,3.5],"type":"bedroom","unit":1},
 {"at":[8,3.5],"type":"living","unit":1},
 {"at":[11.2,3.5],"type":"kitchen","unit":1},
 {"at":[4.5,10],"type":"bedroom","unit":1},
 {"at":[8.2,9],"type":"corridor","unit":1},
 {"at":[10.8,7.4],"type":"bathroom","unit":1},
 {"at":[9.6,9.6],"type":"storeroom","unit":1},
 {"at":[3.5,23],"type":"living","unit":2},
 {"at":[9,28.5],"type":"kitchen","unit":2},
 {"at":[3.5,27.5],"type":"bedroom","unit":2},
 {"at":[3.5,19.5],"type":"bedroom","unit":2},
 {"at":[7.8,23],"type":"corridor","unit":2},
 {"at":[9.7,22.5],"type":"bathroom","unit":2},
 {"at":[9.7,25.5],"type":"storeroom","unit":2},
 {"at":[18,19],"type":"bedroom","unit":3},
 {"at":[18,22.5],"type":"bedroom","unit":3},
 {"at":[18,25.7],"type":"bedroom","unit":3},
 {"at":[16,29],"type":"living","unit":3},
 {"at":[12.2,25.7],"type":"kitchen","unit":3},
 {"at":[14.5,23],"type":"corridor","unit":3},
 {"at":[12.2,22.5],"type":"bathroom","unit":3},
 {"at":[12.2,20],"type":"storeroom","unit":3},
 {"at":[14.5,18.2],"type":"corridor","unit":3},
 {"at":[8,12.5],"type":"corridor"},
 {"at":[11.4,14.45],"type":"corridor"},
]
doors=[
 {"at":[15.45,11.6],"width":0.95,"kind":"entrance"},
 {"at":[16.3,5.5],"width":0.8,"kind":"room"},
 {"at":[16.3,9.2],"width":0.8,"kind":"room"},
 {"at":[14.6,10],"width":0.8,"kind":"room"},
 {"at":[14.6,6.3],"width":0.8,"kind":"room"},
 {"at":[8.2,11.6],"width":0.95,"kind":"entrance"},
 {"at":[6,3.5],"width":0.8,"kind":"room"},
 {"at":[8,6.5],"width":0.8,"kind":"room"},
 {"at":[7.2,10],"width":0.8,"kind":"room"},
 {"at":[9.2,7.4],"width":0.8,"kind":"room"},
 {"at":[9.2,10],"width":0.8,"kind":"room"},
 {"at":[7.5,21],"width":0.95,"kind":"entrance"},
 {"at":[3.5,21],"width":0.8,"kind":"room"},
 {"at":[7.2,23],"width":0.8,"kind":"room"},
 {"at":[7.2,26],"width":0.8,"kind":"room"},
 {"at":[7.8,27],"width":0.8,"kind":"room"},
 {"at":[8.5,22.5],"width":0.8,"kind":"room"},
 {"at":[8.5,25.5],"width":0.8,"kind":"room"},
 {"at":[14.5,17.25],"width":0.95,"kind":"entrance"},
 {"at":[14.5,19.3],"width":0.9,"kind":"room"},
 {"at":[15.6,19],"width":0.8,"kind":"room"},
 {"at":[15.6,22.5],"width":0.8,"kind":"room"},
 {"at":[15.6,25.7],"width":0.8,"kind":"room"},
 {"at":[13.5,22.5],"width":0.8,"kind":"room"},
 {"at":[13.5,25.7],"width":0.8,"kind":"room"},
 {"at":[13.5,20],"width":0.8,"kind":"room"},
 {"at":[14.5,27.5],"width":0.8,"kind":"room"},
]
from shapely.geometry import LineString, MultiLineString, GeometryCollection
from shapely.ops import unary_union
outline=geom.outline
def clip(w):
    ls=LineString(w['path'])
    inter=ls.intersection(outline)
    parts=[]
    if inter.geom_type=='LineString': parts=[inter]
    elif inter.geom_type=='MultiLineString': parts=list(inter.geoms)
    elif inter.geom_type=='GeometryCollection':
        parts=[g for g in inter.geoms if g.geom_type=='LineString']
    out=[]
    for p in parts:
        if p.length>0.02:
            out.append({"path":[[round(x,2),round(y,2)] for x,y in p.coords],"thickness":w['thickness']})
    return out
cw=[]
for w in walls:
    if w['thickness']==0:
        cw.append(w)
    else:
        cw.extend(clip(w))
walls=cw
layout={"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
json.dump(layout,open('/home/agent/work/layout.json','w'),indent=1)
print('wrote layout walls=',len(walls),'labels=',len(labels),'doors=',len(doors))
