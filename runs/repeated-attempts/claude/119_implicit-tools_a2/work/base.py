import sys; sys.path.insert(0,'/home/agent/tools')
from build import *
L,B,R=LF.g,BF.g,RF.g
T=0.25; TC=0.3
def extend_to(a,b,q1,q2):
    # replace b: intersection of line a-b with line q1-q2
    return inter(a,b,q1,q2)
# ---------- LEFT core
LW_N=L(-1.75,2.1); LW_S=L(-1.75,-2.0)
SB=inter(L(-1.75,-2.0),L(5,-2.0),B(10,17.1),B(14,17.1))
chainL=[(11.86,17.13),(13.43,18.18),(13.61,18.3),(14.77,19.07),(14.95,19.19),(15.85,19.01),(15.89,19.12),(16.29,21.1),
        (16.1,21.26),(15.9,21.56),(16.2,21.77),(16.25,21.8),(16.75,22.13),(17.09,21.6),(18.86,21.03),(18.54,19.37),(17.81,15.79)]
ocL=offchain(chainL,TC/2)
ocL[0]=inter(ocL[0],ocL[1],L(-1.75,0),L(-1.75,3))
ocL[-1]=inter(ocL[-2],ocL[-1],B(10,17.1),B(14,17.1))
LSE=ocL[-1]
W(ocL,TC)
# A/B party + lobby west wall
WF([LW_S,ocL[0],L(-1.75,8)],T,s=False,e=True)
W([LW_S,SB,LSE],T)
# C west wall below lobby down to facade
cw=BF.l(*LSE)[0]
WF([LSE,B(cw,12)],T,s=False,e=True)
# gap fill elevator/arm
W([((14.52+14.69)/2,(16.52+16.63)/2),((13.43+13.61)/2,(18.18+18.3)/2)],0.19)
# ---------- RIGHT core
RLS=-2.5
DTOP=17.4
DLU=32.4
chainR=[(37.28,9.61),(37.59,11.13),(38.17,11.5),(38.17,11.51),(38.32,11.6),(38.32,11.61),(38.33,11.61),(38.24,11.75),(38.23,11.74),(37.27,13.2),(36.96,13.35),(36.57,13.44),
        (36.64,13.82),(36.78,14.47),(37.38,14.35),(37.4,14.3),(39.04,15.12),(40.01,13.63),(40.03,13.64),(42.02,10.66)]
ocR=offchain(chainR,TC/2)
ocR[0]=inter(ocR[0],ocR[1],B(30,DTOP),B(36,DTOP))
ocR[-1]=inter(ocR[-2],ocR[-1],R(-5,RLS),R(0,RLS))
W(ocR,TC)
RSE=ocR[-1]
RSW=B(DLU,12.8)
RSB=inter(B(30,12.8),B(36,12.8),R(-5,RLS),R(0,RLS))
W([RSW,RSB,RSE],T)
W([RSW,B(DLU,DTOP),ocR[0]],T)
W([(37.265,9.525),(39.13,9.144)],0.16)

# shaft ring in right wing
ring(CORES[4],0.125,0.25)
