from conv import *
import sys
yS,xE,xS,xN,yN=[float(v) for v in sys.argv[1:6]]
D=0.25
cx0,cx1,cy0,cy1=10.44,15.36,10.72,20.57
o=D/2+0.01
W=[]
def w(p,t=D): W.append({'path':p,'thickness':t})
xW=9.0
w([[1.26,yS],[24.53,yS]])           # south band top
w([[xS,1.77],[xS,yS]])
# W unit: notch
w([[xW,yS],[xW,cy0+o],[cx0-o,cy0+o],[cx0-o,cy1+o]])
w([[1.26,20.55],[cx0-o,20.55]])
w([[cx0-o,cy1+o],[cx0-o,yN],[xE,yN]])
w([[xN,yN],[xN,29.51]])
w([[xE,yS],[xE,yN]])
w([[xE,20.55],[26.41,20.55]])
L={'facade':0.3,'walls':W,'labels':[
 {'at':[5,5],'type':'living','unit':4},{'at':[20,5],'type':'living','unit':5},
 {'at':[5,15],'type':'living','unit':3},{'at':[20,15],'type':'living','unit':2},
 {'at':[5,25],'type':'living','unit':0},{'at':[20,25],'type':'living','unit':1},
 {'at':[16,15],'type':'corridor'}]}
report(L)
