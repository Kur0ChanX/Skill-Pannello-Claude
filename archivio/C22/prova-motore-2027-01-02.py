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
print('== RIPIEGO DI SICUREZZA')
b={'session_id':'rip1','cwd':P}
t=reg([('fai il lavoro','claude-fable-5-2')]);print('Fable     →',hook('piano.py',dict(b,transcript_path=t,prompt='avanti'),'inizio',n=200))
hook('fermo-fable.py',dict(b,from_model='claude-fable-5-2',to_model='claude-opus-4-8',source='auto',requested_model=None),'cambio')
t=reg([('fai il lavoro','claude-fable-5-2'),('avanti','claude-opus-4-8')])
print('da solo a Opus 4.8 →',hook('piano.py',dict(b,transcript_path=t,prompt='avanti'),'inizio'))
print('stato:',open(P+'/.git/fermo-fable-rip1.json').read())
print('== VAI CON FABLE a piano sigillato')
for nome,msg in (('corto','vai con Fable'),('lungo','Correzione per questa chat. Vai con Fable fino in fondo, non fermarti per passare a Opus, e gli aiutanti che ti ho chiesto girano su Fable con pensiero extra, scritto in ogni lancio.')):
    b={'session_id':'pp'+nome,'cwd':P};json.dump({'file':'docs/lavori-in-corso/C1.md'},open(P+f'/.git/piano-pronto-pp{nome}.json','w'))
    t=reg([('fai il piano','claude-fable-5-2')]);print(nome,'→',hook('piano.py',dict(b,transcript_path=t,prompt=msg),'inizio',n=260))
print('== COPIONI (Ultracode)')
M="export const meta={name:'x',description:'y',phases:[{title:'A'}]}\nconst a=await agent('e',{model:'fable',effort:'xhigh'})\nreturn a"
for u in ('usa ultracode','fallo con Fable e Ultra Code','usa Fable ultracod','lavora con Fable','metti altri 4 agenti in Fable extra'):
    t=reg([(u,'claude-fable-5-2')]);print(repr(u),'→',hook('workflow-mario.py',{'session_id':'w','cwd':P,'transcript_path':t,'tool_name':'Workflow','hook_event_name':'PreToolUse','tool_input':{'script':M}},n=230))
