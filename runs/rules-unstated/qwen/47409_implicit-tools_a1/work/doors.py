import json, numpy as np
from shapely.geometry import Point
import layout_gen as g
from geom import W,L,build,CORES

ROOM={rid:(unit,typ,rects) for rid,unit,typ,rects in g.ROOMS}

def shared(rid1,rid2):
    segs=[]
    for r1 in ROOM[rid1][2]:
        for r2 in ROOM[rid2][2]:
            # vertical
            for ca,cb in ((r1[2],r2[0]),(r2[2],r1[0])):
                if abs(ca-cb)<1e-6:
                    lo=max(r1[1],r2[1]); hi=min(r1[3],r2[3])
                    if hi-lo>0.25: segs.append(('v',ca,lo,hi))
            for ca,cb in ((r1[3],r2[1]),(r2[3],r1[1])):
                if abs(ca-cb)<1e-6:
                    lo=max(r1[0],r2[0]); hi=min(r1[2],r2[2])
                    if hi-lo>0.25: segs.append(('h',ca,lo,hi))
    return segs

def door(rid1,rid2,width,kind="room",frac=0.5,minm=0.18):
    ss=shared(rid1,rid2)
    if not ss: raise ValueError("no shared edge %s %s"%(rid1,rid2))
    orient,c,lo,hi=max(ss,key=lambda s:s[3]-s[2])
    span=hi-lo
    w=min(width,span-2*minm)
    pos=lo+span*frac
    pos=max(lo+minm+w/2,min(hi-minm-w/2,pos))
    at=(c,pos) if orient=='v' else (pos,c)
    return {"at":[round(float(x),2) for x in W(at)],"width":round(w,2),"kind":kind,
            "_local":[round(at[0],3),round(at[1],3)],"_pair":(rid1,rid2)}

doors=[]
def D(*a,**k): doors.append(door(*a,**k))

# entrances
D("0ha","pub",1.0,"entrance",frac=0.5)
D("1ha","pub",1.0,"entrance",frac=0.5)
D("4ha","pub",1.0,"entrance",frac=0.5)
D("5ha","pub",1.0,"entrance",frac=0.5)
D("2ha","pub",1.0,"entrance",frac=0.5)
D("3ha","pub",1.0,"entrance",frac=0.5)

# unit 0
D("0ha","0b1",0.85); D("0ha","0b2",0.85); D("0ha","0ba",0.75)
D("0ha","0ki",0.85); D("0ki","0st",0.7); D("0li","0bal",0.9)
# unit 1
D("1ha","1b1",0.85); D("1ha","1b2",0.85); D("1ha","1ba",0.75)
D("1ha","1ki",0.85); D("1ki","1st",0.7); D("1li","1bal",0.9)
# unit 4 / 5
for u in (4,5):
    D(f"{u}ha",f"{u}bA",0.85); D(f"{u}ha",f"{u}ba",0.75); D(f"{u}ha",f"{u}ki",0.85)
    D(f"{u}li",f"{u}bB",0.85)
# unit 2 / 3
for u in (2,3):
    D(f"{u}ha",f"{u}ki",0.85)
    D(f"{u}ha",f"{u}ba",0.75)
    D(f"{u}ha",f"{u}st",0.7)
    D(f"{u}li",f"{u}b1" if u==2 else f"{u}b4",0.85)
# NE bedrooms off hall
D("2ha","2b2",0.85); D("2ha","2b3",0.8); D("2ha","2b4",0.85,frac=0.6)
D("3ha","3b3",0.85); D("3ha","3b2",0.8); D("3ha","3b1",0.85,frac=0.4)

# stair doors (public -> staircase core ring)
def stair_door(core_idx, local_at, width=0.9):
    doors.append({"at":[round(float(x),2) for x in W(local_at)],"width":width,"kind":"room",
                  "_local":list(local_at),"_pair":("pub","stair%d"%core_idx)})
stair_door(3,(10.55,6.5))    # stair A east face
stair_door(4,(25.66,5.85))   # stair B west face
stair_door(5,(43.46,6.5))    # stair C west face

if __name__=="__main__":
    labels,faces,info,solids=g.assign_labels(g.walls)
    # verify each door connects intended spaces
    face_of={}
    for f,(hit,a,loc) in zip(faces,info):
        if hit: face_of[hit[0]]=f
    import shapely
    ok=True
    for d in doors:
        p=d["_local"]; r1,r2=d["_pair"]
        if r2.startswith("stair"): continue
        f1=face_of.get(r1); f2=face_of.get(r2)
        if f1 is None or f2 is None: print("MISSING FACE",r1,r2); ok=False; continue
        # probe perpendicular
        best=None
        for dx,dy in ((0.25,0),(-0.25,0),(0,0.25),(0,-0.25)):
            q=Point(g.W((p[0]+dx,p[1]+dy)))
            a=f1.covers(q); b=f2.covers(q)
            if a or b:
                if best is None: best=[a,b]
                else: best=[best[0] or a,best[1] or b]
        if best!=[True,True]:
            print("DOOR FAIL",r1,r2,p,best); ok=False
    print("doors",len(doors),"all ok" if ok else "PROBLEMS")
    out={"facade":g.FACADE,"walls":g.walls,"labels":labels,
         "doors":[{"at":d["at"],"width":d["width"],"kind":d["kind"]} for d in doors]}
    json.dump(out,open("/home/agent/work/layout.json","w"))
    print("wrote layout.json")
