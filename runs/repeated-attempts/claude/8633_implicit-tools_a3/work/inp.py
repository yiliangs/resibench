import json,re
s=open('prompt.md').read()
i=s.index('{"floor_id"'); 
d=json.JSONDecoder().raw_decode(s[i:])[0]
json.dump(d,open('inp.json','w'))
