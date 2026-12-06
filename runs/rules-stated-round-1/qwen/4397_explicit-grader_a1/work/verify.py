import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
O=poly(D['outline']); cores=[poly(c['polygon']) for c in D['cores']]
FAC=L['facade']
inner=O.buffer(-FAC,join_style=2)
facade_band=O.difference(inner)
bands=[]
for w in L['walls']:
    t=w['thickness']
    if t>0:
        bands.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
barriers=unary_union(bands+[facade_band]+cores)
free=O.difference(barriers)
faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
print("num faces",len(faces))
# assign labels
lab=[]
for l in L['labels']:
    pt=Point(l['at'])
    fi=None
    for i,f in enumerate(faces):
        if f.contains(pt): fi=i; break
    lab.append((fi,l))
from collections import defaultdict
face_labels=defaultdict(list)
for fi,l in lab: face_labels[fi].append(l)
multi=[(i,[l['type'] for l in ls]) for i,ls in face_labels.items() if len(ls)>1]
nolabel=[i for i in range(len(faces)) if i not in face_labels]
print("faces with >1 label:",multi)
print("faces with no label:",[(round(faces[i].area,2),[round(v,2) for v in faces[i].bounds]) for i in nolabel])
print("labels not placed:",[l for fi,l in lab if fi is None])
# unit net + room counts
unit_area=defaultdict(float); unit_rooms=defaultdict(list)
for fi,ls in face_labels.items():
    if len(ls)!=1: continue
    l=ls[0]; a=faces[fi].area
    if 'unit' in l:
        unit_area[l['unit']]+=a
        unit_rooms[l['unit']].append(l['type'])
    else:
        unit_area['corr']+=a
targets={0:101,1:101,2:65,3:53,4:65,5:53,6:93}
print("UNIT NET / rooms")
for u in range(7):
    rm=unit_rooms[u]; t=targets[u]
    nbed=rm.count('bedroom'); nliv=rm.count('living'); nkit=rm.count('kitchen'); nbath=rm.count('bathroom')
    conv=nbed+nliv+0.5*nkit
    print(f"  u{u}: net {unit_area[u]:6.2f} [{t*.9:.1f},{t*1.1:.1f}] rooms={conv} bed{nbed} liv{nliv} kit{nkit} bath{nbath} {'OK' if t*.9<=unit_area[u]<=t*1.1 else 'FAIL'}")
print("corridor net",round(unit_area['corr'],2),"budget",round(.087*D['plate_area'],2))
# small rooms
for fi,ls in face_labels.items():
    if len(ls)!=1: continue
    l=ls[0]; a=faces[fi].area
    if l['type'] in('bedroom','living') and a<10: print("  SMALL bed/liv",l,a)
    if l['type']=='kitchen' and a<3.2: print("  SMALL kit",l,a)
    if l['type']=='bathroom' and a<1.2: print("  SMALL bath",l,a)
