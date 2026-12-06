from lib import *
import sys
F=0.35
walls=[]
for t,p in CORES:
    th={'staircase':0.25,'elevator':0.25,'shaft':0.1}[t]
    walls.append({'path':ring(p,th)[0],'thickness':th})
D=0.25
Ysw,Yw,Yen,Xn=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
walls+= [
 {'path':[(9.85,0.17),(9.85,3.67)],'thickness':D},
 {'path':[(6.6,3.67),(9.85,3.67)],'thickness':0.3},
 {'path':[(7.295,3.67),(7.295,9.455)],'thickness':D},
 {'path':[(1.37,Ysw),(7.295,Ysw)],'thickness':D},
 {'path':[(8.985,11.4),(14.96,11.4)],'thickness':D},
 {'path':[(1.36,Yw),(5.556,Yw)],'thickness':D},
 {'path':[(8.955,Yen),(14.96,Yen)],'thickness':D},
 {'path':[(Xn,35.48),(Xn,26.122)],'thickness':D},
]
labels=[{'at':(3,2),'type':'living','unit':1},{'at':(12,2),'type':'living','unit':3},
{'at':(12,13),'type':'living','unit':5},{'at':(3,17),'type':'living','unit':2},
{'at':(12,21),'type':'living','unit':0},{'at':(3,30),'type':'living','unit':4},{'at':(12,30),'type':'living','unit':6}]
evaluate(F,walls,labels,[],d['programme'],'skel.png')
