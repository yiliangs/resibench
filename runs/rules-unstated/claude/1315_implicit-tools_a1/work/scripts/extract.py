import re,json
t=open('prompt.md').read()
i=t.index('{"floor_id"')
d=json.JSONDecoder().raw_decode(t[i:])[0]
json.dump(d,open('input.json','w'))
