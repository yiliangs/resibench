import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

INPUT = json.load(open("input.json"))
outline_pts = INPUT["outline"]; outline = Polygon(outline_pts)
num=den=0.0; n=len(outline_pts)
for i in range(n):
    x1,y1=outline_pts[i]; x2,y2=outline_pts[(i+1)%n]
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
    if L<1.0: continue
    a=math.atan2(dy,dx)%(math.pi/2)
    num+=L*L*math.sin(2*a); den+=L*L*math.cos(2*a)
theta=0.5*math.atan2(num,den); c,s=math.cos(theta),math.sin(theta)
R=np.array([[c,s],[-s,c]])
loc=[R@np.asarray(p,float) for p in outline_pts]
umin=min(p[0] for p in loc); vmin=min(p[1] for p in loc)
def L2W(p):
    q=R.T@np.asarray([p[0]+umin,p[1]+vmin],float); return [round(float(q[0]),2),round(float(q[1]),2)]
def W2L(p):
    q=R@np.asarray(p,float); return [float(q[0])-umin,float(q[1])-vmin]
FACADE=0.3
cores=[Polygon(cc["polygon"]) for cc in INPUT["cores"]]
core_types=[cc["type"] for cc in INPUT["cores"]]

def band(path,t):
    ls=LineString(path)
    if t==0: return ls.buffer(0.0005)
    closed=path[0]==path[-1]
    return ls.buffer(t/2.0,cap_style=1 if closed else 2,join_style=2)

def cells_no_doors(walls):
    interior=outline.buffer(-FACADE)
    wu=unary_union([band(w["path"],w["thickness"]) for w in walls])
    free=interior.difference(unary_union([wu]+cores))
    return [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.03], interior

def door_rect(d,walls):
    p=Point(d["at"]); best=None;bd=1e9
    for ww in walls:
        dd=LineString(ww["path"]).distance(p)
        if dd<bd: bd=dd;best=ww
    ls=LineString(best["path"]); t=best["thickness"]
    frac=ls.project(p); pt=ls.interpolate(frac)
    p1=ls.interpolate(max(0,frac-0.02)); p2=ls.interpolate(min(ls.length,frac+0.02))
    dx=p2.x-p1.x; dy=p2.y-p1.y; Ln=math.hypot(dx,dy); dx/=Ln;dy/=Ln
    nx,ny=-dy,dx; hw=d["width"]/2; ht=(t if t>0 else 0.02)/2+0.08
    cx,cy=pt.x,pt.y
    return Polygon([(cx-dx*hw-nx*ht,cy-dy*hw-ny*ht),(cx+dx*hw-nx*ht,cy+dy*hw-ny*ht),
                    (cx+dx*hw+nx*ht,cy+dy*hw+ny*ht),(cx-dx*hw+nx*ht,cy-dy*hw+ny*ht)]),bd,nx,ny,t

def to_world_design(walls,labels,doors):
    W=[{"path":[L2W(p) for p in w["path"]],"thickness":w["thickness"]} for w in walls]
    L=[dict(lab,at=L2W(lab["at"])) for lab in labels]
    D=[dict(d,at=L2W(d["at"])) for d in doors]
    return W,L,D

