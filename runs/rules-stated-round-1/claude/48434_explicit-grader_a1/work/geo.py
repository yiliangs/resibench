import json, math, re
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}', txt)
d=json.loads(m.group(0))
json.dump(d,open('input.json','w'))
