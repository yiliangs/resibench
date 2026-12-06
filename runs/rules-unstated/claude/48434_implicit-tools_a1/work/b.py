from rot import *
o=[fwd(p) for p in D['outline']]
mx=min(p[0] for p in o); my=min(p[1] for p in o)
print(mx,my)
for i,p in enumerate(o): print(i,round(p[0]-mx,2),round(p[1]-my,2))
for cdef in D['cores']:
    print(cdef['type'],[(round(fwd(p)[0]-mx,2),round(fwd(p)[1]-my,2)) for p in cdef['polygon']])
