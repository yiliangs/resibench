exec(open('setup.py').read())
print(math.degrees(ang))
for p in d['outline']: print(p, [round(a,2) for a in tl(p)])
for co in d['cores']:
    print(co['type'])
    for p in co['polygon']: print('  ',[round(a,2) for a in tl(p)])
