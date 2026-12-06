import json,math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(0.55,0.77)+0.0081
c,s=math.cos(ang),math.sin(ang)
OX,OY=7.8,-7.0
def loc(p): x,y=p; return (round(c*x+s*y-OX,2), round(-s*x+c*y-OY,2))
def glob(p):
    x,y=p[0]+OX,p[1]+OY
    return [round(c*x-s*y,2), round(s*x+c*y,2)]
if __name__=='__main__':
    print([loc(p) for p in d['outline']])
    for co in d['cores']:
        print(co['type'],[loc(p) for p in co['polygon']])
