from tool import *
import sys
args=[float(a) for a in sys.argv[1:]]
Yl=args[0] if len(args)>0 else 16.1
Yr=args[1] if len(args)>1 else 17.2
XT=args[2] if len(args)>2 else 9.0
T=0.12; DT=0.25; CT=0.3
W=[]; Lb=[]; Dr=[]
def w(path,t=T): W.append({'path':path,'thickness':t})
def lab(at,t,u=None):
    d={'at':at,'type':t}
    if u is not None: d['unit']=u
    Lb.append(d)
def door(at,wd=0.8,k='room'): Dr.append({'at':at,'width':wd,'kind':k})
# --- corridor ring
w([(6.7,7.6),(6.7,20.29)],CT)
w([(6.7,9.66),(12.55,9.66)],CT)
w([(12.55,7.6),(12.55,20.29)],CT)
w([(6.7,20.29),(7.95,20.29),(7.95,21.54),(11.0,21.54),(11.0,20.29),(12.55,20.29)],CT)
lab((7.4,15.5),'corridor')
# demising
w([(9.48,1.35),(9.48,9.66)],DT)
w([(XT,21.54),(XT,29.24)],DT)
w([(2.06,Yl),(6.7,Yl)],DT)
w([(12.55,Yr),(16.89,Yr)],DT)

# ===== BL unit 0
u=0
w([(1.16,3.3),(4.6,3.3)])            # bed1/bed3
w([(1.16,6.55),(4.6,6.55)],0.2)     # bed3/kitchen (covers shaft)
w([(4.6,0.15),(4.6,10.91)])          # spine left
w([(4.6,1.9),(6.0,1.9)])             # wc top
w([(6.0,0.15),(6.0,7.6)])            # spine right
w([(6.0,5.0),(9.48,5.0)])            # bed2/bath
w([(6.0,7.6),(9.48,7.6)])            # bath/store
w([(4.6,10.91),(6.7,10.91)])         # hall/living
w([(2.06,10.91),(4.6,10.91)],0)      # kitchen/living open
lab((3,1.8),'bedroom',u); lab((3,5),'bedroom',u); lab((7.7,3.3),'bedroom',u)
lab((3.4,8.7),'kitchen',u); lab((4.4,13.5),'living',u); lab((5.3,5),'corridor',u)
lab((5.3,1.0),'bathroom',u); lab((7.7,6.3),'bathroom',u); lab((8,8.6),'storeroom',u)
door((6.7,10.33),1.0,'entrance')
door((4.6,2.6)); door((4.6,5.0)); door((4.6,8.2)); door((5.3,1.9),0.7); door((6.0,4.3)); door((6.0,6.3)); door((6.7,8.6),0.8); door((5.6,10.91),0.9)

# ===== BR unit 1
u=1
w([(14.0,4.3),(17.81,4.3)])           # bed1/bed3
w([(14.0,7.4),(16.89,7.4)])           # bed3/kitchen
w([(14.0,1.15),(14.0,10.91)])         # spine right
w([(12.7,2.9),(14.0,2.9)])            # wc top
w([(12.7,1.15),(12.7,7.6)])           # spine left
w([(9.48,5.0),(12.7,5.0)])            # bed2/bath
w([(9.48,7.6),(12.7,7.6)])            # bath/store
w([(12.55,10.91),(14.0,10.91)])       # hall/living
w([(14.0,10.91),(16.89,10.91)],0)     # kitchen/living open
lab((15.8,2.6),'bedroom',u); lab((15.8,5.8),'bedroom',u); lab((11,3.3),'bedroom',u)
lab((15.3,9.2),'kitchen',u); lab((14.6,14),'living',u); lab((13.35,5.5),'corridor',u)
lab((13.35,1.9),'bathroom',u); lab((11,6.3),'bathroom',u); lab((11,8.6),'storeroom',u)
door((12.55,10.33),1.0,'entrance')
door((14.0,3.5)); door((14.0,5.8)); door((14.0,8.3)); door((13.35,2.9),0.7); door((12.7,4.3)); door((12.7,6.3)); door((12.55,8.6),0.8); door((13.3,10.91),0.9)

# ===== TL unit 2
u=2
w([(2.06,20.0),(6.7,20.0)])          # bedA top
w([(4.9,20.0),(4.9,25.0)])           # spine left
w([(1.16,25.0),(XT,25.0)])           # row
w([(6.1,21.54),(6.1,25.0)])          # spine right/bath
w([(6.1,21.54),(7.95,21.54)],CT)     # niche top
w([(5.4,25.0),(5.4,29.24)],0)        # living/kitchen open
lab((4,18.0),'bedroom',u); lab((3.3,22.5),'bedroom',u)
lab((3,27),'living',u); lab((6.6,27),'kitchen',u); lab((7.1,23.2),'bathroom',u)
lab((5.5,23),'corridor',u)
door((7.32,20.29),0.9,'entrance')
door((5.7,20.0)); door((4.9,22.5)); door((6.1,23.0)); door((5.5,25.0),0.9)

# ===== TR unit 3
u=3
w([(12.55,20.29),(12.55,20.6),(16.89,20.6)])        # bedA top
w([(11.1,21.54),(11.1,24.9)])         # bath/hall
w([(XT,24.9),(13.9,24.9)])            # row (bath, hall top)
w([(12.6,24.9),(12.6,21.4),(13.6,21.4),(13.6,20.6)],0)        # hall/kitchen open
w([(13.9,24.9),(17.75,24.9)],0)       # kitchen/living open
w([(12.2,24.9),(12.2,29.24)])         # bedB/living
lab((14.6,19),'bedroom',u); lab((10.3,27),'bedroom',u); lab((15,27),'living',u)
lab((15,23),'kitchen',u); lab((11.85,23),'corridor',u); lab((9.8,23.2),'bathroom',u)
door((11.72,20.29),0.9,'entrance')
door((13.1,20.6)); door((11.1,23.2)); door((11.6,24.9))
D={'facade':0.3,'walls':W,'labels':Lb,'doors':Dr}
if __name__=='__main__':
    report(D); png(D); doorcheck(D)
