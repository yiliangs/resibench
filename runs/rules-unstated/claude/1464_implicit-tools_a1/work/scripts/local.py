import json, math
d=json.load(open('input.json'))
A=math.radians(61.93562780902077)
OX,OY=11.439402080225546, -0.052267848502238756
ca,sa=math.cos(A),math.sin(A)
def toL(p):
    x,y=p[0]-OX,p[1]-OY
    return (round(x*ca+y*sa,2), round(-x*sa+y*ca,2))
def toG(p):
    u,v=p
    return (OX+u*ca-v*sa, OY+u*sa+v*ca)
if __name__=='__main__':
    print('outline'); 
    for p in d['outline']: print(toL(p))
    for c in d['cores']:
        print(c['type'], [toL(p) for p in c['polygon']])
