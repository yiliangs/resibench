import json
from frame import to_world
F=0.45; D=0.3; I=0.12
W=[];LB=[];DR=[]
def wall(pts,t=I): W.append({"path":[list(to_world(p)) for p in pts],"thickness":t})
def lab(p,t,u=None):
    d={"at":list(to_world(p)),"type":t}
    if u is not None: d["unit"]=u
    LB.append(d)
def door(p,w=0.9,k="room"): DR.append({"at":list(to_world(p)),"width":w,"kind":k})
# mid-band
WMS=2.30; SM=1.24; EMS=15.98; WMN=-1.26; NM=43.94; EMN=12.42
# ---- core walls (south east strip + band bottom)
wall([(13.81,8.99),(13.81,12.50),(14.90,12.50),(14.90,15.06)],D)
wall([(11.36,24.63),(4.21,24.63)],D)
wall([(6.035,24.63),(6.035,26.85)],D)
wall([(4.21,24.63),(4.21,28.35)],D)
# core bottom + S1 boundary
wall([(15.98,8.99),(13.81,8.99)],D)
import sys
exec(open(sys.argv[1]).read())
json.dump({"facade":F,"walls":W,"labels":LB,"doors":DR},open('layout.json','w'))
