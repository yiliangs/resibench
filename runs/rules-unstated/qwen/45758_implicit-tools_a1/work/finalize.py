import json, math
from shapely.geometry import LineString, Point, Polygon, MultiLineString
from shapely.ops import unary_union
import build as B
import design as D

P={'facade':0.3,'v0':-15.4}
facade,walls,labels,doors=D.build_layout(P)
OUT=B.OUT

def clip_path(path):
    ls=LineString(path)
    inter=ls.intersection(OUT)
    segs=[]
    if inter.is_empty: return []
    if inter.geom_type=='LineString': segs=[list(inter.coords)]
    elif inter.geom_type=='MultiLineString': segs=[list(g.coords) for g in inter.geoms]
    else:
        for g in inter.geoms:
            if g.geom_type=='LineString': segs.append(list(g.coords))
    return [s for s in segs if len(s)>=2]

def r2(p):
    x,y=B.to_xy(p); return [round(x,2),round(y,2)]

out_walls=[]
for w in walls:
    if w['thickness']<=0: continue
    for seg in clip_path(w['path']):
        out_walls.append({'path':[r2(p) for p in seg],'thickness':round(w['thickness'],2)})
out_labels=[{'at':r2(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels]
out_doors=[{'at':r2(d['at']),'width':round(d['width'],2),'kind':d['kind']} for d in doors]
obj={'facade':facade,'walls':out_walls,'labels':out_labels,'doors':out_doors}

# door-on-wall check (in uv)
wls=[(LineString(w['path']),w['thickness']) for w in walls if w['thickness']>0]
bad=[]
for d in doors:
    pt=Point(d['at'])
    ok=any(ls.distance(pt)<=t/2+0.02 for ls,t in wls)
    if not ok: bad.append(d)
print('doors not on wall:',bad)
print('n walls',len(out_walls),'labels',len(out_labels),'doors',len(out_doors))
print('max thickness',max([w['thickness'] for w in out_walls]+[facade]))

json.dump(obj,open('/home/agent/work/layout.json','w'),separators=(',',':'))
print('layout.json written')

# re-validate from the written xy file
obj2=json.load(open('/home/agent/work/layout.json'))
w_uv=[{'path':[B.to_uv(p) for p in w['path']],'thickness':w['thickness']} for w in obj2['walls']]
l_uv=[{'at':B.to_uv(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in obj2['labels']]
print('--- revalidation of rounded xy output ---')
B.compute(obj2['facade'],w_uv,l_uv)
