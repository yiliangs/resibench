import sys; sys.path.insert(0,'s')
from lib import *
from show import report
Xs=26.5; Ysw=6.7; Xn=25.15
l=L(0.4)
T=0.3
l.wall([(24.77,1.51),(24.768,12.6),('B',23.55,14.752),('B',23.55,26.05)],T)
l.wall([(24.77,1.51),(31.83,1.51),(31.83,3.03),(37.12,3.03)],T)
l.wall([(Xs,1.51),(Xs,-7.01)],T)
l.wall([(15.8,Ysw),(24.77,Ysw)],T)
l.wall([(37.12,6.2),(26.766,6.2),(26.766,12.6),('B',25.54,14.929),('B',25.54,21.96),('B',27.255,21.96),('B',27.255,21.35),('B',34.41,21.35)],T)
l.wall([('B',27.255,21.96),('B',27.255,23.7)],0.27)
l.wall([(28.18,5.735),(30.14,5.735)],0.63)
l.wall([(30.01,3.84),(30.01,5.42)],0.26)
l.wall([('B',13.86,26.05),('B',29.08,26.05),('B',29.08,24.5),('B',34.41,24.5)],T)
l.wall([('B',Xn,26.05),('B',Xn,34.55)],T)
l.label((20,-3),'living',5)
l.label((32,-3),'living',4)
l.label((32,9),'living',0)
l.label((20,9),'living',1)
l.label(('B',20,30),'living',3)
l.label(('B',30,30),'living',2)
l.label((26,3),'corridor')
o=l.json()
json.dump(o,open('layout.json','w'))
report(o,img=False)
res,unl,ws,cores,inner=emulate(o)
from shapely import affinity
for lb,p in res:
    for f,a in (('A',26.5),('B',21.4)):
        q=affinity.rotate(p,-a,origin=(0,0)).simplify(0.02)
        print(lb.get('unit'),f,[(round(x,2),round(y,2)) for x,y in q.exterior.coords])
