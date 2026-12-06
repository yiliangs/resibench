import sys; sys.path.insert(0,'/home/agent/work/tools')
F=0.35; TD=0.25; TP=0.12
walls=[]; labels=[]; doors=[]
def W(path,t=TP): walls.append({'path':[list(p) for p in path],'thickness':t})
def L(u,v,typ,unit=None):
    d={'at':[u,v],'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def Dr(u,v,w=0.8,kind='room'): doors.append({'at':[u,v],'width':w,'kind':kind})
# ---------- parameters
yBs=-12.355; yBn=-9.125; LB=29.3
P1=-2.8
# ================= SEGMENT B =================
WB=23.95  # west wall end for B (within band)
W([(LB-0.125,yBs),(37.5,yBs)],TD)          # stair south wall / B-S north
W([(WB,yBs),(LB,yBs)],0)
W([(WB,yBn),(37.5,yBn)],TD)          # stair north wall / B-N south
W([(LB,yBs),(LB,yBn)],TD)            # landing west wall
L(30.4,-10.7,'corridor')
# B-S (unit 3, 4.5) : strip living + main
u3=3
xa=29.85; xb=31.35; xe=33.6; yS=-17.55; yT=-13.95; yBR=-15.85; yBa1=-14.05; yBa2=-16.0
W([(xe,yBs),(xe,-19.45)])                        # bedroom column wall
W([(xe,yBR),(37.5,yBR)])                         # BR1/BR2
W([(xa,yBs),(xa,-19.45)])                        # corridor west wall (W col | hall)
W([(25.65,-16.0),(xa,-16.0)])                    # BR3 north wall
W([(xb,yT),(xb,-16.1)])
W([(xa,yS),(xe,yS)])
W([(xb,yT),(xe,yT)])                             # bath north
W([(xb,-16.1),(xe,-16.1)])                       # bath south / bottom band north
W([(32.0,yS),(32.0,-19.45)])                     # wc | store
# opening between strip and living: remove wall yBs part west of LB -> redraw: handled by making it zero below
L(35.5,-17.5,'bedroom',u3); L(35.5,-14.2,'bedroom',u3); L(27.5,-17.6,'bedroom',u3)
L(30.6,-14.8,'corridor',u3); L(32.4,-15.0,'bathroom',u3); L(31.0,-18.4,'bathroom',u3); L(32.8,-18.4,'storeroom',u3)
L(27.5,-14.2,'living',u3); L(26.5,-10.8,'kitchen',u3)
Dr(30.4,yBs,0.95,'entrance')
Dr(xa,-13.4); Dr(xa,-17.0); Dr(xe,-17.0); Dr(xe,-13.3); Dr(32.4,yT); Dr(31.0,yS); Dr(32.8,yS)
# B-N (unit 0, 3.5)
u0=0
xa=29.85; xe=33.6; xc=32.04; yTn=-7.55; yC=-4.9; yBRn=-6.0
W([(23.3,P1),(37.5,P1)],TD)                      # party wall B/C
W([(xa,yBn),(xa,yC),(xe,yC)])                    # hall west + bath north/corridor top
W([(xa,yTn),(xc,yTn)])                           # bath south
W([(xc,yTn),(xc,yC)])                            # bath east
W([(xe,yBn),(xe,P1)])                            # bedroom column
W([(xe,yBRn),(37.5,yBRn)])
W([(23.9,-6.8),(xa,-6.8)],0)                     # kitchen | living
L(35.5,-7.5,'bedroom',u0); L(35.5,-4.5,'bedroom',u0); L(31.0,-8.3,'corridor',u0); L(31.0,-6.2,'bathroom',u0)
L(27.5,-8.0,'kitchen',u0); L(27.5,-4.5,'living',u0)
Dr(30.6,yBn,0.95,'entrance'); Dr(31.0,yTn); Dr(xe,-8.2); Dr(xe,-5.45); Dr(32.8,yC); Dr(xa,-8.3)
# ================= SEGMENT C =================
yCs=5.255; yCn=8.415
LCw=24.0
W([(LCw-0.125,yCs),(35.25,yCs)],TD)
W([(21.7,yCs),(LCw,yCs)],0)
W([(LCw,yCs),(LCw,yCn)],TD)
W([(21.7,yCn),(35.25,yCn)],TD)
L(27.0,6.8,'corridor')
# C-S (unit 4, 4.5) ring hall mirror of B-S
u4=4
xa=27.55; xb=29.05; xe=31.35; yT=3.7; yBa=1.45; yS=0.0; yBR=1.15; y3=1.0
W([(xe,yCs),(xe,P1)])
W([(xe,yBR),(35.25,yBR)])
W([(xa,yCs),(xa,P1)])
W([(23.3,y3),(xa,y3)])
W([(xb,yT),(xb,yBa)]); W([(xb,yT),(xe,yT)]); W([(xb,yBa),(xe,yBa)])
W([(xa,yS),(xe,yS)])
W([(29.6,yS),(29.6,P1)])
L(33.2,-1.0,'bedroom',u4); L(33.2,3.2,'bedroom',u4); L(25.5,-1.0,'bedroom',u4)
L(28.3,2.5,'corridor',u4); L(30.2,2.6,'bathroom',u4); L(28.6,-1.2,'bathroom',u4); L(30.5,-1.2,'storeroom',u4)
L(25.5,3.0,'living',u4); L(23.0,6.5,'kitchen',u4)
Dr(28.3,yCs,0.95,'entrance'); Dr(xa,2.9); Dr(xa,0.5); Dr(xe,0.55); Dr(xe,4.4); Dr(30.2,yT); Dr(28.6,yS); Dr(30.5,yS)
# C-N (unit 1, 3.5) mirror of B-N
u1=1
P2=14.75
xa=27.55; xe=31.35; xc=29.8; yTn=10.0; yC=12.65; yBRn=11.66
W([(21.65,P2),(35.25,P2)],TD)
W([(xa,yCn),(xa,yC),(xe,yC)])
W([(xa,yTn),(xc,yTn)]); W([(xc,yTn),(xc,yC)])
W([(xe,yCn),(xe,P2)])
W([(xe,yBRn),(35.25,yBRn)])
W([(23.0,10.6),(xa,10.6)],0)
L(33.2,10.0,'bedroom',u1); L(33.2,13.3,'bedroom',u1); L(30.5,9.3,'corridor',u1); L(28.6,11.3,'bathroom',u1)
L(25.5,9.5,'kitchen',u1); L(25.5,13.0,'living',u1)
Dr(28.3,yCn,0.95,'entrance'); Dr(28.6,yTn); Dr(xe,9.3); Dr(xe,12.2); Dr(30.5,yC); Dr(xa,9.3)
# ================= SEGMENT A =================
LA=29.3; yAs=22.465; yL=27.0
W([(LA-0.125,yAs),(37.5,yAs)],TD)
ys1=23.15; ys2=24.65
W([(LA,yAs),(LA,ys1)],TD); W([(LA,ys2),(LA,yL)],TD)
W([(LA-0.125,yL),(37.5,yL)],TD)
W([(32.73,23.7),(32.73,25.51)],0.22); W([(34.325,23.7),(34.325,25.51)],0.24); W([(32.6,23.855),(34.45,23.855)],0.22)
L(30.4,24.0,'corridor')
# A-S (unit 5, 4.5)
u5=5
W([(23.95,ys1),(LA+0.125,ys1)],TD); W([(23.95,ys2),(LA+0.125,ys2)],TD)

xa=29.85; xe=33.6; xc=32.04; yT=20.8; yC=17.9; yBR=18.95
W([(25.6,20.2),(xa,20.2)])
W([(xa,yT),(xc,yT)])
W([(xa,20.2),(xa,yAs)])
W([(xa,yT),(xa,16.5),(xe,16.5)])
W([(xa,yC),(xc,yC)])
W([(xc,yT),(xc,16.5)])
W([(xe,yAs),(xe,P2+0.1)])
W([(xe,yBR),(37.5,yBR)])
W([(23.95,17.4),(27.3,17.4),(27.3,14.7)],0)
L(35.5,17.0,'bedroom',u5); L(35.5,20.5,'bedroom',u5); L(27.5,21.8,'bedroom',u5)
L(31.5,21.6,'corridor',u5); L(30.9,19.3,'bathroom',u5); L(27.0,18.5,'living',u5); L(26.0,16.2,'kitchen',u5)
Dr(30.4,yAs,0.95,'entrance'); Dr(xa,21.55); Dr(30.9,yT); Dr(xe,21.6); Dr(xe,18.42); Dr(32.8,16.5); Dr(xc,17.2)
L(30.9,17.2,'bathroom',u5)
# A-N (unit 2, 3.5)
u2=2
xh=29.85; xbB=34.65; yH=29.25; xbr=33.25
W([(xh,yL),(xh,32.8)])
W([(xh,yH),(37.5,yH)])
W([(xbB,yL),(xbB,yH)])
W([(xbr,yH),(xbr,32.8)])
W([(23.95,26.6),(LA,26.6)],0)
L(35.5,31.0,'bedroom',u2); L(31.5,31.0,'bedroom',u2); L(32.0,28.2,'corridor',u2); L(36.0,28.2,'bathroom',u2)
L(27.5,30.0,'living',u2); L(26.5,25.8,'kitchen',u2)
Dr(31.0,yL,0.95,'entrance'); Dr(xbB,28.2); Dr(33.9,yH); Dr(31.5,yH); Dr(xh,28.2)
