import json,os,subprocess,sys,time,datetime as dt,shutil,glob
C=os.path.dirname(os.path.abspath(__file__)); N=0
def T(m,s=0): return (dt.datetime(2026,12,8,8)+dt.timedelta(minutes=m,seconds=s)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
def riga(q,t,**k):
    global N; N+=1; return {'type':t,'uuid':f'u{N}','timestamp':q,**k}
UM=lambda q,t:riga(q,'user',origin={'kind':'human'},message={'content':t})
IO=lambda q,t,**k:riga(q,'assistant',message={'stop_reason':'end_turn','content':[{'type':'text','text':t}]},**k)
CF=lambda q:riga(q,'system',compactMetadata={'trigger':'auto'})
def tratto(m,nome,n=4): return [UM(T(m,1),f'richiesta {nome}')]+[IO(T(m,2+i),f'lavoro {nome} {i}') for i in range(n)]
def scrivi(f,r,modo='w'):
    with open(f,modo) as g: g.writelines(json.dumps(x)+'\n' for x in r)
def lancia(modo,reg,prog='prog',casa='casa',intero='1000',tetto=60,pre='',**amb):
    env={'PATH':os.environ['PATH'],'HOME':f'{C}/{casa}','CLAUDE_PROJECT_DIR':f'{C}/{prog}','TMPDIR':f'{C}/tmp','PONTE_INTERO':intero,'CLAUDE_CODE_REMOTE_SESSION_ID':'cse_PROVAPROVA1234',**amb}
    cmd=[sys.executable,'-I',f'{C}/{prog}/.claude/hooks/ponte-riassunto.py',modo]
    if pre: cmd=['bash','-c',pre+' "$@"','x']+cmd
    t=time.time()
    try: r=subprocess.run(cmd,input=json.dumps({'transcript_path':reg,'session_id':'s'}),capture_output=True,text=True,env=env,timeout=tetto,cwd=f'{C}/{prog}')
    except subprocess.TimeoutExpired: return None,'TETTO',time.time()-t
    try: o=json.loads(r.stdout)['hookSpecificOutput']['additionalContext']
    except Exception: o=r.stdout
    return o,r.stderr[-300:],time.time()-t
def dir_(reg,casa='casa'): return f'{C}/{casa}/.claude/registri-chat/'+os.path.basename(reg)[:-6]
def guasti(prog='prog'):
    f=f'{C}/{prog}/.git/hook-guasti.log'
    if not os.path.exists(f): return ''
    x=open(f).read(); os.remove(f); return x.strip()
def testa(o,n=330):
    if not o: return repr(o)
    return ' || '.join(x[:n] for x in o.split('\n') if x.startswith(('PONTE','ULTIMA','(ponte','STATO IN','MANCA','ARRIVATO','TITOLO')))
def costr(reg,forza=False):
    env={'PATH':os.environ['PATH'],'HOME':f'{C}/casa','CLAUDE_PROJECT_DIR':f'{C}/prog','TMPDIR':f'{C}/tmp','PONTE_INTERO':'1000'}
    return subprocess.run([sys.executable,'-I',f'{C}/prog/.claude/hooks/ponte-riassunto.py','costruisci',reg,'s']+['forza']*forza,env=env,cwd=f'{C}/prog',capture_output=True,text=True)
