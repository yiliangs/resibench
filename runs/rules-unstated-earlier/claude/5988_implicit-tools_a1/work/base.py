from data import D
from shapely.geometry import Polygon
outline=Polygon(D['outline'])
def cpoly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
cores=[(c['type'],cpoly(c['polygon'])) for c in D['cores']]
