import json,re
txt=open('prompt.md').read()
i=txt.index('{"floor_id"'); 
dec=json.JSONDecoder(); D,_=dec.raw_decode(txt[i:])
