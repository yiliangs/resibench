import json
from tool import *
F=0.3
D=0.25  # demising
C=0.2   # core-adjacent
I=0.1   # interior
W=[]
def w(path,t): W.append({"path":path,"thickness":t})
# demising / core walls
w([(7.22,-0.15),(7.22,-8.75)],D)              # D1 unit2 | stair+lobby
w([(0.15,-8.75),(12.9,-8.75)],D)               # D2 unit2/unit0 & lobby/unit0 & unit1/unit0
w([(12.9,-8.75),(12.9,-11.86)],D)            # unit0 | unit1
w([(9.52,-0.15),(9.52,-4.40),(11.01,-4.40),(11.01,-8.75)],D)  # stair/elev | unit1
w([(9.55,-5.857),(11.01,-5.857)],0.15)       # filler stair/elevator
# ---- unit 2 (W north)
w([(0.15,-3.6),(3.6,-3.6)],0)
w([(3.6,-3.6),(7.22,-3.6)],I)   # kitchen/living (0-thick part replaced below)
w([(3.6,-0.15),(3.6,-3.6)],I)     # kitchen | bedroom
w([(5.5,-3.6),(5.5,-6.9)],I)  # living | hall
w([(4.4,-6.9),(7.22,-6.9)],I) # hall | bath
w([(4.4,-6.9),(4.4,-8.75)],I) # living | bath
# ---- unit 0 (south band)
w([(7.0,-8.75),(7.0,-12.36)],0)   # living | kitchen open
w([(9.0,-8.75),(9.0,-11.86)],I)   # kitchen | hall
w([(10.8,-8.75),(10.8,-11.86)],I) # hall | bath
# ---- unit 1 (east)
w([(11.01,-0.15),(11.01,-4.40)],I)   # store | BR-A
w([(11.01,-4.40),(15.0,-4.40)],I)  # bedrooms | hall/bath  
w([(15.0,-4.4),(18.61,-4.4)],I)
w([(14.1,-0.15),(14.1,-4.4)],I)      # BR-A | BR-B
w([(12.6,-5.6),(12.6,-8.75)],I)    # hall stem | bath/living
w([(12.6,-5.6),(15.0,-5.6)],I)     # hall branch | bath
w([(15.0,-4.4),(15.0,-6.9)],I)     # bath/hall | kitchen
w([(12.6,-7.6),(15.0,-7.6)],I)     # bath | living
w([(15.0,-6.9),(15.0,-7.6)],I)
w([(15.0,-6.9),(17.78,-6.9)],0)     # kitchen | living open
L=[]
def l(at,t,u=None):
    d={"at":at,"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
l((8.4,-7.0),"corridor")
l((2,-2),"kitchen",2); l((5.3,-2),"bedroom",2); l((6.3,-5),"corridor",2); l((2.5,-6),"living",2); l((5.8,-8.0),"bathroom",2)
l((3.5,-10.5),"living",0); l((8.0,-10.5),"kitchen",0); l((9.9,-10.5),"corridor",0); l((11.9,-10.3),"bathroom",0)
l((12.5,-2),"bedroom",1); l((15.8,-2),"bedroom",1); l((11.9,-6.5),"corridor",1)
l((13.8,-6.6),"bathroom",1); l((16.3,-5.5),"kitchen",1); l((15.5,-10.0),"living",1)
DR=[]
def d(at,wd,k="room"): DR.append({"at":at,"width":wd,"kind":k})
d((7.22,-6.32),1.0,"entrance"); d((9.9,-8.75),1.0,"entrance"); d((11.01,-7.9),1.0,"entrance")
d((5.5,-6.25),0.9); d((6.3,-3.6),0.8); d((6.3,-6.9),0.8)
d((10.8,-10.4),0.8); d((9.0,-10.0),0.9)
d((11.85,-4.4),0.8); d((14.55,-4.4),0.8); d((13.8,-5.6),0.8); d((12.6,-8.14),0.8); d((15.0,-5.0),0.9)
if __name__=="__main__":
    report(F,W,L,DR)

def G(p): return [round(v,2) for v in tog(p)]
out={"facade":F,"walls":[{"path":[G(p) for p in x["path"]],"thickness":x["thickness"]} for x in W],
 "labels":[dict(x,at=G(x["at"])) for x in L],"doors":[dict(x,at=G(x["at"])) for x in DR]}
json.dump(out,open("layout.json","w"))
