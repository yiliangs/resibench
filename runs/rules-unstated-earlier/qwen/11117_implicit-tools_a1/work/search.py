import itertools, sys
import gen, check
from data import DATA

prog = {p['unit_index']: p['net_area'] for p in DATA['programme']}


def score(a, c1, cw, td=0.25, ti=0.12, fac=0.30):
    b = gen.build(a, c1, cw, td, ti, fac)
    gen.core_filler(b)
    obj = gen.emit(b, '/home/agent/work/tmp.json')
    r = check.analyse(obj, verbose=False)
    tot = {un: sum(x[2] for x in rooms) for un, rooms in r['units'].items()}
    if len(tot) != 6:
        return 1e9, tot, r
    err = {un: (tot[un] - prog[un]) / prog[un] for un in tot}
    return max(abs(e) for e in err.values()) + 0.15 * sum(abs(e) for e in err.values()), tot, r


if __name__ == '__main__':
    best = (1e9, None)
    for a in [5.2, 5.4, 5.6, 5.8]:
        for c1 in [19.2, 19.4, 19.6]:
            for cw in [5.5, 5.7, 5.9, 6.1]:
                s, tot, r = score(a, c1, cw)
                print('a=%.2f c1=%.2f cw=%.2f  score=%.4f  %s' % (a, c1, cw, s, {k: round(v, 1) for k, v in sorted(tot.items())}))
                if s < best[0]:
                    best = (s, (a, c1, cw))
    print('BEST', best)
