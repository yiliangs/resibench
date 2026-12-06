import json, numpy as np, math
d=json.load(open('/home/agent/work/input.json'))
o=np.array([11.439402080225546, -0.052267848502238756])
a=np.array([41.03787870744114, 55.46381036989335])-o
L=np.linalg.norm(a); U=a/L; V=np.array([-U[1],U[0]])
def toL(p): p=np.array(p)-o; return [round(float(p@U),3), round(float(p@V),3)]
def toG(p): q=o+p[0]*U+p[1]*V; return [round(float(q[0]),2), round(float(q[1]),2)]
