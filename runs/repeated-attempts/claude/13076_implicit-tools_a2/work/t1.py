from conv import *
f=0.35
walls=[
 {"path":[[5.3,7.85],[11.0,7.85]],"thickness":0.25},
 {"path":[[10.9,7.2],[15.05,7.2]],"thickness":0.25},
 {"path":[[11.0,7.2],[11.0,7.85]],"thickness":0.25},
 {"path":[[15.05,5.7],[15.05,10.89]],"thickness":0.25},
 {"path":[[14.4,9.2],[15.05,9.2]],"thickness":0.14},
 {"path":[[5.3,10.89],[15.05,10.89]],"thickness":0.2},
]
labels=[{"at":[5,4],"type":"living","unit":0},{"at":[10,15],"type":"living","unit":1},{"at":[12,8],"type":"corridor"}]
report(f,walls,labels)
