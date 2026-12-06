import sys,json; sys.path.insert(0,'/home/agent/work/tools')
from geo import *
F=0.45; D=0.25; I=0.12
W=[]
def w(path,t): W.append({'path':path,'thickness':t})
# core / demising
w([[4.675,9.7],[4.675,16.75]],D)          # core west / landing west
w([[4.55,9.695],[7.37,9.695]],D)          # core south
w([[7.37,5.5],[7.37,16.8]],D)             # core east / demising
# west unit (1)
w([[2.48,7.34],[2.48,16.75]],I)           # hall west wall
w([[-1.85,13.25],[2.48,13.25]],I)
w([[-1.85,11.0],[2.48,11.0]],I)
w([[-0.16,11.0],[-0.16,13.25]],I)
w([[-1.85,7.34],[2.48,7.34]],I)
w([[2.48,9.7],[4.675,9.7]],I)             # hall/living
w([[4.675,9.7],[4.675,7.0],[7.37,7.0]],0) # kitchen open
# east unit (0)
w([[7.37,15.56],[16.85,15.56]],I)
w([[12.0,15.56],[12.0,18.75]],I)
w([[13.56,11.1],[13.56,15.56]],I)
w([[13.56,11.1],[16.85,11.1]],I)
w([[7.37,14.04],[11.83,14.04]],I)
w([[7.37,11.84],[13.56,11.84]],I)
w([[10.03,11.84],[10.03,14.04]],I)
w([[11.83,11.84],[11.83,14.04]],I)
w([[10.03,11.84],[10.03,9.3],[7.37,9.3]],0) # kitchen open
L=[]
def l(p,t,u=None):
    d={'at':p,'type':t}
    if u is not None: d['unit']=u
    L.append(d)
l([6.0,15.4],'corridor')
l([0.4,14.8],'bedroom',1); l([1.1,12.1],'bathroom',1); l([-0.9,12.1],'storeroom',1)
l([0.4,9.0],'bedroom',1); l([3.5,13.0],'corridor',1); l([2.0,6.0],'living',1); l([5.9,8.3],'kitchen',1)
l([9.7,17.0],'bedroom',0); l([14.3,17.0],'bedroom',0); l([15.1,13.3],'bedroom',0)
l([8.7,12.9],'bathroom',0); l([10.9,12.9],'bathroom',0); l([10.0,14.8],'corridor',0)
l([12.0,8.5],'living',0); l([8.7,10.5],'kitchen',0)
Dr=[]
def d(p,wd,k='room'): Dr.append({'at':p,'width':wd,'kind':k})
d([4.675,15.2],0.95,'entrance'); d([7.37,14.95],0.95,'entrance')
d([2.48,14.0],0.8); d([2.48,12.1],0.8); d([-0.9,13.25],0.7); d([2.48,10.4],0.8); d([3.5,9.7],0.9)
d([9.0,15.56],0.8); d([12.8,15.56],0.8); d([13.56,14.8],0.8); d([8.7,14.04],0.8); d([10.9,14.04],0.7); d([12.7,11.84],0.9)
def g(p): return to_glob(p)
out={'facade':F,
 'walls':[{'path':[g(p) for p in x['path']],'thickness':x['thickness']} for x in W],
 'labels':[dict(x,at=g(x['at'])) for x in L],
 'doors':[dict(x,at=g(x['at'])) for x in Dr]}
json.dump(out,open('/home/agent/work/layout.json','w'))
