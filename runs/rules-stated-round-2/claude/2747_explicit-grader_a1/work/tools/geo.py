import json, math
d=json.load(open('/home/agent/work/input.json'))
A=math.atan2(3.62,6.69)
def rot(p,ang=-A):
    c,s=math.cos(ang),math.sin(ang)
    return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
def unrot(p): return rot(p,A)
outline=[rot(p) for p in d['outline']]
cores=[(c['type'],[rot(p) for p in c['polygon']]) for c in d['cores']]
