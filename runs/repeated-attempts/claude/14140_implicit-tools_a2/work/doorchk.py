exec(open('check.py').read().split("units={}")[0])
from shapely.affinity import affine_transform
T=lambda g: affine_transform(g,[vx,vy,ux,uy,OX,OY])
wu=T(unary_union(wallgeoms)); pl=[T(g) for g in parts]
labs={}
for lb in o['labels']:
    p=T(Point(lb['at']))
    for i,g in enumerate(pl):
        if g.contains(p): labs[i]=(lb['type'],lb.get('unit','pub'))
def space(x,y):
    for i,g in enumerate(pl):
        if g.contains(Point(x,y)): return labs.get(i,('?',i))
    return None
for dr in o['doors']:
    x,y=L(dr['at']); w=dr['width']; ok=None
    for ax in (0,1):
        if ax==0: seg=LineString([(x-w/2,y),(x+w/2,y)])
        else: seg=LineString([(x,y-w/2),(x,y+w/2)])
        if wu.buffer(0.001).contains(seg):
            res=[]
            for s in (-w/2+0.02,0,w/2-0.02):
                for off in (-0.25,0.25):
                    px,py=(x+s,y+off) if ax==0 else (x+off,y+s)
                    res.append(space(px,py))
            ok=set(map(str,res))
    print(dr['kind'],round(x,2),round(y,2),ok)
