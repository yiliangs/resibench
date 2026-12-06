import sys; sys.path.insert(0,'/home/agent/work/scripts')
from inp import *
print(math.degrees(A))
for p in D['outline']: print(p, rot(p))
for co in D['cores']: print(co['type'], [rot(p) for p in co['polygon']])
