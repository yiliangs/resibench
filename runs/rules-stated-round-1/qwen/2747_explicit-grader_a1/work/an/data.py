import json, re
txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
D = json.loads(m.group(1))
