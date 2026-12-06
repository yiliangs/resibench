import json, math
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
TH = math.radians(39.3)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])

def loc(p):
    q = R @ np.array(p)
    return [round(q[0], 2), round(q[1], 2)]

def glob(p):
    q = R.T @ np.array(p)
    return [round(q[0], 2), round(q[1], 2)]

if __name__ == '__main__':
    print('outline local:')
    for p in DATA['outline']:
        print(loc(p), p)
    print('core exterior local:')
    for p in DATA['cores'][0]['polygon']['exterior']:
        print(loc(p))
    print('core hole local:')
    for p in DATA['cores'][0]['polygon']['holes'][0]:
        print(loc(p))
