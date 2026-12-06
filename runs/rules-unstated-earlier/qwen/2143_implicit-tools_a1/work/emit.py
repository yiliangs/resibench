import json, full, build as B

F, X12 = 0.27, 16.85
W, L, D = full.full(F, X12, 24.6)
out = B.emit(W, L, D, F)
json.dump(out, open('/home/agent/work/layout.json', 'w'), separators=(',', ':'))
print('wrote layout.json', len(out['walls']), 'walls', len(out['labels']), 'labels', len(out['doors']), 'doors')
