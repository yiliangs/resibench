import json, math, itertools
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from framework import OUT, CORE_LOC, rect, toloc, toglob

FAC=0.35
from framework import inp
OUT_LOC = Polygon([toloc(p) for p in inp['outline']])
INNER = OUT_LOC.buffer(-FAC)
# local inner faces (approx from earlier): left .526 bottom .525 top 15.825 right 41.87
# core local rects
stairA_bar = rect(8.431,1.287,11.068,8.875)
stairA_land = rect(6.363,1.287,8.431,2.616)
elev = rect(6.467,2.888,8.172,4.683)
stairB_bar = rect(28.762,6.864,39.121,9.499)
stairB_land = rect(27.391,7.472,28.762,8.876)
shaft1 = rect(41.71,9.008,41.884,11.201)
shaft2 = rect(41.695,5.137,41.882,7.346)
cores = unary_union([stairA_bar,stairA_land,elev,stairB_bar,stairB_land,shaft1,shaft2])

L=0.526; B=0.525; T=15.825; R=41.87
# tabs
upper_tab = rect(35.874,15.825,41.87,18.93).intersection(INNER)
lower_tab = rect(35.93,-2.59,41.87,0.525).intersection(INNER)

def area(p): return p.intersection(INNER).difference(cores).area

# H corridor y[8.875,10.775] x[8.43,28.76]; E corridor y[9.5,11] x[28.76,39.12]
west = rect(L,B,8.43,T)
north_mid = rect(8.43,10.775,27.391,T)
stripN = rect(27.391,10.775,28.762,T)
Enorth = rect(28.762,11.0,39.121,T)
rsN = rect(39.121,11.0,R,T)
midSW = rect(11.068,B,19.0,8.875)
midSE = rect(19.0,B,27.391,8.875)
landstrip = rect(27.391,B,28.762,7.472)
Esouth = rect(28.762,B,39.121,6.864)
rsS = rect(39.121,B,R,6.864)
rsM = rect(39.121,6.864,R,11.0)
print("west",round(area(west),1))
print("north_mid",round(area(north_mid),1))
print("stripN",round(area(stripN),1))
print("Enorth",round(area(Enorth),1))
print("rsN",round(area(rsN),1))
print("upper_tab",round(area(upper_tab),1))
print("midSW",round(area(midSW),1))
print("midSE",round(area(midSE),1))
print("landstrip",round(area(landstrip),1))
print("Esouth",round(area(Esouth),1))
print("rsS",round(area(rsS),1))
print("rsM",round(area(rsM),1))
print("lower_tab",round(area(lower_tab),1))
corr = rect(8.43,8.875,28.762,10.775).union(rect(28.762,9.5,39.121,11.0))
print("corridor",round(area(corr),1))
tot = area(west)+area(north_mid)+area(stripN)+area(Enorth)+area(rsN)+area(upper_tab)+area(midSW)+area(midSE)+area(landstrip)+area(Esouth)+area(rsS)+area(rsM)+area(lower_tab)+area(corr)
print("sum regions+corr",round(tot,1),"interior-core",round(INNER.difference(cores).area,1))
