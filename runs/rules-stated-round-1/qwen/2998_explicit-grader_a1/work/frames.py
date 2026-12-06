import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
core_u = unary_union(cores)
stair = cores[6]

THW = math.radians(18.92)
THE = math.radians(28.10)
OW = (0.0, 7.78)
OE = (18.46, 14.81)

def to_local(p, O, th):
    dx, dy = p[0]-O[0], p[1]-O[1]
    u = dx*math.cos(th) + dy*math.sin(th)
    v = dx*math.sin(th) - dy*math.cos(th)
    return (round(u,3), round(v,3))

def to_global(uv, O, th):
    u,v = uv
    return (O[0]+u*math.cos(th)+v*math.sin(th), O[1]+u*math.sin(th)-v*math.cos(th))

print('WEST frame (origin top-left, u along 18.92, v into plate):')
for name,p in [('stair SW',(18.47,5.21)),('stair NW',(15.01,12.99)),('stair NE',(17.45,13.83)),('stair SE',(20.93,6.05)),
               ('west end bottom',(3.48,0.0)),('bottom bend',(17.5,4.42)),('top bend',(17.51,14.3))]:
    print('  ',name, to_local(p,OW,THW))
print('EAST frame (origin top bend):')
for name,p in [('stair SE',(20.93,6.05)),('stair NE',(17.45,13.83)),('stair SW',(18.47,5.21)),
               ('east end top',(33.27,22.25)),('east end notch',(36.53,14.97)),('bottom bend',(21.44,5.79)),('east bottom end',(35.15,13.11))]:
    print('  ',name, to_local(p,OE,THE))

# facade inner and usable split by stair extended
for f in (0.3,):
    inner = outline.buffer(-f, join_style=2)
    usable = inner.difference(core_u)
    # split west/east by line through stair along its long axis (114.1 deg) extended
    # use stair west edge line and east edge line to cut
    west_cut = LineString([(15.01,12.99),(18.47,5.21)])
    east_cut = LineString([(17.45,13.83),(20.93,6.05)])
    # extend cuts across plate
    def extend(ls, ext=6):
        a,b = ls.coords[0], ls.coords[-1]
        dx,dy = b[0]-a[0], b[1]-a[1]; L=math.hypot(dx,dy)
        return LineString([(a[0]-dx/L*ext, a[1]-dy/L*ext),(b[0]+dx/L*ext, b[1]+dy/L*ext)])
    from shapely.ops import split
    wc = extend(west_cut); ec = extend(east_cut)
    # west region = usable west of west_cut
    # build big halfplane polygons
    def halfplane(ls, side):
        a,b = ls.coords[0], ls.coords[-1]
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
        if side<0: nx,ny=-nx,-ny
        big=100
        p1=(a[0]+nx*big,a[1]+ny*big); p2=(b[0]+nx*big,b[1]+ny*big)
        return Polygon([a,b,p2,p1])
    west_hp = halfplane(wc, -1)  # need correct side; test with point (5,5)
    if not west_hp.contains(Point(5,5)):
        west_hp = halfplane(wc, +1)
    east_hp = halfplane(ec, +1)
    if not east_hp.contains(Point(30,12)):
        east_hp = halfplane(ec, -1)
    west_use = usable.intersection(west_hp)
    east_use = usable.intersection(east_hp)
    mid_use = usable.difference(west_hp).difference(east_hp)
    print('facade',f,'west usable %.2f'%west_use.area, 'east usable %.2f'%east_use.area, 'mid usable %.2f'%mid_use.area)
    print('  west bounds', [round(x,2) for x in west_use.bounds], 'east bounds',[round(x,2) for x in east_use.bounds])

# shafts local
print('shafts local:')
for i,c in enumerate(data['cores']):
    if c['type']!='shaft': continue
    p=Polygon(c['polygon'])
    cen=p.centroid
    frame = 'W' if cen.x<18 else 'E'
    O,th=(OW,THW) if frame=='W' else (OE,THE)
    lc=[to_local(q,O,th) for q in p.exterior.coords[:-1]]
    print('  shaft',i,frame,'centroid local',to_local((cen.x,cen.y),O,th),'verts',lc)
