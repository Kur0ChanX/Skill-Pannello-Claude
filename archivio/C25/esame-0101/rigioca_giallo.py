"""E3a · i messaggi finali veri rigiocati contro i controlli di fine turno di oggi (149) e del 150, con le carte e il registro di allora."""
import json,os,subprocess,sys,shutil,tempfile
S='/tmp/claude-0/s/765275681647/scratchpad';P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
VERS={'149':'/home/user/Skill-Pannello-Claude','cura':S+'/wt-cura'}
HOOK=['titolo-giallo'] if sys.argv[2:] else ['domande-chiare','titolo-giallo','lingua-check','promesse','foto-chieste','nastro-check','notifiche-lette','cancello-fatto','turno-breve','da-solo']
parte,parti=map(int,sys.argv[1].split('/'))
turni=json.load(open(S+'/esame/ultimi.json'));turni=[t for i,t in enumerate(turni) if i%parti==parte][::-1]
B=f'{S}/esame/stato{parte}'
if not os.path.isdir(B):
    subprocess.run(['git','clone','-q','--shared',VERS['149'],B],check=True);subprocess.run(['git','-C',B,'remote','set-url','--push','origin','nessuno'])
R=f'{S}/esame/registro{parte}.jsonl';shutil.copy(P,R)
ini=[0]
with open(R,'rb') as f:
    for l in f: ini.append(ini[-1]+len(l))
out=[]
import datetime
for t in turni:
    g=(datetime.datetime.fromisoformat(t['ora'][:19])+datetime.timedelta(hours=1)).strftime('%d/%m')
    os.truncate(R,ini[t['i']])
    c=subprocess.run(['git','-C',VERS['149'],'rev-list','-1','--first-parent','--before='+t['ora'],'HEAD'],capture_output=True,text=True).stdout.strip()
    subprocess.run(['git','-C',B,'checkout','-q','--force','-B','claude/kit-ramo-definitivo',c],check=True)
    subprocess.run(['git','-C',B,'update-ref','refs/remotes/origin/claude/kit-ramo-definitivo',c])
    r={}
    for v in VERS:
        for h in HOOK:
            with tempfile.TemporaryDirectory(dir=S+'/esame') as td:
                env=dict(os.environ,CLAUDE_PROJECT_DIR=B,TMPDIR=td,HOME=td,TITOLO_GIALLO_OGGI=g)
                d={'session_id':'ebd0bd09-540c-5ff8-94b8-75704982f15f','transcript_path':R,'cwd':B,'hook_event_name':'Stop','stop_hook_active':False,'last_assistant_message':t['testo'],'permission_mode':'auto','background_tasks':[]}
                x=subprocess.run(['python3','-I',f'{VERS[v]}/.claude/hooks/{h}.py'],input=json.dumps(d),capture_output=True,text=True,timeout=60,env=env,cwd=B)
                fermo=x.returncode==2 or '"block"' in x.stdout
                if fermo or x.returncode not in(0,2) or 'Traceback' in x.stderr: r[f'{v} {h}']=(x.returncode,(x.stderr or x.stdout)[:500])
    out.append({'ora':t['ora'][:16],'allora':[e[:200] for e in t['errori']],'adesso':r,'testo':t['testo'][:4000]})
os.remove(R)
json.dump(out,open(f'{S}/esame/giallo-{parte}.json','w'),ensure_ascii=False)
print(parte,len(out),sum(1 for o in out if o['adesso']))
