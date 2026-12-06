import json,math,re
txt=open('prompt.md').read()
m=re.search(r'```json\n(.*?)\n```',txt,re.S)
D=json.loads(m.group(1))
A=math.radians(36.0)
def rot(p,a=-A):
    x,y=p; c,s=math.cos(a),math.sin(a); return (round(x*c-y*s,2),round(x*s+y*c,2))
