import json,sys; sys.path.insert(0,'tools')
from frame import *
d=json.load(open('input.json'))
for c in d['cores']:
    print(c['type'], [to_local(q) for q in c['polygon']])
