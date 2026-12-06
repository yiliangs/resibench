import json
from frame import to_frame
from check import report

out = json.load(open('layout.json'))
W = [([tuple(to_frame(p)) for p in w['path']], w['thickness']) for w in out['walls']]
L = [{'at':tuple(to_frame(l['at'])), **{k:v for k,v in l.items() if k!='at'}} for l in out['labels']]
D = [{'at':tuple(to_frame(d['at'])), **{k:v for k,v in d.items() if k!='at'}} for d in out['doors']]
# decimal check
import re
txt=open('layout.json').read()
bad=[m for m in re.findall(r'-?\d+\.\d+', txt) if len(m.split('.')[1])>2]
print('coords with >2 decimals:', bad[:5], 'count', len(bad))
print('facade', out['facade'])
report(W,L,D)
