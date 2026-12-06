import json,math
d=json.load(open('/home/agent/work/input.json'))
a=math.atan2(-2.08,12.96)
ca,sa=math.cos(a),math.sin(a)
def to_orig(x,y):
    return [round(x*ca-y*sa,2), round(x*sa+y*ca,2)]
walls=[];labels=[];doors=[]
def W(pts,t): walls.append({"path":[to_orig(*p) for p in pts],"thickness":t})
def L(p,typ,unit=None):
    e={"at":to_orig(*p),"type":typ}
    if unit is not None: e["unit"]=unit
    labels.append(e)
def D(p,w,kind="room"): doors.append({"at":to_orig(*p),"width":w,"kind":kind})

XW=0.7; XE=13.6; FAR=10.9
def unit(u,ref,s):
    Y=lambda dd: ref+s*dd
    w=lambda pts,t: W([(x,Y(dd)) for x,dd in pts],t)
    l=lambda x,dd,typ: L((x,Y(dd)),typ,u)
    dr=lambda x,dd,wd,k="room": D((x,Y(dd)),wd,k)
    w([(XW,3.9),(4.8,3.9)],0.12)
    w([(4.8,0.0),(4.8,7.45)],0.12)
    w([(4.8,7.45),(4.8,FAR)],0)
    w([(4.8,7.45),(7.6,7.45)],0.12)
    w([(7.6,7.45),(9.1,7.45)],0)
    w([(9.1,7.45),(10.2,7.45)],0.12)
    w([(10.2,7.45),(XE,7.45)],0.2)
    w([(7.6,1.355),(7.6,2.65)],0.12)
    w([(7.6,5.2),(7.6,7.45)],0.12)
    w([(4.8,2.65),(7.6,2.65)],0.1)
    w([(6.55,0.0),(6.55,2.65)],0.1)
    w([(4.8,5.2),(7.6,5.2)],0.1)
    w([(9.1,1.355),(9.1,7.45)],0.12)
    w([(9.1,4.45),(XE,4.45)],0.12)
    w([(10.2,7.45),(10.2,FAR)],0.2)
    w([(8.0,7.38),(8.0,FAR)],0)
    w([(5.65,10.69),(7.7,10.69)],0.3)  # shaft stub
    l(2.8,6.5,"living"); l(5.8,9.3,"kitchen"); l(9.1,9.3,"dining")
    l(12.0,9.2,"balcony"); l(2.8,1.9,"bedroom"); l(11.3,2.9,"bedroom")
    l(11.3,5.9,"bedroom"); l(8.35,4.0,"corridor"); l(5.7,1.3,"bathroom")
    l(7.07,1.3,"storeroom"); l(6.2,6.3,"bathroom")
    dr(8.45,1.355,0.95,"entrance")
    dr(7.6,2.0,0.8); dr(5.65,2.65,0.8); dr(4.8,3.3,0.85); dr(4.8,4.55,0.9)
    dr(6.2,5.2,0.8); dr(9.1,3.0,0.85); dr(9.1,5.9,0.85); dr(10.2,9.1,0.9)

def half(ref,stair_x0,ucodes):
    # demising + landing
    W([(XW,ref),(7.6,ref)],0.3)
    W([(14.6,ref-1.355),(7.6,ref-1.355),(7.6,ref+1.355),(14.6,ref+1.355)],0.2)
    L(((7.7+stair_x0)/2,ref),"corridor")
    unit(ucodes[0],ref,-1); unit(ucodes[1],ref,+1)
half(13.335,9.363,(0,1))
half(35.185,9.38,(2,3))
W([(XW,24.265),(XE,24.265)],0.3)
out={"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
