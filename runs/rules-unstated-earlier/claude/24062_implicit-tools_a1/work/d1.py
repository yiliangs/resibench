from tool import *
import sys
Yl=float(sys.argv[1]) if len(sys.argv)>1 else 16.8
Yr=float(sys.argv[2]) if len(sys.argv)>2 else 16.8
T=0.12; DT=0.25; CT=0.3
W=[]; Lb=[]; Dr=[]
def w(path,t=T): W.append({'path':path,'thickness':t})
def lab(at,t,u=None):
    d={'at':at,'type':t}
    if u is not None: d['unit']=u
    Lb.append(d)
def door(at,wd=0.8,k='room'): Dr.append({'at':at,'width':wd,'kind':k})
# --- corridor ring
w([(6.7,10.0),(6.7,20.29)],CT)
w([(6.7,11.0),(8.62,11.0),(8.62,9.66),(10.34,9.66),(10.34,11.0),(12.45,11.0)],CT)
w([(12.45,10.0),(12.45,20.29)],CT)
w([(6.7,20.29),(7.95,20.29),(7.95,21.54),(11.0,21.54),(11.0,20.29),(12.45,20.29)],CT)
lab((7.4,15.5),'corridor')
# demising
w([(9.48,1.35),(9.48,9.66)],DT)
w([(9.5,21.54),(9.5,29.24)],DT)
w([(2.06,Yl),(6.7,Yl)],DT)
w([(12.45,Yr),(16.89,Yr)],DT)

# ===== BL unit 0
u=0
w([(1.16,4.2),(9.48,4.2)])          # bedroom row top
w([(5.25,0.15),(5.25,4.2)])          # bed1/bed2
w([(4.25,4.2),(4.25,10.0)])          # spine left
w([(1.16,6.55),(2.95,6.55)],0.15)    # shaft stub
w([(2.06,7.6),(4.25,7.6)])           # bed3/kitchen
w([(6.3,4.2),(6.3,8.4)])             # spine right
w([(6.3,7.0),(9.48,7.0)])            # bath/store
w([(6.3,8.4),(9.48,8.4)])            # store/hall band
w([(4.25,10.0),(6.7,10.0)])          # living/hall
w([(2.06,10.0),(4.25,10.0)],0)       # kitchen open
lab((3,2),'bedroom',u); lab((7.5,2.8),'bedroom',u); lab((3,5.5),'bedroom',u)
lab((3,9),'kitchen',u); lab((4.5,13),'living',u); lab((5.3,6),'corridor',u)
lab((7.8,5.5),'bathroom',u); lab((7.8,7.7),'storeroom',u)
door((7.65,11.0),1.0,'entrance')
door((4.75,4.2)); door((5.8,4.2)); door((4.25,5.8)); door((6.3,5.6)); door((7.5,8.4)); door((5.3,10.0),0.9)

# ===== TL unit 2
u=2
w([(2.06,20.0),(6.7,20.0)])          # bedA top
w([(4.9,20.0),(4.9,25.4)])           # spine left
w([(2.06,22.0),(4.9,22.0)])          # bath/bedB
w([(1.16,25.4),(6.4,25.4)])          # bedB/living
w([(6.4,21.54),(6.4,29.24)],0)        # living/kitchen open (zero) -- adjusted below
w([(6.4,21.54),(6.4,25.4)])          # spine right
w([(6.4,24.0),(9.5,24.0)])           # wc/kitchen
lab((4,18.5),'bedroom',u); lab((3.5,21),'bathroom',u); lab((3.2,24),'bedroom',u)
lab((3.5,27.5),'living',u); lab((8,27),'kitchen',u); lab((8,22.8),'bathroom',u)
lab((5.6,23),'corridor',u)
door((7.32,20.29),0.9,'entrance')
door((5.6,20.0)); door((4.9,21.0)); door((4.9,24.0)); door((5.6,25.4),0.9); door((6.4,22.8)); door((6.4,24.7))
D={'facade':0.3,'walls':W,'labels':Lb,'doors':Dr}
if __name__=='__main__':
    report(D); png(D)
