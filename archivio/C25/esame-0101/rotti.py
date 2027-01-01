"""E4 · ingressi rotti: ogni hook, ogni evento suo, 24 ingressi malfatti. Mai un crash (uscita diversa da 0/2), mai un blocco senza motivo."""
import json,re,subprocess,sys,os,tempfile,itertools
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1]; parte,parti=map(int,sys.argv[2].split('/'))
s=json.load(open(V+'/.claude/settings.json'))
lav=[]
base={'session_id':'esame','transcript_path':'{T}','cwd':'{R}','permission_mode':'auto'}
def casi(ev,m):
    t=(m or 'Bash').split('|')[0]; 
    b=dict(base,hook_event_name=ev)
    if 'Tool' in ev: b.update(tool_name=t,tool_input={'command':'ls','file_path':'{R}/README.md','content':'x','old_string':'a','new_string':'b','files':['a.png'],'title':'x','description':'d','prompt':'p','script':'x'},tool_response={'stdout':'ok'},tool_use_id='t1')
    if ev=='UserPromptSubmit': b['prompt']='ciao'
    if ev=='Stop': b.update(last_assistant_message='Fatto.',stop_hook_active=False)
    if ev in('SessionStart','PreCompact'): b.update(source='startup',trigger='auto')
    yield 'normale',json.dumps(b)
    yield 'vuoto',''
    yield 'non json','{rotto'
    yield 'lista','[]'
    yield 'null','null'
    yield 'oggetto vuoto','{}'
    yield 'registro assente',json.dumps(dict(b,transcript_path='/non/esiste.jsonl'))
    yield 'registro cartella',json.dumps(dict(b,transcript_path='/tmp'))
    yield 'cwd assente',json.dumps(dict(b,cwd='/non/esiste'))
    for k in list(b):
        if k in('hook_event_name',):continue
        yield f'{k}=null',json.dumps(dict(b,**{k:None}))
        if k in('tool_input','tool_response','prompt','last_assistant_message','tool_name','session_id'):
            yield f'{k}=numero',json.dumps(dict(b,**{k:7}))
            yield f'{k}=lista',json.dumps(dict(b,**{k:['x',None,{'a':1}]}))
    if 'Tool' in ev:
        yield 'surrogato',json.dumps(dict(b,tool_input={'command':'echo \ud83d','file_path':'\ud83d','content':'\ud83d'}))
        yield 'enorme',json.dumps(dict(b,tool_input={'command':'echo '+'x'*400000,'file_path':'a'*5000,'content':'riga\n'*60000}))
        yield 'campi null',json.dumps(dict(b,tool_input={k:None for k in b['tool_input']}))
    if ev=='Stop':
        yield 'messaggio enorme',json.dumps(dict(b,last_assistant_message='❓ DOMANDA '*40000))
        yield 'surrogato',json.dumps(dict(b,last_assistant_message='ciao \ud83d'))
visti=set()
for ev,gs in s['hooks'].items():
    for g in gs:
        for h in g['hooks']:
            m=re.findall(r'([\w-]+\.py)((?: +[\w-]+)*)',h.get('command',''))
            if not m: continue
            k=(ev,(g.get('matcher') or ''),m[0][0],m[0][1].strip())
            if k in visti:continue
            visti.add(k)
            for n,t in casi(ev,g.get('matcher')): lav.append((k,n,t))
lav=[x for i,x in enumerate(sorted(lav,key=lambda x:x[0][2])) if i%parti==parte]
REPO=f'{V}/../esame/finto{parte}'
if not os.path.isdir(REPO): subprocess.run(['git','clone','-q','--no-hardlinks','--depth','1','file://'+V,REPO],check=True); subprocess.run(['git','-C',REPO,'remote','remove','origin'])
def gira(x):
    (ev,m,f,arg),n,t=x
    with tempfile.TemporaryDirectory(dir=f'{V}/../esame') as td:
        open(td+'/t.jsonl','w').write(json.dumps({'type':'user','timestamp':'2027-01-01T10:00:00Z','origin':{'kind':'human'},'message':{'role':'user','content':'ciao'}})+'\n')
        t=t.replace('{T}',td+'/t.jsonl').replace('{R}',REPO)
        env={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; env.update(CLAUDE_PROJECT_DIR=REPO,TMPDIR=td,HOME=td,CLAUDE_CODE_REMOTE='true')
        try:r=subprocess.run(['python3','-I',f'{REPO}/.claude/hooks/{f}',*arg.split()],input=t,capture_output=True,text=True,timeout=40,env=env,cwd=REPO)
        except subprocess.TimeoutExpired:return x,'TEMPO',''
    o=r.stdout.strip()
    if 'Traceback' in r.stderr or r.returncode not in(0,2): return x,'CRASH',r.stderr[-260:]
    if o.startswith('{'):
        try: json.loads(o)
        except ValueError: return x,'JSON ROTTO',o[:200]
    if (r.returncode==2 or '"deny"' in o) and n!='normale': return x,'FERMA',(r.stderr or o)[:200]
    return x,'ok',''
with ThreadPoolExecutor(2) as ex: ris=list(ex.map(gira,lav))
from collections import Counter
print(len(ris),Counter(r[1] for r in ris))
for (k,n,_),e,d in ris:
    if e!='ok': print('*',e,k[2],k[3],k[0],'|',n,'|',d.replace('\n',' ')[-230:])
