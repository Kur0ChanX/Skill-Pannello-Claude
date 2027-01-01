"""E3b · rigioca i comandi veri contro i controlli PreToolUse: storia, 149, 150."""
import json,re,subprocess,sys,os,tempfile
from concurrent.futures import ThreadPoolExecutor
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
S='/tmp/claude-0/s/765275681647/scratchpad'
VERS={'149':'/home/user/Skill-Pannello-Claude','150':S+'/wt-esame'}
HOOK=sys.argv[1]; FILTRO=re.compile(sys.argv[2])
ch={};esito={}
for l in open(P,errors='ignore'):
    try:o=json.loads(l)
    except:continue
    if o.get('type')=='assistant':
        for b in (o.get('message') or {}).get('content') or []:
            if isinstance(b,dict) and b.get('type')=='tool_use' and FILTRO.fullmatch(b['name']): ch[b['id']]=(o['timestamp'],b['name'],b['input'])
    elif o.get('type')=='user':
        c=(o.get('message') or {}).get('content')
        if isinstance(c,list):
            for b in c:
                if isinstance(b,dict) and b.get('type')=='tool_result':
                    s=b.get('content'); s=s if isinstance(s,str) else ' '.join(x.get('text','') for x in s or [] if isinstance(x,dict))
                    esito[b['tool_use_id']]=(bool(b.get('is_error')),s[:300])
def prova(ver,tid):
    t,n,i=ch[tid]
    with tempfile.TemporaryDirectory(dir=S+'/esame') as td:
        env=dict(os.environ,CLAUDE_PROJECT_DIR=VERS[ver],TMPDIR=td)
        d={'session_id':'esame-'+tid,'transcript_path':td+'/vuoto.jsonl','cwd':VERS['149'],'hook_event_name':'PreToolUse','tool_name':n,'tool_input':i,'tool_use_id':tid,'permission_mode':'auto'}
        open(td+'/vuoto.jsonl','w').close()
        try:r=subprocess.run(['python3','-I',f'{VERS[ver]}/.claude/hooks/{HOOK}'],input=json.dumps(d),capture_output=True,text=True,timeout=60,env=env,cwd=VERS['149'])
        except subprocess.TimeoutExpired:return ('TEMPO','')
    o=r.stdout.strip();neg=r.returncode==2 or '"deny"' in o or '"ask"' in o
    if r.returncode not in(0,2): return ('ROTTO',(r.stderr or o)[-300:])
    return ('FERMA' if neg else ('AVVISO' if o else 'passa'),(r.stderr if r.returncode==2 else o)[:400])
ids=list(ch)
with ThreadPoolExecutor(4) as ex:
    ris={v:dict(zip(ids,ex.map(lambda t,v=v:prova(v,t),ids))) for v in VERS}
from collections import Counter
print(HOOK,len(ids),{v:dict(Counter(x[0] for x in r.values())) for v,r in ris.items()})
nome=HOOK.replace('.py','')
for t in ids:
    a,b=ris['149'][t],ris['150'][t]; storia=esito.get(t,(None,''))
    fermato_allora=storia[0] and 'hook error' in storia[1]
    if a[0]!=b[0] or a[0] in('ROTTO','TEMPO') or (a[0]=='FERMA')!=bool(fermato_allora and nome.split('-')[0].lower() in storia[1].lower()):
        print('*',ch[t][0][:16],'| allora',('ferma' if fermato_allora else 'passa'),'| 149',a[0],'| 150',b[0],'|',json.dumps(ch[t][2],ensure_ascii=False)[:170].replace('\n',' '),'||',(a[1] or b[1])[:170].replace('\n',' '))
json.dump({v:{t:list(x) for t,x in r.items()} for v,r in ris.items()},open(f'{S}/esame/pre-{nome}.json','w'))