def analyze(walls,labels,doors,verbose=True):
    W,L,D=to_world_design(walls,labels,doors)
    cells,interior=cells_no_doors(W)
    # assign labels
    lab_of={}
    for lab in L:
        p=Point(lab["at"]); hit=[i for i,g in enumerate(cells) if g.contains(p)]
        if len(hit)!=1: print("LABEL PROBLEM",lab["type"],lab.get("unit"),"hits",len(hit)); continue
        if hit[0] in lab_of: print("DUP LABEL cell",hit[0])
        lab_of[hit[0]]=lab
    # door adjacency
    adj={i:set() for i in range(len(cells))}
    for d in D:
        rect,bd,nx,ny,t=door_rect(d,W)
        if bd>0.12: print("DOOR off-wall",d,"dist",round(bd,3))
        p=Point(d["at"]); off=(t/2+0.18)
        a=Point(p.x+nx*off,p.y+ny*off); b=Point(p.x-nx*off,p.y-ny*off)
        ca=[i for i,g in enumerate(cells) if g.contains(a)]
        cb=[i for i,g in enumerate(cells) if g.contains(b)]
        if ca and cb and ca[0]!=cb[0]:
            adj[ca[0]].add(cb[0]); adj[cb[0]].add(ca[0])
        else:
            print("DOOR no-connect",d["kind"],d.get("width"),"ca",ca,"cb",cb)
    # report
    tot={}; unused=0
    if verbose: print("interior",round(interior.area,2),"cores",round(sum(c.area for c in cores),2),"cells",len(cells))
    for i,g in enumerate(cells):
        lab=lab_of.get(i)
        if lab:
            u=lab.get("unit"); tot[u]=tot.get(u,0)+g.area
            if verbose: print(f"  {lab['type']:9s} u={str(u):4s} {g.area:6.2f}")
        else:
            unused+=g.area
            if verbose: print(f"  UNUSED    {g.area:6.2f}  local_centroid={[round(x,2) for x in W2L(g.centroid.coords[0])]}")
    print("UNIT NET:",{str(k):round(v,2) for k,v in sorted(tot.items(),key=lambda x:str(x[0]))},"unused",round(unused,2))
    # connectivity: public corridor cell(s)
    pub=[i for i,l in lab_of.items() if l["type"]=="corridor" and l.get("unit") is None]
    # BFS over all cells from pub
    seen=set(pub); stack=list(pub)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    for i,l in lab_of.items():
        if i not in seen: print("NOT REACHABLE from public corridor:",l["type"],l.get("unit"))
    # core adjacency of public corridor
    for ci,ct in enumerate(core_types):
        touch=any(cells[i].distance(cores[ci])<0.05 for i in pub)
        if verbose: print("public corridor touches",ct,":",touch)
    return tot,unused,cells,lab_of,adj

