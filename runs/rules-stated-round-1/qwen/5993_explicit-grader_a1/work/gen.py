import json, math
from shapely.geometry import box, Polygon, Point
from shapely.ops import unary_union
import build as b

# Generate room rectangles (rotated frame) for a unit block.
# facade: 'L' or 'R' (which x side is exterior). corridor on opposite side.
# Returns list of (unit, type, rect) and door hints.
def unit(unit, x0,y0,x1,y1, facade, nbed, nbath, fw, kh, bh, living_h=None, store=False, extra=None, living_top=False):
    W = x1-x0; H=y1-y0
    sw = W - fw  # service column width
    rooms=[]
    if facade=='L':
        fx0,fx1 = x0, x0+fw          # facade column
        sx0,sx1 = x0+fw, x1          # service column
        corr_x = x1
    else:
        fx0,fx1 = x1-fw, x1
        sx0,sx1 = x0, x1-fw
        corr_x = x0
    # service column: kitchen bottom, baths side-by-side at top, hall middle
    rooms.append((unit,'kitchen', box(sx0,y0,sx1,y0+kh)))
    bw = sw/nbath
    for k in range(nbath):
        rooms.append((unit,'bathroom', box(sx0+k*bw,y1-bh,sx0+(k+1)*bw,y1)))
    hall0, hall1 = y0+kh, y1-bh
    rooms.append((unit,'corridor', box(sx0,hall0,sx1,hall1)))
    # facade column full height: living bottom + bedrooms stacked to top
    if living_h is None:
        living_h = H/(nbed+1)
    bh_bed = (H-living_h)/nbed if nbed>0 else 0
    if living_top:
        yy = y0
        for k in range(nbed):
            rooms.append((unit,'bedroom', box(fx0,yy,fx1,yy+bh_bed)))
            yy += bh_bed
        rooms.append((unit,'living', box(fx0,y1-living_h,fx1,y1)))
    else:
        rooms.append((unit,'living', box(fx0,y0,fx1,y0+living_h)))
        yy = y0+living_h
        for k in range(nbed):
            rooms.append((unit,'bedroom', box(fx0,yy,fx1,yy+bh_bed)))
            yy += bh_bed
    if store:
        # storeroom carved from facade column top of living side? place in service hall top corner
        pass
    return rooms, corr_x, (hall0,hall1), (sx0,sx1), (fx0,fx1), (kh,bh,living_h,bh_bed)

def make():
    rooms=[]
    meta={}
    # LEFT column units x[14.2,23.6], facade L, corridor x23.6
    # U5 2.5 bottom
    r,cx,hall,svc,fac,dim = unit(5,13.9,-6.6,23.4,3.2,'L',1,1,5.0,2.6,2.2)
    rooms+=r; meta[5]=(cx,hall,svc,fac,dim)
    # U3 3.5 mid
    r,cx,hall,svc,fac,dim = unit(3,13.9,3.2,23.4,14.9,'L',2,1,5.0,2.6,2.2)
    rooms+=r; meta[3]=(cx,hall,svc,fac,dim)
    # U1 5.5 top
    r,cx,hall,svc,fac,dim = unit(1,13.9,14.9,23.4,31.2,'L',4,2,5.0,2.6,2.2)
    rooms+=r; meta[1]=(cx,hall,svc,fac,dim)
    rooms.append((1,'balcony', box(13.9,31.2,23.4,35.6)))
    # RIGHT units facade R, corridor x24.8
    # U2 3.5 rb + lower south band
    r,cx,hall,svc,fac,dim = unit(2,24.8,-5.4,39.0,3.8,'R',2,1,9.0,2.6,1.3,living_top=True,living_h=2.5)
    # split living into living + dining; custom bedrooms; cap facade at x37
    r2=[]
    for (u,t,g) in r:
        if u==2 and t=='living':
            r2.append((2,'living', box(30.0,1.3,36.0,3.8)))
            r2.append((2,'dining', box(36.0,1.3,37.0,3.8)))
        elif u==2 and t=='bedroom':
            continue
        else:
            r2.append((u,t,g))
    r2.append((2,'bedroom', box(30.0,-5.4,37.0,-1.8)))
    r2.append((2,'bedroom', box(30.0,-1.8,37.0,1.3)))
    rooms+=r2; meta[2]=(cx,hall,svc,fac,dim)
    rooms.append((2,'balcony', box(37.0,-5.4,39.0,3.8)))
    rooms.append((2,'balcony', box(29.28,3.8,39.0,5.3)))
    # U4 4.5 rm
    r,cx,hall,svc,fac,dim = unit(4,24.8,8.16,39.0,20.43,'R',3,2,9.0,2.8,2.4)
    rooms+=r; meta[4]=(cx,hall,svc,fac,dim)
    rooms.append((4,'balcony', box(27.95,20.43,39.0,25.22)))
    # U0 2.5 rt
    r,cx,hall,svc,fac,dim = unit(0,24.8,25.22,34.0,33.5,'R',1,1,5.0,2.6,2.2)
    rooms+=r; meta[0]=(cx,hall,svc,fac,dim)
    rooms.append((0,'balcony', box(34.0,25.22,39.0,35.6)))
    rooms.append((0,'balcony', box(24.8,33.5,34.0,35.6)))
    return rooms, meta

SPINE = box(23.4,-6.6,24.8,35.6)
SLOBBY = box(24.8,3.8,29.28,5.65)
NLOBBY = box(24.8,20.43,27.95,25.22).difference(box(25.78,21.44,27.58,23.12))
CORR = [SPINE, SLOBBY, NLOBBY]

def leftover(g):
    return g.difference(b.CORE_UR).difference(unary_union(CORR))

if __name__=='__main__':
    rooms, meta = make()
    rr, corr_u, walls, faces, bands = b.build(rooms, CORR)
    b.report(rr, corr_u, walls, faces, bands)
    print('--- per unit net ---')
    import collections
    un=collections.defaultdict(float)
    for r in rr:
        c=r['poly'].representative_point()
        m=[f for f in faces if f.contains(c)]
        if r['unit'] is not None and r['type']!='balcony' and m: un[r['unit']]+=m[0].area
    cn=sum(f.area for f in faces if corr_u.contains(f.representative_point()))
    print('corridor net %.2f (limit 73.9)'%cn)
    targ={0:71,1:134,2:98,3:96,4:126,5:72}
    for u in sorted(un):
        print('unit %d net %.2f target %d  ratio %.3f'%(u,un[u],targ[u],un[u]/targ[u]))
