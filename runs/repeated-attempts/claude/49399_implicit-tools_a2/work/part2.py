from ev import *
import sys
un,a,vw=map(float,sys.argv[1:4]); b=a+1.8
w=[
 {"path":[[17.95,3.4],[27.91,3.4]],"thickness":0.2},
 {"path":[[16.42,0.25],[a,0.25]],"thickness":0.2},
 {"path":[[b,0.25],[29.44,0.25]],"thickness":0.2},
 {"path":[[16.42,0.25],[16.42,1.75],[14.65,1.75],[14.65,2.95],[13.66,2.95],[13.66,4.51],[18.05,4.51],[18.05,3.4]],"thickness":0.2},
 {"path":[[27.81,3.4],[27.81,4.48],[32.12,4.48],[32.12,1.75],[29.44,1.75],[29.44,0.25]],"thickness":0.2},
 {"path":[[un,3.4],[un,9.6]],"thickness":0.25},
 {"path":[[32.12,4.48],[32.12,9.6]],"thickness":0.25},
 {"path":[[a,0.25],[a,-7.0]],"thickness":0.25},
 {"path":[[b,0.25],[b,-7.0]],"thickness":0.25},
 {"path":[[7.9,vw],[14.65,vw]],"thickness":0.25},
]
L={"facade":0.3,"walls":w,"labels":[
  {"at":[11,8],"type":"living","unit":"NW"},{"at":[30,8],"type":"living","unit":"NE"},
  {"at":[11,-3],"type":"living","unit":"SW"},{"at":[34,-3],"type":"living","unit":"SE"},
  {"at":[22,2],"type":"corridor"}],"doors":[]}
report(L)
