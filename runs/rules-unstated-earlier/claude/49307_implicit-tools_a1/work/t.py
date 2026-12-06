exec(open('base.py').read())
inner=OL.buffer(-0.3,join_style=2)
for name,b in [('w',box(0,0,11.11,14)),('mid',box(13.71,0,28.21,14)),('e',box(30.8,0,42,14)),('sA',box(11.11,0,13.71,5.6))]:
    print(name, inner.intersection(b).area)
