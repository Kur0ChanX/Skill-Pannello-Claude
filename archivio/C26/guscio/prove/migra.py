"""Prova: rende PRONTO un progetto finto (via le copie, segnale, impostazioni senza i controlli del kit)."""
import json,os,subprocess,sys
P,W=sys.argv[1:3]; sys.path.insert(0,W+'/casa/guscio'); import impacchetta as i
def g(*a): return subprocess.run(['git','-C',P,'-c','user.name=x','-c','user.email=x@x',*a],capture_output=True,text=True)
via=[p for p in i.elenco() if os.path.exists(os.path.join(P,p))]
g('rm','-q','--',*via)
s=json.load(open(P+'/.claude/settings.json')); s['hooks']={}
os.makedirs(P+'/.claude/kit',exist_ok=True); open(P+'/.claude/kit/guscio.py','w').write(open(W+'/casa/guscio/guscio.py').read())
for ev,t in (('SessionStart',60),('UserPromptSubmit',30)):
    s['hooks'][ev]=[{'hooks':[{'type':'command','timeout':t,'command':f'[ -f "$HOME/.kit-ynoy/guscio.py" ] || python3 -I "$CLAUDE_PROJECT_DIR/.claude/kit/guscio.py" {ev} 2>/dev/null || true'}]}]
json.dump(s,open(P+'/.claude/settings.json','w'),indent=1)
open(P+'/.claude/kit-unico.json','w').write('{"canale": "stabile"}\n')
g('add','-A'); print(g('commit','-qm','pronto').stderr[:200], len(via),'copie tolte'); print(g('status','-s').stdout[:200])
