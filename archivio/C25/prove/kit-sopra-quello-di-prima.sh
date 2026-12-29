# dal vero: un progetto coi file veri del 145, il kit di questa copia al posto del 146
set -e
S=/tmp/claude-0/s/765275681647/scratchpad; rm -r $S/v146 2>/dev/null || true; mkdir -p $S/v146/fonte $S/v146/casa; cd $S/wt-147
python3 -I casa/guscio/impacchetta.py $S/v146/fonte --numero 147 > /dev/null
python3 - <<'PY'
import json,os,shutil,subprocess
S='/tmp/claude-0/s/765275681647/scratchpad/v146'; R='/home/user/Skill-Pannello-Claude'
j=json.load(open(S+'/fonte/stabile.json')); C=S+'/casa/.kit-ynoy'; os.makedirs(C+'/k'); shutil.unpack_archive(f"{S}/fonte/{j['file']}",C+'/k','gztar',filter='data'); os.symlink(C+'/k',C+'/corrente')
P=S+'/prog'; os.makedirs(P); g=lambda *a,d=P: subprocess.run(['git','-c','user.name=x','-c','user.email=x@example.com',*a],cwd=d,capture_output=True,text=True)
g('init','-q','-b','lavoro')
restano=['.claude/hooks/scorta.py','tools/archivio-messaggi.py','tools/pulisci-scorte.py']
for f in restano:
    os.makedirs(os.path.dirname(f'{P}/{f}'),exist_ok=True); open(f'{P}/{f}','wb').write(subprocess.run(['git','show',f'b8c298ea:{f}'],cwd=R,capture_output=True).stdout)
json.dump({'dal':'28/12/2026','restano':restano},open(P+'/.claude/kit-unico.json','w'),indent=2); open(P+'/CLAUDE.md','w').write('@docs/kit-progetto/REGOLE.md\n')
g('add','-A'); g('commit','-qm','col 145')
r=subprocess.run(['python3','-I',C+'/corrente/attiva.py','evento','SessionStart','dopo','nuovo'],input='{}',capture_output=True,text=True,env=dict(os.environ,HOME=S+'/casa',CLAUDE_PROJECT_DIR=P))
print([x for x in r.stdout.split('\n') if 'file veri' in x][:1], r.stderr[-300:])
print(g('status','-s').stdout); print(open(P+'/.claude/kit-unico.json').read())
g('commit','-qam','pari'); print('pulito:',g('status','-s').stdout=='')
subprocess.run(['git','clone','-q',P,S+'/ci']); 
for f in ('tools/archivio-messaggi.py','tools/pulisci-scorte.py'):
    r=subprocess.run(['python3','-I',f,'--help'],cwd=S+'/ci',capture_output=True,text=True); print(f,r.returncode,(r.stderr or 'parte').strip()[-90:])
r=subprocess.run(['python3','-I','-c','import sys;sys.path.insert(0,".claude/hooks");import scorta;print("scorta: mittente",scorta.mittente is not None,"messaggio",scorta.messaggio is not None)'],cwd=S+'/ci',capture_output=True,text=True); print(r.stdout,r.stderr[-200:])
PY
