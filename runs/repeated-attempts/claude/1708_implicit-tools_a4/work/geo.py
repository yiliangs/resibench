import json,math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.atan2(1.44,12.18)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(c*x+s*y,2), round(-s*x+c*y,2))
def toG(p): u,v=p; return (round(c*u-s*v,2), round(s*u+c*v,2))
