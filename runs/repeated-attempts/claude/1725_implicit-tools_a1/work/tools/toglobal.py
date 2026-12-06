import json,sys; sys.path.insert(0,'tools')
from frame import *
L=json.load(open('layout_local.json'))
G={"facade":L["facade"],
   "walls":[{"path":[list(to_global(p)) for p in w["path"]],"thickness":w["thickness"]} for w in L["walls"]],
   "labels":[dict(l,at=list(to_global(l["at"]))) for l in L["labels"]],
   "doors":[dict(d,at=list(to_global(d["at"]))) for d in L["doors"]]}
json.dump(G,open('layout.json','w'),separators=(',',':'))
# round-trip back to local (unrounded) for re-checking
import math
def inv(p):
    x,y=p; return (x*C - y*S, x*S + y*C)
R={"facade":G["facade"],"walls":[{"path":[list(inv(p)) for p in w["path"]],"thickness":w["thickness"]} for w in G["walls"]],
   "labels":[dict(l,at=list(inv(l["at"]))) for l in G["labels"]],"doors":[dict(d,at=list(inv(d["at"]))) for d in G["doors"]]}
json.dump(R,open('roundtrip_local.json','w'))
