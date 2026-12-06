import json,re
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}',txt)
D=json.loads(m.group(0))
