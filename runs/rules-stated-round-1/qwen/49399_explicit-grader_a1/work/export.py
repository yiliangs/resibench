import full, json
def r(p):
    x,y=full.to_xy(p); return [round(x,2),round(y,2)]
walls=[{"path":[r(p) for p in path],"thickness":t} for path,t in full.WALLS]
labels=[]
for (u,v,typ,unit) in full.LABELS:
    d={"at":r((u,v)),"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
doors=[{"at":r((u,v)),"width":wd,"kind":kind} for (u,v,wd,kind) in full.DOORS]
out={"facade":full.F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
