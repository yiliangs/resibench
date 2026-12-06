import math, json
from shapely.geometry import Polygon, LineString, Point
from frame import OF, CF, OUTLINE, CORES, to_frame, from_frame
from engine import regions, assign, report
from draw_plate import draw

FAC=0.3
TW=0.12   # internal partition
TWB=0.2   # envelope / demising
# envelope params (frame U,V)
P=dict(CL=8.3,CR=9.7,V1=7.43,V2=11.63,V3=13.85,V4=25.4,V5=31.95)

def build(P):
    CL,CR=P['CL'],P['CR']; V1,V2,V3,V4,V5=P['V1'],P['V2'],P['V3'],P['V4'],P['V5']
    walls=[];labels=[];doors=[]
    def W(path,t): walls.append({'path':path,'thickness':t})
    def L(at,t,u=None):
        d={'at':at,'type':t}
        if u is not None:d['unit']=u
        labels.append(d)
    def D(at,w,kind): doors.append({'at':at,'width':w,'kind':kind})
    # ---- envelope / corridor ----
    W([[0.0,V1],[20.2,V1]],TWB)
    W([[0.0,V2],[CL,V2]],TWB)
    W([[CL,V2],[CL,V4]],TWB)
    W([[CR,V3],[CR,V4]],TWB)
    W([[CR,V3],[17.9,V3]],TWB)
    W([[0.0,V4],[CL,V4]],TWB)
    W([[CR,V4],[20.2,V4]],TWB)
    W([[2.0,V5],[23.0,V5]],TWB)
    L([5,9.2],'corridor')   # single connected public corridor (lobbies + connector)

    # ================= UNIT 1 (bottom, 4.5) =================
    hb=4.3; ht=5.4   # hall band V hb..ht ; top services ht..V1
    W([[-1,hb],[24,hb]],TW)             # bottom rooms / hall
    W([[-1,ht],[11,ht]],TW); W([[13,ht],[24,ht]],TW)   # hall/services (gap 11-13 stub)
    for u in [6.5,10.2,13.5]: W([[u,0.0],[u,hb]],TW)   # bottom room dividers
    for u in [5.0,8.0,11.0,13.0,16.4]: W([[u,ht],[u,V1+0.2]],TW)
    L([3.4,2.3],'living',1); L([8.3,2.3],'bedroom',1); L([11.8,2.3],'bedroom',1); L([16.3,3.3],'bedroom',1)
    L([10,4.85],'corridor',1)
    L([2.6,6.4],'kitchen',1); L([6.5,6.4],'bathroom',1); L([9.5,6.4],'storeroom',1)
    L([14.7,6.4],'bathroom',1); L([18,6.4],'storeroom',1)
    D([12,V1],1.0,'entrance')
    for u in [3.4,8.3,11.8,16.3]: D([u,hb],0.85,'room')
    for u in [2.6,6.5,9.5,14.7,18]: D([u,ht],0.8,'room')

    # ================= UNIT 0 (mid-left, 3.5) =================
    spL=4.3; spR=5.6   # hall spine U spL..spR
    W([[spL,V2-0.2],[spL,V4+0.2]],TW); W([[spR,V2-0.2],[spR,V4+0.2]],TW)
    for v in [16.0,20.5]: W([[-1,v],[spL,v]],TW)      # left rooms
    for v in [15.0,19.0]: W([[spR,v],[CL+0.2,v]],TW)  # right services
    L([2.1,13.5],'living',0); L([2.1,18.2],'bedroom',0); L([2.8,23.0],'bedroom',0)
    L([4.95,19],'corridor',0)
    L([7.0,13.0],'kitchen',0); L([7.0,17.0],'bathroom',0); L([7.0,22.2],'storeroom',0)
    D([4.95,V2],1.0,'entrance')
    for v in [13.5,18.2,23.0]: D([spL,v],0.85,'room')
    for v in [13.0,17.0,22.2]: D([spR,v],0.8,'room')

    # ================= UNIT 3 (mid-right, 3.5) =================
    hband=15.2; sL=12.0; sR=13.5
    W([[CR-0.2,hband],[sL,hband]],TW); W([[sR,hband],[24,hband]],TW)  # gap sL..sR spine
    W([[sL,hband],[sL,V4+0.2]],TW); W([[sR,hband],[sR,V4+0.2]],TW)
    for v in [17.8,20.5]: W([[sR,v],[24,v]],TW)    # right facade rooms
    for v in [18.5,21.5]: W([[CR-0.2,v],[sL,v]],TW) # left services
    L([10.5,14.4],'corridor',3)
    L([16.5,23.0],'living',3); L([16.0,19.2],'bedroom',3); L([15.8,16.5],'bedroom',3)
    L([10.8,16.8],'kitchen',3); L([10.8,20.0],'bathroom',3); L([10.8,23.5],'storeroom',3)
    D([10,V3],1.0,'entrance')
    for v in [16.5,19.2,23.0]: D([sR,v],0.85,'room')
    for v in [16.8,20.0,23.5]: D([sL,v],0.8,'room')

    # ================= UNIT 2 (top, 4.5) =================
    h2b=33.8; h2t=35.2
    W([[-1,h2b],[11,h2b]],TW); W([[13,h2b],[24,h2b]],TW)  # services/hall (gap 11-13 stub)
    W([[-1,h2t],[17,h2t]],TW)                              # hall/top rooms (left of 17)
    for u in [9.0,13.0]: W([[u,h2t],[u,40.2]],TW)         # top rooms
    W([[17.0,h2b],[17.0,40.2]],TW)                        # bedroom3 left wall (full)
    for u in [8.0,11.0,13.0]: W([[u,V5-0.2],[u,h2b]],TW)
    L([6,37.2],'living',2); L([11,37.2],'bedroom',2); L([15,37.2],'bedroom',2); L([19.5,35.0],'bedroom',2)
    L([10,34.5],'corridor',2)
    L([5.7,32.9],'kitchen',2); L([9.5,32.9],'bathroom',2); L([16,32.9],'storeroom',2)
    D([12,V5],1.0,'entrance')
    for u in [6,11,15]: D([u,h2t],0.85,'room')
    D([17,34.5],0.85,'room')                              # bedroom3 -> hall
    for u in [5.7,9.5,15]: D([u,h2b],0.8,'room')
    return walls,labels,doors

if __name__=='__main__':
    walls,labels,doors=build(P)
    print("ROOM AREAS:")
    ua,regs,asg,unused=report(OF,FAC,walls,CF,labels)
    print("TARGETS: u0=92 u1=117 u2=117 u3=93")
    draw('/home/agent/work/rooms.png',walls=walls,labels=labels,doors=doors)
    print("rendered rooms.png")
