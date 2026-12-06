import json,math
d=json.load(open('/home/agent/work/in.json'))
a=math.atan2(2.49,16.67-10.98)
def L(p):  # world->local
    c,s=math.cos(-a),math.sin(-a)
    return (c*p[0]-s*p[1]-10, s*p[0]+c*p[1]+4.4)
def W(p):  # local->world
    x,y=p[0]+10,p[1]-4.4
    c,s=math.cos(a),math.sin(a)
    return (round(c*x-s*y,2), round(s*x+c*y,2))
OUT=[L(p) for p in d['outline']]
CORES=[(k['type'],[L(p) for p in k['polygon']]) for k in d['cores']]
