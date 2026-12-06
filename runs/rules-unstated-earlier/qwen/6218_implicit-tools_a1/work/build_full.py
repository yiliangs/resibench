import json
from design import P, envelope_walls
from interiors import interiors
from check import report
from frame import to_world

def full():
    W = envelope_walls(P)
    iw, il, idr = interiors(P)
    W = W + iw
    L = il + [{'at':(25.0,(P['v_lo']+P['v_hi'])/2),'type':'corridor'}]
    D = idr + [
        {'at':(10.395,14.0),'width':0.95,'kind':'room'},
        {'at':(34.095,16.2),'width':0.95,'kind':'room'},
    ]
    return W, L, D

if __name__ == '__main__':
    W, L, D = full()
    report(W, L, D)
