import sys; sys.path.insert(0,'/home/agent/tools')
from build import *
L,B,R=LF.g,BF.g,RF.g
T=0.25
# ---- left lobby
LW_N=L(-1.75,2.105); LW_S=L(-1.75,-2.0)
SB=inter(L(-1.75,-2.0),L(5,-2.0),B(10,17.1),B(14,17.1))
SE=B(14.425,17.1)
# A/B party + lobby west wall, from lobby south to top facade
WF([LW_S,LW_N,L(-1.75,8)],T,s=False,e=True)
# lobby south wall
W([LW_S,SB,SE],T)
# C west wall full depth
WF([B(14.425,10),B(14.425,20)],T)
# B side core chain (offset from elevator W corner etc.)
chain=[(11.86,17.13),(13.43,18.18),(13.61,18.3),(14.77,19.07),(14.95,19.19),(15.85,19.01),(15.89,19.12),(16.38,21.53)]
oc=offchain(chain,-0.125)
print('oc',oc)
W([LW_N]+oc,T)
# ---- right
RSB=inter(B(30,12.8),B(36,12.8),R(-5,-1.725),R(0,-1.725))
print('RSB',RSB, RF.l(*RSB))
W([B(34.495,12.8),RSB,R(0.125,-1.725)],T)
WF([B(34.495,10),B(34.495,12.8)],T,s=True,e=False)
chainR=[(36.84,7.43),(37.25,9.44),(37.28,9.61),(37.59,11.13),(38.17,11.5),(38.24,11.75),(36.91,13.75)]
ocR=offchain(chainR,0.125)
print('ocR',ocR)
W([B(34.495,12.8)]+ocR,T)
# E west wall along stair E face
WF([R(0.125,-1.725),R(0.125,5)],T,s=False,e=True)
# E/F split
split=-5.7
W([R(0.125,-1.725),R(0.125,split)],T)
WF([R(0.125,split),R(5,split)],T,s=False,e=True)
# C/D
WF([B(23.65,10),B(23.65,20)],T)
Lab(L(-4,5),'living',3); Lab(L(2,6),'living',0); Lab(B(19,15),'living',1)
Lab(L(-0.8,0),'corridor'); Lab(B(29,15),'living',4); Lab(R(4,0),'living',2); Lab(R(4,-8),'living',5)
Lab(B(35.5,13.7),'corridor')
save()
# gap fills
W([((14.52+14.69)/2,(16.52+16.63)/2),((13.43+13.61)/2,(18.18+18.3)/2)],0.22)
W([((37.25+37.28)/2,(9.44+9.61)/2),((39.13+39.71)/2,(9.05+9.12)/2)],0.2)
save()
