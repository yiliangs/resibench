import sys; sys.path.insert(0,'/home/agent/work/scripts')
exec(open('/home/agent/work/scripts/layout.py').read())
cells,walls,doors,labels,left=build(P)
byname={c[0]:c for c in cells}
g=byname['5.hall'][3]
print(g)
print(lines(g.boundary.intersection(CB[5].buffer(1e-3))))
print(lines(byname['5.hall'][3].boundary.intersection(byname['5.bed1'][3].buffer(1e-3))))
