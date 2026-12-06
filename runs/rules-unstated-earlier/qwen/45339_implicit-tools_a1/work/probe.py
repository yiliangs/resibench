from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geo import INP, OUT, CORES, PLATE, to_st
from floor import FACADE_BAND, CORE_POLYS

ST = Polygon([to_st(p) for p in OUT])
STF = Polygon([to_st(p) for p in FACADE_BAND.exterior.coords]) if False else None
# facade band in st frame: transform each polygon piece
def tr(g):
    if g.geom_type == 'Polygon':
        return Polygon([to_st(p) for p in g.exterior.coords], [[to_st(p) for p in h.coords] for h in g.interiors])
    return unary_union([tr(x) for x in g.geoms])
FB = tr(FACADE_BAND)
CP = [tr(c) for c in CORE_POLYS]
INNER = ST.difference(FB)
print('st plate area', round(ST.area,2), 'inner', round(INNER.area,2), 'core', round(sum(c.area for c in CP),2))

def probe(ts, tn):
    """corridor band t in [ts,tn] east of core (s>8.93); unit0 south, unit1 north"""
    south = INNER.intersection(box(-5, -5, 8.93, 6.73)).union(INNER.intersection(box(8.93, -5, 25, ts)))
    north = INNER.intersection(box(-5, 9.26, 8.93, 25)).union(INNER.intersection(box(8.93, tn, 25, 25)))
    corr = INNER.intersection(box(8.93, ts, 25, tn))
    return south.area, north.area, corr.area

for ts, tn in [(7.0,8.8),(7.3,9.0),(7.0,9.0),(6.9,9.06),(7.2,9.2),(6.8,9.0)]:
    a,b,c = probe(ts,tn)
    print(f"ts={ts} tn={tn}: south={a:.2f} north={b:.2f} corr={c:.2f}")
