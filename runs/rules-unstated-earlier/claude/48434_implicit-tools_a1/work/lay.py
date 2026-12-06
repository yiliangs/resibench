exec(open('/home/agent/work/tool.py').read())
DW=0.3; CW=0.2
walls=[]
def w(path,t=0.1): walls.append({'path':path,'thickness':t})
labels=[]
def lab(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
doors=[]
def door(x,y,wd=0.8,k='room'): doors.append({'at':[x,y],'width':wd,'kind':k})
# --- north core region walls
w([[19.0,8.035],[33,8.035]],DW)   # B top
w([[23.05,8.045],[23.05,12.15],[27.6,12.15],[27.6,10.935],[32,10.935]],DW)   # corridor N
w([[26.06,8.8],[26.06,10.55]],0.18)  # slot fill
# --- split B/C
SPLIT=-0.64
w([[17,SPLIT],[33,SPLIT]],DW)
# --- south core
w([[22.24,-7.75],[27.0,-7.75],[27.0,-8.975],[31,-8.975]],DW)
w([[22.25,-7.75],[22.25,-11.47]],CW)
w([[17,-11.2],[22.24,-11.2]],DW)
w([[22.25,-11.47],[22.745,-11.47],[22.745,-11.32],[24.52,-11.32],[24.52,-11.83],[31,-11.83]],CW)
w([[22.745,-11.4],[22.745,-9.6]],0.17)
w([[24.54,-11.32],[24.54,-9.6]],0.16)
exec(open('/home/agent/work/rooms.py').read())
for x in walls:
    if x['path'][0]!=x['path'][-1]: x['path']=clipwall(x['path'])
res,WG=simulate(walls,labels)
report(res,walls,doors)
check(res,walls,doors,WG)
png('/home/agent/work/plan.png',res,WG,doors)
json.dump({'walls':walls,'labels':labels,'doors':doors},open('/home/agent/work/local.json','w'))
