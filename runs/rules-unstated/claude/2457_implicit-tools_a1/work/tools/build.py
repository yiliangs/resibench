import sys,json; sys.path.insert(0,'/home/agent/work/tools')
from common import *
F=0.35
def Wl(path,t): return {"path":[list(p) for p in path],"thickness":t}
west=[]; wlab=[]; wdoor=[]
PW=0.25  # party
CW=0.2   # corridor wall
IW=0.12  # internal
# --- corridor (west half shared) ---
west+=[Wl([(14.75,3.8),(14.75,10.5)],CW), Wl([(14.75,10.5),(18.9,10.5)],CW), Wl([(14.75,3.8),(16.03,3.8)],CW)]
# NW/SW party
west+=[Wl([(9.57,5.4),(14.75,5.4)],PW)]
# party E/W north & south
# (drawn once, not mirrored)
# ---- NW unit (u0) ----
west+=[Wl([(14.75,10.5),(14.75,14.67)],IW),     # bedroom west wall
       Wl([(12.4,8.5),(14.75,8.5)],IW),          # kitchen/hall
       Wl([(9.57,8.5),(12.4,8.5)],0),            # kitchen/living open
       Wl([(12.4,8.5),(12.4,14.67)],IW),         # living/hall+bath
       Wl([(12.4,12.2),(14.75,12.2)],IW),        # bath
       Wl([(13.5,8.5),(13.5,9.9),(12.4,9.9)],IW),# storeroom
       Wl([(6.55,11.7),(9.72,11.7),(9.72,8.69)],0.2), # loggia
      ]
wlab+=[((11.2,7.0),'kitchen',0),((11.0,12.0),'living',0),((13.6,11.0),'corridor',0),((13.6,13.3),'bathroom',0),
       ((12.95,9.2),'storeroom',0),((16.8,12.4),'bedroom',0),((8.2,10.3),'balcony',0)]
wdoor+=[((14.75,9.6),0.95,'entrance'),((14.75,11.3),0.8,'room'),((13.6,12.2),0.8,'room'),((12.4,11.0),0.9,'room'),
        ((14.1,8.5),0.8,'room'),((12.95,9.9),0.7,'room'),((9.72,9.9),0.9,'room')]
# ---- SW unit (u2) ----
west+=[Wl([(9.57,1.6),(16.03,1.6)],IW),          # bedroom+hall / living
       Wl([(13.5,1.6),(13.5,5.4)],IW),           # bedroom/hall
       Wl([(16.03,2.97),(16.03,-0.5)],IW),       # hall|bath, living|kitchen
       Wl([(16.03,0.4),(18.9,0.4)],IW),          # bath bottom
       Wl([(18.35,1.15),(18.35,2.97)],0.1),       # bath/shaft
       Wl([(18.35,1.15),(18.775,1.15)],0.1),       # shaft bottom
       Wl([(18.68,1.15),(18.68,2.97)],0.2),      # shaft filler
       Wl([(16.03,-0.5),(16.03,-2.6)],0),        # living/kitchen open
       Wl([(12.92,-2.6),(16.9,-2.6),(16.9,-5.83)],0.2), # loggia
      ]
wlab+=[((11.7,3.5),'bedroom',2),((14.6,3.0),'corridor',2),((17.2,1.7),'bathroom',2),((12.5,-0.5),'living',2),
       ((17.5,-2.0),'kitchen',2),((14.9,-4.1),'balcony',2)]
wdoor+=[((15.38,3.8),0.95,'entrance'),((13.5,3.6),0.8,'room'),((16.03,2.2),0.8,'room'),((14.8,1.6),0.9,'room'),
        ((14.9,-2.6),0.9,'room')]
def mx(x):
    if abs(x-16.03)<1e-6: return 21.80
    return round(37.8-x,2)
def mirror_w(w): return {"path":[[mx(p[0]),p[1]] for p in w['path']],"thickness":w['thickness']}
walls=west+[mirror_w(w) for w in west]
umap={0:1,2:3}
labels=[{"at":list(p),"type":t,"unit":u} for p,t,u in wlab]+[{"at":[mx(p[0]),p[1]],"type":t,"unit":umap[u]} for p,t,u in wlab]
doors=[{"at":list(p),"width":w,"kind":k} for p,w,k in wdoor]+[{"at":[mx(p[0]),p[1]],"width":w,"kind":k} for p,w,k in wdoor]
# shared / core
walls+=[Wl([(18.9,10.5),(18.9,14.67)],PW), Wl([(18.9,-5.83),(18.9,2.97)],PW),
        Wl([(16.03,2.97),(21.80,2.97)],0.2), Wl([(16.03,2.97),(16.03,8.86)],0.24) if False else Wl([(16.03,2.97),(16.03,8.86)],0.24),
        Wl([(21.80,2.97),(21.80,8.86)],0.24), Wl([(16.03,8.86),(18.82,8.86)],0.24), Wl([(20.25,8.86),(21.80,8.86)],0.24),
        Wl([(18.82,6.68),(18.82,8.86)],0.38), Wl([(18.63,6.87),(20.45,6.87)],0.36), Wl([(20.25,6.87),(20.25,8.86)],0.3),
        Wl([(20.55,7.33),(20.55,8.86)],0.3)]
labels+=[{"at":[17.0,9.6],"type":"corridor"}]
doors+=[{"at":[17.97,8.86],"width":1.0,"kind":"room"}]
L={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(L,open('/home/agent/work/local.json','w'))
def g(p): q=unrot(p); return [round(q[0],2),round(q[1],2)]
G={"facade":F,"walls":[{"path":[g(p) for p in w['path']],"thickness":w['thickness']} for w in walls],
   "labels":[dict(l,at=g(l['at'])) for l in labels],"doors":[dict(d,at=g(d['at'])) for d in doors]}
json.dump(G,open('/home/agent/work/layout.json','w'))
from evalr import evaluate
evaluate(L,'/home/agent/work/plan.png')
