import json,math
d=json.load(open('/home/agent/work/input.json'))
T=math.radians(28.5); C=math.cos(T); S=math.sin(T)
def fwd(p): return (p[0]*C+p[1]*S, -p[0]*S+p[1]*C)
o=[fwd(p) for p in d['outline']]
U0=min(p[0] for p in o); V0=min(p[1] for p in o)
def to_local(p):
    u,v=fwd(p); return (u-U0, v-V0)
def to_world(q):
    u=q[0]+U0; v=q[1]+V0
    return (u*C - v*S, u*S + v*C)
