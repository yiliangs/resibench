import json,math
d=json.load(open('/home/agent/work/input.json'))
TH=math.radians(37.17)
c,s=math.cos(TH),math.sin(TH)
def L(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
def G(p): return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
outline_l=[L(p) for p in d['outline']]
cores_l=[(co['type'],[L(p) for p in co['polygon']]) for co in d['cores']]
