from tool import *
Yl,Yr=15.75,17.2
D={'facade':0.3,'walls':[
 {'path':[(6.7,10.0),(6.7,20.29)],'thickness':0.3},
 {'path':[(6.7,11.0),(8.62,11.0),(8.62,9.66),(10.34,9.66),(10.34,11.0),(11.32,11.0)],'thickness':0.3},
 {'path':[(11.32,10.0),(11.32,20.29)],'thickness':0.3},
 {'path':[(6.7,20.29),(7.95,20.29),(7.95,21.54),(11.0,21.54),(11.0,20.29),(11.32,20.29)],'thickness':0.3},
 {'path':[(9.48,1.35),(9.48,9.66)],'thickness':0.25},
 {'path':[(9.5,21.54),(9.5,29.24)],'thickness':0.25},
 {'path':[(2.06,Yl),(6.7,Yl)],'thickness':0.25},
 {'path':[(11.32,Yr),(16.89,Yr)],'thickness':0.25},
],'labels':[
 {'at':(4,5),'type':'living','unit':0},{'at':(14,5),'type':'living','unit':1},
 {'at':(4,25),'type':'living','unit':2},{'at':(14,25),'type':'living','unit':3},
 {'at':(9,15),'type':'corridor'}],'doors':[]}
report(D); png(D)
