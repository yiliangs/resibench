import json,re,math
txt=open('/home/agent/work/prompt.md').read()
i=txt.index('{"floor_id"'); j=txt.index('\n',i)
D=json.loads(txt[i:j])
A=math.atan2(-12.32,42.33)
c,s=math.cos(-A),math.sin(-A)
def rot(p): x,y=p; return (round(c*x-s*y,2), round(s*x+c*y,2))
def unrot(p):
    x,y=p; return (round(c*x+s*y,2), round(-s*x+c*y,2))
