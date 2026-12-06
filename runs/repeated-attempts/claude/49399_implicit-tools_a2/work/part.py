from ev import *
def base():
    return [
     {"path":[[17.95,3.4],[27.91,3.4]],"thickness":0.2},
     {"path":[[16.42,0.25],[29.44,0.25]],"thickness":0.2},
     {"path":[[16.42,0.25],[16.42,1.75],[14.65,1.75],[14.65,2.95],[13.66,2.95],[13.66,4.51],[18.05,4.51],[18.05,3.4]],"thickness":0.2},
     {"path":[[27.81,3.4],[27.81,4.48],[32.12,4.48],[32.12,1.75],[29.44,1.75],[29.44,0.25]],"thickness":0.2},
    ]
def part(un,us,vw,ve):
    w=base()+[
     {"path":[[un,3.4],[un,9.8]],"thickness":0.25},
     {"path":[[us,0.25],[us,-7.0]],"thickness":0.25},
     {"path":[[7.9,vw],[13.66,vw]],"thickness":0.25} if vw>0.25 else {"path":[[7.9,vw],[16.42,vw]],"thickness":0.25},
     {"path":[[32.12,ve],[38.1,ve]],"thickness":0.25} if ve>1.75 else {"path":[[29.44,ve],[38.1,ve]],"thickness":0.25},
    ]
    L={"facade":0.3,"walls":w,"labels":[
      {"at":[11,8],"type":"living","unit":"NW"},{"at":[34,8],"type":"living","unit":"NE"},
      {"at":[11,-3],"type":"living","unit":"SW"},{"at":[34,-3],"type":"living","unit":"SE"},
      {"at":[22,2],"type":"corridor"}],"doors":[]}
    report(L)
import sys
part(*map(float,sys.argv[1:]))
