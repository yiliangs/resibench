import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
D=json.load(open("/home/agent/work/input.json"))
OUT=Polygon(D["outline"])
L=json.load(open("/home/agent/work/layout.json"))
assert set(L)>={"facade","walls","labels","doors"}
fac=L["facade"]; assert 0<fac<=0.45
for w in L["walls"]:
    assert 0<=w["thickness"]<=0.45
    assert len(w["path"])>=2
    for p in w["path"]:
        assert len(p)==2 and all(round(x,2)==x for x in p)
for lb in L["labels"]:
    assert all(round(x,2)==x for x in lb["at"])
    assert lb["type"] in {"living","kitchen","dining","bedroom","bathroom","corridor","storeroom","balcony"}
for d in L["doors"]:
    assert d["kind"] in {"entrance","room"} and d["width"]>0
    assert all(round(x,2)==x for x in d["at"])
inter=OUT.buffer(-fac,join_style=2)
wp=[];zl=[]
for w in L["walls"]:
    ls=LineString(w["path"])
    if w["thickness"]<=0: zl.append(ls)
    else: wp.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2))
cores=[]
for c in D["cores"]:
    p=c["polygon"]; cores.append(Polygon(p["exterior"],p["holes"]) if isinstance(p,dict) else Polygon(p))
solids=unary_union(wp+[OUT.difference(inter)]+cores)
free=inter.difference(solids)
faces=[p for p in polygonize(unary_union([free.boundary]+zl)) if free.covers(p.representative_point()) and p.area>0.02]
print("faces",len(faces),"labels",len(L["labels"]),"doors",len(L["doors"]))
per={}; unmatched=[]
for lb in L["labels"]:
    pt=Point(lb["at"]); hit=[f for f in faces if f.covers(pt)]
    if len(hit)!=1: unmatched.append(lb); continue
    f=hit[0]; k=lb.get("unit")
    if lb["type"]!="balcony": per.setdefault(k,0); per[k]+=f.area
print("unmatched labels",unmatched)
tgt={0:100,1:101,2:111,3:111,4:76,5:77}
for k in sorted(per,key=lambda x:(x is None,x)):
    print("unit",k,"net %.2f"%per[k],"target",tgt.get(k))
lab_faces=set()
for lb in L["labels"]:
    pt=Point(lb["at"])
    for f in faces:
        if f.covers(pt): lab_faces.add(id(f))
unlab=[f for f in faces if id(f) not in lab_faces]
print("unlabelled faces",len(unlab),[round(f.area,2) for f in unlab])
cov=(sum(f.area for f in faces)+solids.intersection(OUT).area)/OUT.area
print("coverage %.4f"%cov)
# room programme
cnt={}
for lb in L["labels"]:
    u=lb.get("unit")
    if u is None: continue
    cnt.setdefault(u,{}).setdefault(lb["type"],0); cnt[u][lb["type"]]+=1
for u,c in sorted(cnt.items()):
    rooms=c.get("living",0)+c.get("bedroom",0)+0.5*c.get("kitchen",0)
    print("unit",u,"rooms",rooms,c)
# entrance count
ent={}
for d in L["doors"]:
    if d["kind"]=="entrance": pass
print("entrance doors",sum(1 for d in L["doors"] if d["kind"]=="entrance"))
print("OK")
