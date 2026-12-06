import sys; sys.path.insert(0,'/home/agent/work/scripts')
from build import *
P=Plan()
X6=9.0; XWA=None
Ys=23.72
def unit(u,*bs): P.units.append(dict(unit=u,region=U(*bs),rooms=[('u%d'%u,'living','rest')]))
# studios first (priority)
unit(9, (14.0,15,19.87,Ys),(17.55,Ys,19.11,25.27))
unit(10,(19.87,15,25.0,Ys),(20.63,Ys,22.46,25.27))
unit(11,(31.0,15,36.15,23.75),(33.63,23.75,35.44,25.27))
unit(12,(36.15,15,41.5,23.75),(36.87,23.75,38.67,25.27))
unit(13,(47.2,15,52.45,23.67),(49.93,23.67,51.71,25.22))
unit(14,(52.45,15,57.6,23.67),(53.2,23.67,55.08,25.22))
unit(5,(-6,27.83,6,37))
unit(8,(-6,15,-0.3,27.83),(-0.3,25.09,0.69,27.83))
unit(6,(-0.3,15,X6,25.09),(7.63,25.09,X6,29))
unit(1,(X6,15,18.64,31))
unit(0,(21.5,15,28.05,31))
unit(2,(28.05,15,35,31))
unit(3,(37,15,44.3,31))
unit(4,(44.3,15,51,31))
unit(7,(54,15,62,31))
cells,walls,doors,labels,left=build(P)
area,comps,W=emulate(walls,labels)
tgt={d['unit_index']:d['net_area'] for d in D['programme']}
for n,a in sorted(area.items()): u=int(n[1:]); print(n,round(a,1),tgt[u],round(a-tgt[u],1))
print('left',left.area)
from png import render
cols=[(230,120,120),(120,200,120),(120,120,230),(220,200,100),(200,120,220),(100,200,200)]
layers=[(INNER,(240,240,240))]+[(c,cols[k%6]) for k,c in enumerate(comps)]+[(unary_union(CORES),(60,60,60))]
render('u0.png',layers,(-6,16,62,37),scale=16)
