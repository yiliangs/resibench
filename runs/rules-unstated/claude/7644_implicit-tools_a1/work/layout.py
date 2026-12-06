from lib import *
import sys
W=[]; L=[]; D=[]
def wall(path,t=TI): W.append((path,t))
def lab(x,y,t,u=None): L.append(((x,y),t,u))
def door(x,y,w=0.8,k='room'): D.append(((x,y),w,k))
P=dict(xAB=1.3, yjAB=32.3, xBC=19.9, yjBC=29.6, wBw=0.0, wBe=0.0, yLA=31.9, wCw=0.0, wCe=0.0)
P.update(dict(xAB=1.0,wBw=0.7,wBe=1.0,wCe=1.2,yLA=31.2))
P.update(eval(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].startswith("dict") else {})
xAB=P['xAB']; xBC=P['xBC']
# ---- stair A column
aW=coreW(cA); aE=coreE(cA); yLA=P['yLA']
wall([(aW(39.5),39.5),(aW(yLA),yLA)],TD)
wall([(aE(39.5),39.5),(aE(28.5),28.5)],TD)
wall([(aW(yLA),yLA),(aE(yLA),yLA)],TD)
lab(-6.5,32.9,'corridor')
# ---- stair B column (hall to south facade)
bW=coreW(cB); bE=coreE(cB); yb=31.178-OFF
xbw=bW(yb)-P['wBw']
wall([(bW(37),37),(bW(yb),yb),(xbw,yb),(xbw,25)],TD)
xbe=bE(yb)+P['wBe']
wall([(bE(37),37),(bE(yb),yb),(xbe,yb),(xbe,25)],TD)
lab(11.5,29,'corridor')
# ---- stair C column
cW=coreW(cC); cE=coreE(cC); yc=28.46-OFF
xcw=cW(yc)-P['wCw']; xce=cE(yc)+P['wCe']
wall([(cW(35),35),(cW(yc),yc),(xcw,yc),(xcw,21)],TD)
wall([(cE(35),35),(cE(yc),yc),(xce,yc),(xce,21)],TD)
lab(29.7,26,'corridor')
# ---- demising A/B, B/C
wall([(2.5,36.0),(2.5,P['yjAB']),(xAB,P['yjAB']),(xAB,25)],TD)
wall([(20.75,33.3),(20.75,P['yjBC']),(xBC,P['yjBC']),(xBC,21)],TD)

# ===== A-w unit 0 (3.5)
u=0
wall([(-16,34.9),(aW(34.9),34.9)])
wall([(-11.6,34.9),(-11.6,40)])
wall([(-16,32.8),(aW(32.8),32.8)])
wall([(-12.6,32.8),(-12.6,34.9)])
wall([(-9.4,28),(-9.4,32.8)],0)
lab(-13.5,36.7,'bedroom',u); lab(-9.7,36.7,'bedroom',u); lab(-14,33.8,'bathroom',u)
lab(-10,33.8,'corridor',u); lab(-13,30.5,'living',u); lab(-7,30.5,'kitchen',u)
door(aW(33.37),33.37,1.0,'entrance'); door(-12.1,34.9,0.85); door(-8.8,34.9,0.85); door(-12.6,33.9,0.8); door(-10.8,32.8,0.9)

# ===== A-e unit 1 (2.5)
u=1
xb=-1.5
wall([(xb,40),(xb,34.6),(3,34.6)])        # bedroom W + S
wall([(aE(35.8),35.8),(xb,35.8)])          # bath/store S
wall([(-2.6,35.8),(-2.6,40)])              # bath|store
wall([(aE(32.75),32.75),(-2.6,32.75)])     # hall S
wall([(-2.6,32.75),(-2.6,34.6),(xb,34.6)]) # hall E
wall([(-2.6,28),(-2.6,32.75)],0)           # kitchen|living
lab(0.5,36.5,'bedroom',u); lab(-3.8,37,'bathroom',u); lab(-2.05,37,'storeroom',u)
lab(-3.8,34,'corridor',u); lab(-3.8,31,'kitchen',u); lab(0,30.5,'living',u)
door(aE(33.37),33.37,1.0,'entrance'); door(-3.6,35.8,0.8); door(-2.05,35.8,0.7); door(xb,35.2,0.85); door(-2.6,33.7,0.9)

