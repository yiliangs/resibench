import json,re
t=open('prompt.md').read()
s=t[t.index('{"floor_id"'):]
d=json.JSONDecoder().raw_decode(s)[0]
json.dump(d,open('inp.json','w'))