# ===================== DESIGN =====================
def design(cw=6.52, ce=12.55, cb=3.72, ct=5.28, sb=6.68, sl=9.04, sw=11.85,
           u0x=4.25, liv_t=5.3, b1_t=8.5, kit_t=3.3, hall_t=4.8, din_t=10.3,
           u1xA=11.8, u1xK=14.2, u1xB=15.2, bath_x=16.3, nbed_v=8.9):
  walls=[];labels=[];doors=[]
  def W(path,t): walls.append({"path":[[float(a),float(b)] for a,b in path],"thickness":t})
  def Lab(u,v,typ,unit=None):
    d={"at":[float(u),float(v)],"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
  def D(u,v,w,kind): doors.append({"at":[float(u),float(v)],"width":w,"kind":kind})
  FAR_W=-0.6; FAR_E=19.6; FAR_S=-0.6; FAR_N=13.2
  # ---- public corridor: band + two lobby blocks flanking elevator ----
  W([[cw,cb],[cw,sb]],0.2)                 # west wall (unit0)
  W([[ce,cb],[ce,sb]],0.2)                 # east wall (unit1)
  W([[cw,FAR_S],[cw,cb]],0.2)              # unit0|unit1 below (extend south to facade)
  W([[cw,cb],[ce,cb]],0.2)                 # band south
  W([[9.86,ct],[11.22,ct]],0.0001)         # (elevator bottom is core; no wall) placeholder skip
  walls.pop()
  W([[cw,sb],[9.14,sb]],0.15)              # lobby-left north (unit0 above)
  W([[11.79,sb],[ce,sb]],0.15)             # lobby-right north (unit1 above)
  Lab((cw+ce)/2,4.6,"corridor")            # PUBLIC corridor
  # ---- unit0 | stair core ----
  W([[sl,sb],[sl,FAR_N]],0.15)
  # ---- seal stair slot ----
  W([[sw,sb],[sw,FAR_N]],0.15)
  W([[11.79,sb],[sw,sb]],0.15)
  # ---- UNIT 0 ----
  W([[u0x,FAR_S],[u0x,FAR_N]],0.12)
  W([[FAR_W,liv_t],[u0x,liv_t]],0.12)      # living|bed1
  W([[FAR_W,b1_t],[u0x,b1_t]],0.12)        # bed1|bed2
  W([[u0x,kit_t],[cw,kit_t]],0.12)         # kitchen|hall
  W([[u0x,hall_t],[cw,hall_t]],0.12)       # hall|bath
  W([[u0x,sb],[sl,sb]],0.12)               # bath|dining
  W([[u0x,din_t],[sl,din_t]],0.12)         # dining|storage
  ex=(u0x+cw)/2; nx=(u0x+sl)/2; wx=(1.11+u0x)/2
  Lab(wx,2.6,"living",0); Lab(wx,(liv_t+b1_t)/2,"bedroom",0); Lab(wx,(b1_t+12.13)/2,"bedroom",0)
  Lab(ex,1.8,"kitchen",0); Lab(ex,(kit_t+hall_t)/2,"corridor",0); Lab(ex,(hall_t+sb)/2,"bathroom",0)
  Lab(nx,(sb+din_t)/2,"dining",0); Lab(nx,(din_t+12.13)/2,"storeroom",0)
  D(cw,4.5,1.0,"entrance")
  D(u0x,(kit_t+hall_t)/2,0.8,"room")       # living|hall
  D(ex,kit_t,0.8,"room")                   # kitchen|hall
  D(ex,hall_t,0.8,"room")                  # hall|bath
  D(wx,liv_t,0.8,"room")                   # living|bed1
  D(wx,b1_t,0.8,"room")                    # bed1|bed2
  D(u0x,(sb+b1_t)/2,0.8,"room")            # bed1|dining
  D(u0x,(b1_t+din_t)/2,0.8,"room")         # bed2|dining
  D(u0x,(din_t+12.13)/2,0.8,"room")        # bed2|storage
  D(nx,din_t,0.8,"room")                   # dining|storage
  # ---- UNIT 1 ----
  W([[u1xA,FAR_S],[u1xA,cb]],0.12)         # bedA|kitchen
  W([[u1xK,FAR_S],[u1xK,sb]],0.12)         # kitchen|living
  W([[ce,cb],[u1xK,cb]],0.12)              # hall1|kitchen (v cb, u ce..u1xK)
  W([[11.85,sb],[ce,sb]],0.12)             # north hall | lobby-right
  W([[u1xK,sb],[FAR_E,sb]],0.12)           # north block south (hall/bath | living)
  W([[u1xB,nbed_v],[u1xB,FAR_N]],0.12)     # bedB|bedC
  W([[11.85,nbed_v],[FAR_E,nbed_v]],0.12)  # bedrooms | hall/bath
  W([[bath_x,sb],[bath_x,nbed_v]],0.12)    # hall|bath
  # shaft enclosure (3 sides; east = facade)
  W([[18.20,7.34],[18.20,8.27]],0.1)
  W([[18.20,7.34],[FAR_E,7.34]],0.1)
  W([[18.20,8.27],[FAR_E,8.27]],0.1)
  Lab(10.2,2.2,"bedroom",1); Lab(13.0,2.0,"kitchen",1); Lab(16.4,2.0,"living",1)
  Lab(13.3,7.0,"corridor",1)
  Lab(13.5,10.6,"bedroom",1); Lab(16.9,10.6,"bedroom",1); Lab(17.2,7.8,"bathroom",1)
  D(ce,4.6,1.0,"entrance")
  D(u1xA,2.2,0.8,"room")                   # bedA|kitchen
  D(u1xK,2.0,0.8,"room")                   # kitchen|living
  D(13.3,cb,0.8,"room")                    # kitchen|hall1
  D(u1xK,5.3,0.8,"room")                   # hall1|living
  D(15.0,sb,0.8,"room")                    # living|north hall
  D(13.5,nbed_v,0.8,"room")                # hall|bedB
  D(15.8,nbed_v,0.8,"room")                # hall|bedC
  D(bath_x,7.8,0.8,"room")                 # hall|bath
  return walls,labels,doors

if __name__=="__main__":
  w,l,d=design()
  analyze(w,l,d)
