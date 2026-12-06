exec(open('design.py').read())
out={"facade":F,"walls":[],"labels":[],"doors":[]}
for pa,t in walls:
    out["walls"].append({"path":[list(toW(q)) for q in pa],"thickness":t})
for pt,t,u in labels:
    d={"at":list(toW(pt)),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for pt,w,k in doors:
    out["doors"].append({"at":list(toW(pt)),"width":w,"kind":k})
json.dump(out,open('layout.json','w'))
