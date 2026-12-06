import sys,json
sys.argv=['check.py','18.1','5.8','5.1','50.9']
exec(open('check.py').read())
out={"facade":F,"walls":[],"labels":[],"doors":[]}
for path,t in walls:
    pts=[list(toW(p)) for p in path]
    # drop consecutive duplicates
    q=[pts[0]]+[p for i,p in enumerate(pts[1:]) if p!=pts[i]]
    out["walls"].append({"path":q,"thickness":t})
for at,typ,u in labels:
    d={"at":list(toW(at)),"type":typ}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for at,w,k in doors:
    out["doors"].append({"at":list(toW(at)),"width":w,"kind":k})
json.dump(out,open('layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
