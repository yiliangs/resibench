import json,math
d=json.load(open('/home/agent/work/tools/input.json'))
TH=math.radians(34.6); C,S=math.cos(TH),math.sin(TH)
OX,OY=14.15,-14.26
def R(p): return (p[0]*C-p[1]*S+OX, p[0]*S+p[1]*C+OY)
def Rinv(p):
    x,y=p[0]-OX,p[1]-OY
    return (x*C+y*S, -x*S+y*C)
outline=[R(p) for p in d['outline']]
cores=[(c['type'],[R(p) for p in c['polygon']]) for c in d['cores']]
