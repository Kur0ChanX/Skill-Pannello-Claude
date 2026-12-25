import json,glob
for f in sorted(glob.glob('/tmp/claude-0/s/221577547265/scratchpad/guscio-vero/prove/richieste/r*.json')):
    t=json.dumps(json.load(open(f)),ensure_ascii=False); print(f[-9:],len(t)//1000,'k regole:',t.count('Un solo ramo di lavoro per progetto'),'CLAUDE.md:',t.count('lavoro/CLAUDE.md'),'guida:',t.count('chat-parallela'),'analista:',t.count('analista: Rapporti'),'kit acceso:',t.count('acceso da')+t.count('acceso dal'))
