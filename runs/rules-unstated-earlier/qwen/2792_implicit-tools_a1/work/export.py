import build, json
d = build.to_real()
def r2(v): return round(v+0.0, 2)
for w in d['walls']:
    w['path'] = [[r2(x), r2(y)] for x,y in w['path']]
for l in d['labels']:
    l['at'] = [r2(v) for v in l['at']]
for dr in d['doors']:
    dr['at'] = [r2(v) for v in dr['at']]
with open('/home/agent/work/layout.json','w') as f:
    json.dump(d, f, separators=(',',':'))
print('wrote layout.json: walls',len(d['walls']),'labels',len(d['labels']),'doors',len(d['doors']))
