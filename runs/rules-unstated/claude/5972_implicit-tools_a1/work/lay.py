from tools import *
walls=[];labels=[];doors=[]
def W(path,t=0.12): walls.append({'path':path,'thickness':t})
def Lb(at,typ,u=None):
    l={'at':at,'type':typ}
    if u is not None: l['unit']=u
    labels.append(l)
def D(at,w=0.85,kind='room'): doors.append({'at':at,'width':w,'kind':kind})
X0,X1=5,27  # beyond facade, clipped
T=0.25
# ---------- Unit 1 (S) ----------
u=1
W([[X0,7.785],[18.365,7.785],[18.365,4.85]],T)
W([[18.365,7.285],[X1,7.285]],T)
W([[X0,3.33],[20.23,3.33]])
W([[20.23,3.33],[X1,3.33]],0)
W([[14.40,3.33],[14.40,7.785]])
W([[15.43,-3],[15.43,3.33]])
W([[18.63,-3],[18.63,3.33]])
W([[16.23,4.85],[20.23,4.85]])
W([[16.23,4.85],[16.23,7.785]])
W([[20.23,3.33],[20.23,7.285]])
Lb([13.5,1.0],'bedroom',u);Lb([17,1.0],'bedroom',u);Lb([21,0.5],'living',u)
Lb([21.8,5.5],'kitchen',u);Lb([12.8,5.5],'bedroom',u);Lb([15.3,6],'corridor',u)
Lb([17.2,6.2],'bathroom',u);Lb([19.3,6.0],'bathroom',u)
D([15.38,7.785],1.0,'entrance');D([14.40,5.6]);D([14.95,3.33],0.8);D([16.9,3.33]);D([17.2,4.85],0.8);D([19.3,4.85],0.8);D([19.5,3.33],0.9)
# ---------- V1 ----------
Lb([14.5,9.0],'corridor')
