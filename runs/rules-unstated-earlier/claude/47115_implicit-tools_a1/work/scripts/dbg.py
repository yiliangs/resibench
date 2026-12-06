import sys,json; sys.path.insert(0,'/home/agent/work/scripts')
from inp import *
L=json.load(open('/home/agent/work/layout.json'))
for p in sys.argv[1:]:
    x,y=map(float,p.split(','))
    print(p,'->',rot((x,y)))
