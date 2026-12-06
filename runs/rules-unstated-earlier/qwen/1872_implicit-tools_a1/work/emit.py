"""Emit layout.json in global coordinates (2 decimals)."""
from plan import *
from frame import to_global
import json, math

def merge_collinear(walls):
    groups = {}
    for p, t in walls:
        if len(p) != 2:
            groups.setdefault(('poly', t), []).append(p)
            continue
        (x0, y0), (x1, y1) = p
        if abs(y1 - y0) < 1e-9:
            key = ('h', round(y0, 6), t)
            iv = (min(x0, x1), max(x0, x1))
        elif abs(x1 - x0) < 1e-9:
            key = ('v', round(x0, 6), t)
            iv = (min(y0, y1), max(y0, y1))
        else:
            groups.setdefault(('poly', t), []).append(p)
            continue
        groups.setdefault(key, []).append(iv)
    out = []
    for key, items in groups.items():
        if key[0] == 'poly':
            for p in items:
                out.append((p, key[1]))
            continue
        ivs = sorted(items)
        merged = [list(ivs[0])]
        for a, b in ivs[1:]:
            if a <= merged[-1][1] + 1e-6:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        for a, b in merged:
            if b - a < 1e-6:
                continue
            if key[0] == 'h':
                out.append(([[a, key[1]], [b, key[1]]], key[2]))
            else:
                out.append(([[key[1], a], [key[1], b]], key[2]))
    return out

def r2(x):
    return round(float(x) + 0.0, 2)

def emit(path='/home/agent/work/layout.json', P=None):
    P = P or globals()['P']
    walls = merge_collinear(build_walls(P))
    obj = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
    for p, t in walls:
        gp = [list(to_global([q])[0]) for q in p]
        gp = [[r2(x), r2(y)] for x, y in gp]
        if len(gp) == 2 and gp[0] == gp[1]:
            continue
        obj['walls'].append({'path': gp, 'thickness': round(t, 2)})
    for (u, v, un, ty) in labels(P):
        x, y = to_global([[u, v]])[0]
        obj['labels'].append({'at': [r2(x), r2(y)], 'type': ty, 'unit': un})
    for (u, v, ori, w, kind) in doors(P):
        x, y = to_global([[u, v]])[0]
        obj['doors'].append({'at': [r2(x), r2(y)], 'width': round(w, 2), 'kind': kind})
    with open(path, 'w') as f:
        json.dump(obj, f, separators=(',', ':'))
    return obj

if __name__ == '__main__':
    o = emit()
    print('walls', len(o['walls']), 'labels', len(o['labels']), 'doors', len(o['doors']))
