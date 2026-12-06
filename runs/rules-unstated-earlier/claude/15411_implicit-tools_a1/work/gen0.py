import json,sys
Xc,Yc=5.6,18.4
T=0.25
walls=[
 {"path":[[10.85,21.95],[10.85,15.6]],"thickness":T},
 {"path":[[13.655,21.75],[13.655,15.6]],"thickness":T},
 {"path":[[0.95,Yc],[Xc,Yc],[Xc,15.6],[13.655,15.6],[13.655,9.25]],"thickness":T},
 {"path":[[20.85,11.15],[20.85,17.95]],"thickness":T},
 {"path":[[30.795,13.0],[30.795,3.3]],"thickness":T},
 {"path":[[33.635,12.75],[33.635,6.6]],"thickness":T},
 {"path":[[30.795,6.6],[33.635,6.6]],"thickness":T},
]
labels=[{"at":[3,13],"type":"living","unit":0},{"at":[3,22],"type":"living","unit":2},
 {"at":[15,13],"type":"living","unit":1},{"at":[25,10],"type":"living","unit":3},{"at":[36,6],"type":"living","unit":4},
 {"at":[12,16.5],"type":"corridor"},{"at":[32,7.5],"type":"corridor"}]
L={"facade":0.45,"walls":walls,"labels":labels,"doors":[]}
json.dump(L,open('l0.json','w'))
