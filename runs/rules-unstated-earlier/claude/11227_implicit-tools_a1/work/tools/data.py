import json,re,math
txt=open('/home/agent/work/prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}',txt)
D=json.loads(m.group(0))
