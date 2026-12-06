import json,math
th=math.radians(37.3);c=math.cos(th);s=math.sin(th)
def T(p): x,y=p; return [round(x*c-y*s,2), round(x*s+y*c,2)]
walls=[];labels=[];doors=[]
def W(path,t=0.12): walls.append({"path":[T(p) for p in path],"thickness":t})
def Z(path): W(path,0)
def lab(at,typ,u=None):
    d={"at":T(at),"type":typ}
    if u is not None: d["unit"]=u
    labels.append(d)
def door(at,w=0.9,kind="room"): doors.append({"at":T(at),"width":w,"kind":kind})
D=0.25
# ---- parameters
xd=23.88; Lb1=-1.9; Lb2=-2.6
NW=6.68; NE=5.1; SWy=-3.85; Smid=-5.47; Sbul=-7.05; Seast=-5.45; Wx=5.39; Ex=42.06
# ---- demising/core walls
W([(13.635,NW),(13.635,Lb1)],D)
W([(16.245,NW),(16.245,Smid)],D)
W([(13.635,Lb1),(16.245,Lb1)],D)
W([(xd,Smid),(xd,NE)],D)
W([(31.165,NE),(31.165,Sbul)],D)
W([(33.835,NE),(33.835,Lb2)],D)
W([(31.165,Lb2),(33.835,Lb2)],D)
lab((14.9,0.0),"corridor"); lab((32.5,-1.0),"corridor")
# ---- unit 0
u=0
W([(9.5,SWy),(9.5,NW)])
W([(Wx,-0.3),(9.5,-0.3)])
Z([(Wx,4.4),(9.5,4.4)])
W([(9.5,2.8),(13.635,2.8)])
W([(9.5,Lb1),(13.635,Lb1)])
W([(14.5,Smid),(14.5,Lb1)])
W([(11.7,0.5),(11.7,2.8)]); W([(11.7,0.5),(13.635,0.5)])
W([(11.7,Lb1),(11.7,-0.65),(13.635,-0.65)])
lab((7.5,5.5),"kitchen",u); lab((7.5,2.0),"living",u); lab((7.5,-2.0),"bedroom",u)
lab((11.5,4.5),"bedroom",u); lab((12.5,-3.5),"bedroom",u); lab((15.3,-3.5),"balcony",u)
lab((12.6,1.6),"bathroom",u); lab((12.6,-1.3),"bathroom",u); lab((10.5,0.0),"corridor",u)
door((13.635,-0.05),1.0,"entrance"); door((9.5,1.2)); door((9.5,-1.2)); door((10.4,2.8)); door((10.6,Lb1)); door((12.6,0.5),0.8); door((11.7,-1.3),0.8); door((14.5,-3.3),0.9)
# ---- unit 1
u=1
W([(16.245,2.0),(19.8,2.0)]); W([(19.8,NW),(19.8,Smid)])
W([(16.245,-1.6),(19.8,-1.6)])
W([(17.8,-1.6),(17.8,0.6),(19.8,0.6)])
Z([(19.8,-0.5),(xd,-0.5)])
W([(21.9,SWy),(21.9,-1.9),(xd,-1.9)])
lab((17.9,4.2),"bedroom",u); lab((21.5,3.0),"living",u); lab((20.7,-2.0),"kitchen",u); lab((22.8,-2.8),"balcony",u)
lab((17.9,-3.6),"bedroom",u); lab((18.6,-0.5),"bathroom",u); lab((17.0,1.2),"corridor",u)
door((16.245,-0.5),1.0,"entrance"); door((17.1,2.0)); door((19.8,1.3)); door((17.1,-1.6)); door((17.8,-0.6),0.8); door((21.9,-2.8),0.9)
# ---- unit 3
u=3
W([(xd,0.9),(31.165,0.9)]); Z([(29.0,0.9),(29.0,NE)])
W([(xd,-1.6),(31.165,-1.6)]); W([(26.6,-1.6),(26.6,0.9)])
W([(27.9,Smid),(27.9,-1.6)])
lab((26.5,3.0),"living",u); lab((30.0,3.0),"kitchen",u); lab((25.3,-0.4),"bathroom",u)
lab((28.5,-0.4),"corridor",u); lab((25.9,-3.5),"bedroom",u); lab((29.5,-4.0),"bedroom",u)
door((31.165,-0.6),1.0,"entrance"); door((27.6,0.9)); door((26.6,-0.4),0.8); door((27.2,-1.6)); door((29.5,-1.6))
# ---- unit 2
u=2
W([(33.835,1.0),(37.4,1.0)]); W([(37.4,NE),(37.4,Seast)])
Z([(37.4,2.6),(40.2,2.6),(40.2,NE)])
W([(37.4,-2.4),(Ex,-2.4)])
W([(33.835,-2.0),(37.4,-2.0)])
W([(35.2,-2.0),(35.2,-0.1),(37.4,-0.1)])
W([(33.0,Lb2),(33.0,Sbul)])
W([(37.4,-0.6),(39.0,-0.6),(39.0,-2.4)])
lab((35.6,3.0),"bedroom",u); lab((38.6,3.8),"kitchen",u); lab((40.0,0.5),"living",u)
lab((34.5,-0.6),"corridor",u); lab((36.3,-1.0),"bathroom",u); lab((38.2,-1.5),"bathroom",u)
lab((32.1,-4.5),"balcony",u); lab((35.5,-4.0),"bedroom",u); lab((39.7,-4.0),"bedroom",u)
door((33.835,-0.6),1.0,"entrance"); door((34.6,1.0)); door((37.4,0.45)); door((35.2,-1.0),0.8); door((34.5,-2.0)); door((33.0,-4.5),0.9)
door((39.8,-2.4)); door((38.3,-2.4),0.8)
L={"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
json.dump(L,open('/home/agent/work/layout.json','w'))
