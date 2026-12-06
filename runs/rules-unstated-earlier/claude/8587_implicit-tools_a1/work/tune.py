import json, subprocess, re
P=json.load(open('params.json'))
P['B1']=16.5; P['B2']=32.5
tg=[61,51,62,53,53,61]
for i in (1,3,4): P['u'][i].update(yA=6.6,yK=5.8,yB=8.4,yC=10.3,full=1,ld=2.2)
for i in (2,5): P['u'][i].update(yA=6.2,yK=4.6,yB=8.0,yC=9.6,ld=2.0,full=1)
for it in range(8):
    json.dump(P,open('params.json','w'))
    subprocess.run(['python3','gen.py'],check=True)
    o=subprocess.run(['python3','check.py'],capture_output=True,text=True).stdout
    ar={int(m[0]):float(m[1]) for m in re.findall(r'unit (\d) ([\d.]+) target',o)}
    for i in (1,2,3,4,5):
        w=abs({1:P['B1'],2:P['B1'],3:P['B2'],4:P['B2'],5:48.8}[i]-[0,11.29,22.9,27.47,37.56,42.18][i])
        P['u'][i]['ld']=round(P['u'][i]['ld']+(ar[i]-tg[i])/w,2)
print(o); print(json.dumps(P))
