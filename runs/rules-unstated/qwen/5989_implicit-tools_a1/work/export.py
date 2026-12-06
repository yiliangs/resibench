import json
import generate as G

out = {
    'facade': 0.30,
    'walls': G.wall_paths + G.zero_paths,
    'labels': G.labels,
    'doors': [{'at': d['at'], 'width': d['width'], 'kind': d['kind']} for d in G.doors],
}
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)
print('walls', len(out['walls']), 'labels', len(out['labels']), 'doors', len(out['doors']))
