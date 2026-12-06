exec(open('check.py').read().split("units={}")[0])
from shapely.geometry import box as B
from shapely.affinity import affine_transform
p=Point(G((2.0,3.0)))
g=[g for g in parts if g.contains(p)][0]
gl=affine_transform(g,[vx,vy,ux,uy,OX,OY])
print(gl.intersection(B(3.5,0,4.5,3)).wkt[:2000])
