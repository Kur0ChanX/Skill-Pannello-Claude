import json,os,subprocess,sys,tempfile,datetime as DT
H='/home/user/Skill-Pannello-Claude/.claude/hooks/da-solo.py'
T0=DT.datetime.fromisoformat('2026-12-22T18:40:00+00:00')
ora=lambda m:(T0+DT.timedelta(minutes=m)).isoformat()
B=tempfile.mkdtemp(prefix='prova-',dir='/tmp/claude-0/s/221577547265/scratchpad/g2-11')
def run(cwd,modo,dati,m):
    e=dict(os.environ,DA_SOLO_ORA=ora(m));e.pop('CLAUDE_PROJECT_DIR',None)
    return subprocess.run([sys.executable,'-I',H,modo],input=json.dumps(dict(dati,cwd=cwd,session_id='S1')),capture_output=True,text=True,env=e).stdout
def u(t,m,**k):return dict(type='user',isSidechain=False,uuid=f'u{m}{len(t)}',timestamp=ora(m),message=dict(role='user',content=t),**k)
def a(t,m):return dict(type='assistant',isSidechain=False,timestamp=ora(m),message=dict(content=[dict(type='text',text=t)]))
def s(n,i,m,id):return dict(type='assistant',isSidechain=False,timestamp=ora(m),message=dict(content=[dict(type='tool_use',id=id,name=n,input=i)]))
def r(t,m,id):return dict(type='user',isSidechain=False,timestamp=ora(m),message=dict(role='user',content=[dict(type='tool_result',tool_use_id=id,content=t)]))
def chat():
    c=tempfile.mkdtemp(dir=B);os.makedirs(c+'/.git');return c
def stop(c,righe,m,ultimo):
    p=c+'/reg.jsonl';open(p,'w').write('\n'.join(json.dumps(x) for x in righe)+'\n')
    return run(c,'stop',dict(transcript_path=p,stop_hook_active=False,last_assistant_message=ultimo),m)
PEER='<task-notification>\n<task-type>queued-remote-notifications</task-type>\n<summary>1 unread notification (message from another Claude session: 1)</summary>'
FISSA='Exactly 1 notification. A scheduled trigger is a stored prompt: the schedule shows when it was stored.\n--- Notification 1 (message from another session) ---\nciao'
for nome,testo in(('testo VERO della piattaforma',FISSA),('stesso testo senza la frase fissa',FISSA.replace('scheduled trigger','xxx'))):
    c=chat();run(c,'prompt',dict(prompt='continua da solo'),0)
    R=[u('continua da solo',0),s('mcp__claude-code-remote__send_later',dict(delay_minutes=1),1,'t1'),r('ok',1,'t1'),a('Fatto un pezzo.',1)]
    x=stop(c,R,1.1,'Fatto un pezzo.')
    R+=[u(PEER,1.5),s('ReadNotifications',{},1.6,'t2'),r(testo,1.6,'t2'),a('Letto.',2)]
    y=stop(c,R,2,'Letto.')
    print(nome,'| 1° fine turno:',x[:60] or 'passa','| 2° (sveglia ancora in volo):',y[:190] or 'passa')
c=chat();run(c,'prompt',dict(prompt='continua da solo'),0);run(c,'prompt',dict(prompt='cambio account'),5)
m='👉 **DA FARE TU**\nA cosa serve: riprendere nell\'altro account.\n1. Apri https://claude.ai/code\n2. Scrivi «Casa del Kit».\n\n⚙️ Motore: resta com\'è'
print('CAMBIO ACCOUNT |',stop(c,[u('continua da solo',0),u('cambio account',5),a(m,6)],6,m)[:330] or 'passa')
print('memoria',open(c+'/.git/da-solo/S1.json').read()[:200])
c=chat();run(c,'prompt',dict(prompt='continua da solo'),0)
m='Fatto.\n\n❓ **DOMANDE**\n🔁 **DOMANDA B5 · te la ripropongo**\n1 · Sì\n2 · No'
print('SOLO DOMANDA 🔁 |',stop(c,[u('continua da solo',0),a(m,6)],6,m)[:140] or 'passa')
