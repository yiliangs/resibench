import numpy as np, math, json
outline=[[0.17,5.82],[0.0,5.88],[3.11,14.27],[3.94,16.52],[4.04,16.48],[4.05,16.51],[11.03,13.92],[12.54,13.36],[12.66,13.7],[12.73,13.88],[13.02,14.65],[13.17,15.08],[13.18,15.08],[13.26,15.3],[22.28,11.96],[22.61,11.84],[18.76,1.46],[18.75,1.46],[18.66,1.21],[18.65,1.19],[16.83,1.86],[16.34,2.04],[15.58,0.0],[14.63,0.35],[13.13,0.91],[13.42,1.71],[9.3,3.24],[8.69,1.6],[8.58,1.28],[7.26,1.77],[4.42,2.82],[4.15,2.92],[3.86,2.13],[1.4,3.04],[1.92,4.44],[2.16,5.08]]
core=[[9.49,11.79],[11.79,10.93],[10.22,6.68],[7.91,7.54]]
# rotation from core long edge
d=np.array(core[1])-np.array(core[0]); d=d/np.linalg.norm(d)
th=math.atan2(d[1],d[0])
u=np.array([math.cos(th),math.sin(th)]); v=np.array([-math.sin(th),math.cos(th)])
R=np.array([u,v])
def loc(p): 
    q=R@np.array(p); return [round(q[0],3),round(q[1],3)]
def glob(p):
    q=R.T@np.array(p); return [round(q[0],4),round(q[1],4)]
print("theta deg", math.degrees(th))
print("outline local:")
for p in outline: print(loc(p), p)
print("core local:", [loc(p) for p in core])
