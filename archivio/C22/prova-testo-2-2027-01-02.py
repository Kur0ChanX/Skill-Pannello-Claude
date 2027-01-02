import json,subprocess,os,datetime as D
R='/home/user/Skill-Pannello-Claude';S=os.path.dirname(os.path.abspath(__file__));P=S+'/prog'
def reg(coppie):
    p=f'{S}/t.jsonl';t=D.datetime.now(D.timezone.utc)-D.timedelta(seconds=300);L=[]
    for i,(u,m) in enumerate(coppie):
        L.append({'type':'user','timestamp':(t+D.timedelta(seconds=20*i)).isoformat(),'message':{'role':'user','content':u}})
        if m:L.append({'type':'assistant','timestamp':(t+D.timedelta(seconds=20*i+9)).isoformat(),'message':{'role':'assistant','model':m,'content':[{'type':'text','text':'ok'}]}})
    open(p,'w').write('\n'.join(json.dumps(x,ensure_ascii=False) for x in L)+'\n');return p
def hook(h,d,*a,n=420):
    r=subprocess.run(['python3','-I',f'{R}/.claude/hooks/{h}',*a],input=json.dumps(d),capture_output=True,text=True,env=dict(os.environ,CLAUDE_PROJECT_DIR=P))
    o=(r.stdout.strip() or r.stderr.strip())
    try:
        j=json.loads(o)['hookSpecificOutput'];return j.get('permissionDecision','?')+' · '+(j.get('permissionDecisionReason') or '')[:n]
    except Exception:return o[:n] or 'passa (muto)'

T1=open(R+'/archivio/C22/testo-chat-fable-2027-01-02.txt').read();T2=open(R+'/archivio/C22/testo-chat-fable-opus-2027-01-02.txt').read()
base=[('fai un controllo completo dell app con Fable e ultracode, piu 4 agenti in Fable extra','claude-fable-5-2'),(T1,'claude-fable-5-2'),(T2,'claude-fable-5-2')]
t=reg(base)
b={'session_id':'n1','cwd':P,'transcript_path':t}
print('messaggio →',hook('piano.py',dict(b,prompt=T2),'inizio',n=500))
def ag(nome,ti): print('aiutante',nome,'→',hook('aiutanti.py',dict(b,tool_name='Agent',hook_event_name='PreToolUse',tool_input=dict({'description':'corregge','prompt':'Correggi il problema 3 dell elenco docs/elenco.md, prova e riporta.'},**ti)),n=400))
ag('opus high',{'subagent_type':'general-purpose','model':'opus','effort':'high'})
ag('opus senza effort',{'subagent_type':'general-purpose','model':'opus'})
ag('senza niente',{'subagent_type':'general-purpose'})
ag('analista opus high',{'subagent_type':'analista','model':'opus','effort':'high'})
def wf(m):
    d=dict(b,tool_name='Workflow',hook_event_name='PreToolUse',tool_input={'script':"export const meta={name:'x',description:'y',phases:[{title:'A'}]}\nconst a=await agent('e',"+m+")\nreturn a"})
    for h in ('workflow-mario.py','workflow-motore.py'): print('copione',m,h,'→',hook(h,d,n=300))
wf("{model:'opus',effort:'high'}"); wf("{model:'opus'}"); wf("{}")
