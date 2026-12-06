import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from framework import *

def facade_len(poly):
    # length of room boundary lying on interior boundary (facade)
    ib=interior.boundary
    # sample room boundary, count parts near interior boundary
    rb=poly.boundary
    # intersection of room boundary with interior boundary buffer
    near=ib.buffer(0.02)
    inter=rb.intersection(near)
    return inter.length

def check_room(r):
    lab=r['label']; p=r['poly']; t=lab['type']
    if p is None: return [f"{t}: MISSING"]
    a=p.area; w,h=minrect_dims(p); short=min(w,h); long=max(w,h)
    errs=[]
    fill=a/(w*h) if w*h>0 else 0
    if t=='living':
        if a<10: errs.append(f'living.size {a:.1f}')
        if short<3.23: errs.append(f'living.width.built {short:.2f}')
        if short<0.37*long: errs.append(f'living.proportion')
        if fill<0.75: errs.append(f'living.fill {fill:.2f}')
        if long>2.05*short: errs.append(f'living.prop2 {long/short:.2f}')
        fl=facade_len(p)
        if fl<1.0: errs.append(f'living.facade {fl:.2f}')
        if fl*1.4<a/10: errs.append(f'living.glazing')
    if t=='bedroom':
        if a<10: errs.append(f'bed.size {a:.1f}')
        if short<2.36: errs.append(f'bed.width {short:.2f}')
        if short<0.48*long: errs.append(f'bed.proportion {short/long:.2f}')
        if fill<0.75: errs.append(f'bed.fill {fill:.2f}')
        fl=facade_len(p)
        if fl<1.0: errs.append(f'bed.facade {fl:.2f}')
        if fl*1.4<a/10: errs.append(f'bed.glazing')
    if t=='bathroom':
        if short<1.2: errs.append(f'bath.width {short:.2f}')
    if t=='kitchen':
        if fill<0.759: errs.append(f'kitchen.fill {fill:.2f}')
    return errs
