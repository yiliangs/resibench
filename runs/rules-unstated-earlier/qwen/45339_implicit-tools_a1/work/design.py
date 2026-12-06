import json
from floor import build, report, door_check, full_check, svg, dump, ext

# ---- design parameters (rotated s,t frame) ----
P = dict(
    u0_hall_s=3.4,      # unit0 corridor south edge
    u0_hall_n=4.75,     # unit0 corridor north edge
    u0_mid=7.9,         # bedroom1 | kitchen
    u0_bs=6.8,          # bathroom | storeroom
    u0_liv=11.0,        # kitchen/hall | living
    u0_pub=5.15,        # unit0 | public hall wall
    u1_corr_s=12.1,
    u1_corr_n=13.42,
    u1_kit=7.3,
    u1_bath=9.11,
    u1_pub_t=9.10,
    u1_leg_l=10.4,
    u1_leg_r=11.7,
    u1_bd=13.6,
    u1_a=5.2,
    u1_b=8.4,
    u1_c=11.6,
)

def spec(P):
    W = []
    L = []
    D = []
    def w(path, th): W.append((path, th))
    def lab(pt, typ, unit=None): L.append((pt, typ, unit))
    def door(pt, width, kind): D.append((pt, width, kind, None))

    hs, hn = P['u0_hall_s'], P['u0_hall_n']
    mid, bs, liv, pub = P['u0_mid'], P['u0_bs'], P['u0_liv'], P['u0_pub']
    cs, cn = P['u1_corr_s'], P['u1_corr_n']
    kit, bath, ll, lr, bd = P['u1_kit'], P['u1_bath'], P['u1_leg_l'], P['u1_leg_r'], P['u1_bd']
    a, b, c = P['u1_a'], P['u1_b'], P['u1_c']
    pt = P['u1_pub_t']

    # ---- core walls (offset outward half thickness so they touch the core) ----
    w([(5.43, 6.634), (9.029, 6.656)], 0.2)                      # core south
    w([(5.529, 9.40), (5.542, 6.50)], 0.2)                      # core west
    w([(9.02, pub), (9.029, 6.656), (9.006, 9.361)], 0.2)        # core east + unit0/public
    w([(5.43, 9.335), (9.006, 9.361)], 0.2)                      # core north
    w([(9.02, pt), ext((17.0, pt), (1, 0))], 0.2)                # unit1 / public hall, east of core

    # ---- unit 0 ----
    w([ext((4.0, 1.0), (0, -1)), (4.0, hn)], 0.12)
    w([(4.0, hs), (mid, hs)], 0.12)
    w([(mid, hs), (liv, hs)], 0.0)
    w([(4.0, hn), (9.02, hn)], 0.12)
    w([(9.02, hn), (9.02, pub)], 0.12)
    w([(bs, hn), (bs, 6.65)], 0.12)
    w([ext((mid, 1.0), (0, -1)), (mid, hs)], 0.12)
    w([ext((liv, 1.0), (0, -1)), (liv, hs)], 0.0)
    w([(liv, hs), (liv, pub)], 0.12)
    w([(9.02, pub), ext((16.0, pub), (1, 0))], 0.2)

    lab((2.0, 2.0), 'bedroom', 0)
    lab((5.8, 1.8), 'bedroom', 0)
    lab((9.3, 1.8), 'kitchen', 0)
    lab((13.5, 2.8), 'living', 0)
    lab((5.4, 5.6), 'bathroom', 0)
    lab((7.9, 5.6), 'storeroom', 0)
    lab((9.9, 4.0), 'corridor', 0)

    door((9.9, pub), 1.0, 'entrance')
    door((5.8, hs), 0.8, 'room')
    door((4.0, 3.95), 0.8, 'room')
    door((liv, 4.2), 0.8, 'room')
    door((5.4, hn), 0.8, 'room')
    door((7.9, hn), 0.8, 'room')

    # ---- unit 1 ----
    w([ext((4.2, cs), (-1, 0)), (ll, cs)], 0.12)
    w([(lr, cs), (bd, cs)], 0.12)
    w([(4.0, cs), (4.0, cn)], 0.12)
    w([(4.0, cn), ext((17.0, cn), (1, 0))], 0.12)
    w([(kit, 9.35), (kit, cs)], 0.12)
    w([(bath, pt), (bath, cs)], 0.12)
    w([(ll, pt), (ll, cs)], 0.12)
    w([(lr, pt), (lr, cs)], 0.12)
    w([(bd, pt), (bd, cn)], 0.12)
    w([(a, cn), ext((a, 17.5), (0, 1))], 0.12)
    w([(b, cn), ext((b, 17.5), (0, 1))], 0.12)
    w([(c, cn), ext((c, 17.5), (0, 1))], 0.12)

    lab((5.6, 10.8), 'kitchen', 1)
    lab((8.3, 10.8), 'bathroom', 1)
    lab((9.9, 10.8), 'storeroom', 1)
    lab((12.6, 10.8), 'bathroom', 1)
    lab((15.4, 11.3), 'bedroom', 1)
    lab((7.0, 12.65), 'corridor', 1)
    lab((14.4, 15.5), 'living', 1)
    lab((10.0, 15.5), 'bedroom', 1)
    lab((6.8, 15.5), 'bedroom', 1)
    lab((3.7, 15.5), 'bedroom', 1)
    lab((13.0, 7.4), 'corridor')

    door((11.05, pt), 1.0, 'entrance')
    door((9.018, 8.0), 1.0, 'room')
    door((4.6, cn), 0.8, 'room')
    door((6.8, cn), 0.8, 'room')
    door((10.0, cn), 0.8, 'room')
    door((12.6, cn), 0.9, 'room')
    door((bd, 12.75), 0.8, 'room')
    door((5.6, cs), 0.9, 'room')
    door((8.3, cs), 0.8, 'room')
    door((9.9, cs), 0.7, 'room')
    door((12.6, cs), 0.8, 'room')

    return build(W, L, D)

if __name__ == '__main__':
    s = spec(P)
    report(s)
    print()
    door_check(s)
    print()
    full_check(s)
    svg(s)
    dump(s)