# ===== B-w unit 2 (3.5)
u=2
yN=32.3; yH=29.7
wall([(2.5,yN),(bW(yN),yN)])
wall([(6.0,yN),(6.0,38)])
wall([(xAB,yH),(xbw,yH)])
wall([(3.7,yH),(3.7,yN)])
wall([(6.0,yN),(6.0,31.0),(8.2,31.0),(8.2,yN)])
wall([(7.0,24),(7.0,yH)],0)
lab(4.3,34,'bedroom',u); lab(8,34,'bedroom',u); lab(2.4,31,'bathroom',u); lab(7.1,31.7,'storeroom',u)
lab(5.0,30.4,'corridor',u); lab(4,27.5,'living',u); lab(8.6,28,'kitchen',u)
door(xbw,30.36,1.0,'entrance'); door(5.4,yN,0.85); door(9.1,yN,0.85); door(3.7,30.6,0.8); door(7.1,31.0,0.7); door(6.4,yH,0.9)

# ===== B-e unit 4 (2.5)
u=4
xb=16.5; yN=31.9; yH=29.7; yS=33.4
wall([(xb,38),(xb,yN),(20.75,yN)])
wall([(xb,yN),(xb,yH)])
wall([(bE(yS),yS),(xb,yS)])
wall([(15.3,yS),(15.3,38)])
wall([(xbe,yH),(xb,yH)])
wall([(xb,24),(xb,yH)],0)
lab(18.5,33.5,'bedroom',u); lab(14.2,34.5,'bathroom',u); lab(15.9,34.5,'storeroom',u); lab(15,31.5,'corridor',u); lab(15.2,28,'kitchen',u); lab(18.5,28,'living',u)
door(xbe,30.36,1.0,'entrance'); door(14.2,yS,0.8); door(15.9,yS,0.7); door(xb,32.6,0.85); door(xb,30.8,0.9)

# ===== C-w unit 3 (3.5)
u=3
yN=29.6; yH=27.0
wall([(20.75,yN),(cW(yN),yN)])
wall([(24.4,yN),(24.4,36)])
wall([(xBC,yH),(xcw,yH)])
wall([(22.6,yH),(22.6,yN)])
wall([(24.4,yN),(24.4,28.3),(26.6,28.3),(26.6,yN)])
wall([(25.9,21),(25.9,yH)],0)
lab(22.5,31,'bedroom',u); lab(26.3,31,'bedroom',u); lab(21.3,28.3,'bathroom',u); lab(25.5,28.95,'storeroom',u)
lab(25,28.2,'corridor',u); lab(22.5,25,'living',u); lab(27.2,25.5,'kitchen',u)
door(xcw,27.66,1.0,'entrance'); door(23.75,yN,0.85); door(27.4,yN,0.85); door(22.6,27.9,0.8); door(25.5,28.3,0.7); door(24.9,yH,0.9)

# ===== C-e unit 5 (2.5)
u=5
xb=34.6; yN=29.2; yH=27.0; yS=30.5
wall([(xb,35),(xb,yN),(40,yN)])
wall([(xb,yN),(xb,yH)])
wall([(cE(yS),yS),(xb,yS)])
wall([(xce if P['wCe'] else cE(yH),yH),(xb,yH)])
wall([(xb,21),(xb,yH)],0)
lab(36.6,31,'bedroom',u); lab(32.2,31.7,'bathroom',u); lab(33.9,31.7,'storeroom',u)
wall([(33.3,yS),(33.3,35)]); lab(32.8,28.8,'corridor',u); lab(32.8,25.5,'kitchen',u); lab(36.5,26,'living',u)
door(xce,27.66,1.0,'entrance'); door(32.2,yS,0.8); door(33.9,yS,0.7); door(xb,29.8,0.85); door(xb,28.1,0.9)
