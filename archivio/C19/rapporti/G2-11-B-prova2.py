import os,sys,json,subprocess
C='/tmp/claude-0/s/221577547265/scratchpad/g2-11/copia'
src=open(C+'/tools/test-fine-turno.py').read().split('aspetta()\nsalva()')[0]
__file__=C+'/tools/test-fine-turno.py'
exec(src)
H=C+'/.claude/hooks/'
AMB={k:v for k,v in os.environ.items() if k not in('FORMA_FERMA','CLAUDE_PROJECT_DIR')};AMB['CLAUDE_CODE_REMOTE_SESSION_ID']='session_X'
SID='01AAAAAAAAAA'
def ft(*x,voci=()):
    with open(REG,'w') as f:
        for v in [{'type':'assistant','message':{'content':[{'type':'tool_use','name':'mcp__x__set_session_title','input':{'session_id':'session_X','title':'📗 🧩 Prova r1 ❓1 · lavoro'}}]}},{'type':'user','uuid':'u1','message':{'role':'user','content':'vai'}},*voci]:f.write(json.dumps(v)+'\n')
    e=dict(AMB,CLAUDE_CODE_REMOTE_SESSION_ID='cse_01AAAAAAAAAAxyz')
    return subprocess.run([sys.executable,'-I',C+'/tools/fine-turno.py','--progetto',P,'--registro',REG,*x],capture_output=True,text=True,env=e).stdout
def stop(h,msg,*m,sid='cse_01AAAAAAAAAAxyz'):
    e=dict(AMB,CLAUDE_CODE_REMOTE_SESSION_ID=sid,CLAUDE_PROJECT_DIR=P)
    r=subprocess.run([sys.executable,'-I',H+h,*m],input=json.dumps(dict(session_id='SESS',transcript_path=REG,cwd=P,stop_hook_active=False,last_assistant_message=msg)),capture_output=True,text=True,env=e,cwd=P)
    return (r.stdout+r.stderr).strip()[:330] or 'PASSA'
def piano(*v):
    os.makedirs(P+'/docs/richieste',exist_ok=True)
    open(P+f'/docs/richieste/2026-12-{SID}.md','w').write(''.join(f'2026-12-13 09:1{i} · {SID} · 1/1 · {e} · «{p}»'+(f' · {d}' if d else '')+'\n' for i,(e,p,d) in enumerate(v)))
S=P+'/.git/da-solo/SESS.json';os.makedirs(os.path.dirname(S),exist_ok=True)
def acceso(**k):json.dump(dict({"attivo":True,"fino":"2099-01-01T00:00:00+00:00","ultimo_mario":"2098-12-31T23:00:00+00:00","giri":0},**k),open(S,'w'))
os.environ['DA_SOLO_ORA']=AMB['DA_SOLO_ORA']='2098-12-31T23:10:00+00:00'
open(P+'/.git/scorta-msg.md','w').write('vai')
NUOVA=f"- {OGGI} · 📒 Prova r1 · 📮 B9 · ❓ la nuova: 1 · Blu · 2 · Rosso"
VECCHIA="- 01/12 · 📒 Prova r1 · 📮 B5 · ❓ la vecchia: 1 · Sì · 2 · No"
print('=== A · domanda nuova, modo da solo acceso, una voce libera nel piano')
aspetta(NUOVA);piano(('coda','metti il logo nuovo','p1'));salva();acceso()
print(ft('--domanda','B9')[:900])
print('--- Stop da-solo:',stop('da-solo.py','Fatto.\n\n❓ **DOMANDE**\n**DOMANDA B9 · la nuova**\n1 · Blu\n2 · Rosso','stop'))
print('=== B · domanda rimandata (B5), lavoro libero finito, modo acceso da ordine di Mario')
aspetta(VECCHIA);piano(('aspetta','scegli il colore','B5'));salva();acceso(dal_piano=False)
print(ft()[:900])
F='✅ FATTO\nTutto il resto.\nCercato: piano, Da fare, occhio critico; resta solo lavoro che aspetta Mario.\nLAVORO FINITO\n\n⚙️ Motore: resta com\'è'
print('--- Stop domande-chiare:',stop('domande-chiare.py',F));print('--- Stop da-solo:',stop('da-solo.py',F,'stop'));print('memoria:',open(S).read()[:260])
print('=== C · uguale, ma modo acceso dal piano')
acceso(dal_piano=True)
print('--- Stop da-solo:',stop('da-solo.py','✅ FATTO\nTutto il resto.','stop'))
print('--- Stop domande-chiare (prima che da-solo spenga):',(acceso(dal_piano=True),stop('domande-chiare.py','✅ FATTO\nTutto il resto.',sid='session_X'))[1])
print('=== D · controprova: modo spento, stessa domanda B5')
os.remove(S);print('DOMANDA B5' in ft(),'| Stop:',stop('domande-chiare.py','✅ FATTO\nTutto il resto.',sid='session_X')[:120])
