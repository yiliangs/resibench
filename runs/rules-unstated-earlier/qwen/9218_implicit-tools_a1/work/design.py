import json, math

TH = 22.13
FAC = 0.30

def fwd(pts):
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    return [[round(x*c - y*s, 2), round(x*s + y*c, 2)] for x, y in pts]
def fpt(p): return fwd([p])[0]

U1E = 17.00
CW  = 18.43
CE  = 23.04
CS  = 5.26
CN  = 9.70
AS_ = 11.47
AN  = 13.70
VW  = 9.60
VW2 = 9.84
BE  = 27.79
BS  = -5.06
BN  = 24.03
BW  = 13.05
X1  = 14.30      # unit1 col split
X0  = 24.30      # unit0 A-east hall spine

W=[]; L=[]; D=[]
def w(p,t): W.append((p,t))
def lb(p,t,u=None): L.append((p,t,u))
def dr(p,wd,k): D.append((p,wd,k))

# demising / core
w([[U1E,BS],[U1E,AS_]],0.20)
w([[VW2,AS_],[U1E,AS_]],0.20)
w([[CE,AS_],[24.57,AS_]],0.20)
w([[CE,11.00],[BE,11.00]],0.20)       # unit0 A-east top | corridor
w([[CE,2.05],[CE,AS_]],0.20)
w([[CW,CS],[CE,CS]],0.20)
w([[CW,2.05],[CW,CS]],0.20)
w([[U1E,2.05],[CW,2.05]],0.20)        # unit0 B-east | corridor arm
w([[VW2,AN],[24.57,AN]],0.20)

# public corridor (single connected space)
lb([12.0,12.6],'corridor')

# unit1 (3.5, unit index 1)
w([[X1,2.05],[X1,AS_]],0.12)
w([[VW,7.30],[X1,7.30]],0.12)
w([[VW,4.50],[X1,4.50]],0.12)
w([[X1,9.60],[U1E,9.60]],0.12)
w([[BW,0.40],[U1E,0.40]],0.12)
w([[BW,2.05],[X1,2.05]],0.12)         # kitchen | hall-ext
w([[VW,6.71],[VW,9.51]],0.12)
lb([11.8,9.6],'living',1)
lb([8.95,8.1],'balcony',1)
lb([11.8,5.9],'bedroom',1)
lb([11.8,3.2],'kitchen',1)
lb([15.6,5.8],'corridor',1)
lb([15.6,10.5],'bathroom',1)
lb([15.0,-2.3],'bedroom',1)
dr([11.8,AS_],1.0,'entrance')
dr([X1,8.5],0.8,'room')
dr([VW,8.1],0.9,'room')
dr([X1,5.9],0.8,'room')
dr([X1,3.2],0.8,'room')
dr([15.6,9.60],0.8,'room')
dr([15.0,0.40],0.8,'room')

# unit0 (4.5, unit index 0)
w([[21.00,BS],[21.00,2.05]],0.20)
w([[U1E,-0.50],[BE,-0.50]],0.20)
w([[20.20,2.05],[20.20,CS]],0.20)
w([[20.20,2.05],[BE,2.05]],0.20)      # bath/rooms | hall/kitchen
w([[X0,2.05],[X0,11.00]],0.20)        # A-east hall spine | rooms
w([[X0,7.30],[BE,7.30]],0.20)
w([[X0,3.80],[BE,3.80]],0.20)
lb([24.4,-2.8],'living',0)
lb([24.4,0.8],'kitchen',0)
lb([19.0,-2.8],'bedroom',0)
lb([19.0,0.8],'corridor',0)
lb([21.6,3.6],'bathroom',0)
lb([23.6,6.5],'corridor',0)           # A-east hall spine
lb([26.0,9.2],'bedroom',0)
lb([26.0,5.5],'bedroom',0)
lb([26.0,2.9],'bathroom',0)
dr([CW,3.6],1.0,'entrance')
dr([19.0,-0.50],0.8,'room')
dr([24.4,-0.50],0.8,'room')
dr([21.00,-2.8],0.8,'room')
dr([20.20,3.6],0.8,'room')
dr([21.00,0.8],0.8,'room')
dr([23.6,2.05],0.8,'room')
dr([X0,9.2],0.8,'room')
dr([X0,5.5],0.8,'room')
dr([X0,2.9],0.8,'room')

# unit2 (5.5, unit index 2)
w([[VW2,19.50],[24.57,19.50]],0.12)
w([[13.60,19.50],[13.60,BN]],0.12)
w([[17.40,19.50],[17.40,BN]],0.12)
w([[21.00,19.50],[21.00,BN]],0.12)
w([[VW2,16.30],[24.57,16.30]],0.12)
w([[20.00,16.30],[20.00,19.50]],0.12) # living | hall
w([[16.50,AN],[16.50,16.30]],0.12)    # kitchen | bath
w([[19.00,AN],[19.00,16.30]],0.12)    # bath | storage
w([[21.00,AN],[21.00,16.30]],0.12)    # storage | hall-ext
lb([11.7,21.7],'bedroom',2)
lb([15.5,21.7],'bedroom',2)
lb([19.2,21.7],'bedroom',2)
lb([22.8,21.7],'bedroom',2)
lb([14.0,17.9],'living',2)
lb([22.3,17.9],'corridor',2)
lb([13.0,15.0],'kitchen',2)
lb([17.7,15.0],'bathroom',2)
lb([20.0,15.0],'storeroom',2)
lb([22.8,15.0],'corridor',2)
dr([22.8,AN],1.0,'entrance')
dr([22.8,16.30],0.8,'room')
dr([22.8,19.50],0.8,'room')
dr([20.5,19.50],0.8,'room')
dr([20.00,17.9],0.8,'room')
dr([11.7,19.50],0.8,'room')
dr([15.5,19.50],0.8,'room')
dr([12.0,16.30],0.8,'room')
dr([16.50,15.0],0.8,'room')
dr([19.00,15.0],0.8,'room')
dr([21.00,15.0],0.8,'room')

out={'facade':FAC,
 'walls':[{'path':fwd(p),'thickness':t} for p,t in W],
 'labels':[{'at':fpt(p),'type':t,**({'unit':u} if u is not None else {})} for p,t,u in L],
 'doors':[{'at':fpt(p),'width':wd,'kind':k} for p,wd,k in D]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote',len(W),'walls',len(L),'labels',len(D),'doors')
