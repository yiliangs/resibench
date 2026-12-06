import json, math, re
txt=open('prompt.md').read()
m=re.search(r'```json\n(\{"floor_id".*?)\n```',txt,re.S)
D=json.loads(m.group(1))
ang=math.atan2(-5.53,5.83)
c,s=math.cos(-ang),math.sin(-ang)
def to_local(p): x,y=p; return (x*c-y*s, x*s+y*c)
cc,ss=math.cos(ang),math.sin(ang)
def to_global(p): x,y=p; return (x*cc-y*ss, x*ss+y*cc)
