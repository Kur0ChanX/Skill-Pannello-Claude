# python3 -I tempi.py: fasi su un registro finto con un tratto da 10 MB, con e senza lavoro dopo `prima`
import json,os,subprocess,sys,tempfile,time,shutil,pathlib
B=pathlib.Path(__file__).resolve().parent; C=B/'copia'
d=pathlib.Path(tempfile.mkdtemp(prefix='tempi-',dir=B/'tmp')); p=d/'prog'
for x in ('tools','.claude/hooks','docs'): (p/x).mkdir(parents=True)
for x in ('ponte-riassunto.py','scorta.py'): shutil.copy(C/'.claude/hooks'/x,p/'.claude/hooks'/x)
shutil.copy(C/'tools/cerca-chat.py',p/'tools/cerca-chat.py'); subprocess.run(['git','init','-q',str(p)]); n=0
def riga(tipo,ora=None,**k):
    global n; n+=1; return {'type':tipo,'uuid':f'u{n}','timestamp':time.strftime('%Y-%m-%dT%H:%M:%S.000Z',time.gmtime(ora or 1.796e9+n)),**k}
def io(i,ora=None): return riga('assistant',ora,message={'stop_reason':'end_turn' if i%20==0 else None,'content':[{'type':'text','text':f'B{i%300} '+'parola '*130},{'type':'tool_use','id':f't{n}','name':'Bash','input':{'command':f'grep -n x file{i%90}.py'}}]})
def esito(ora=None): return riga('user',ora,message={'content':[{'type':'tool_result','tool_use_id':f't{n-1}','content':'riga di uscita '*230}]})
def um(t,ora=None): return riga('user',ora,origin={'kind':'human'},message={'content':t})
def tratto(k,coppie): return [um(f'richiesta {k}')]+[f(i) if f is io else f() for i in range(coppie) for f in (io,esito)]
conf=lambda ora=None: riga('system',ora,compactMetadata={'trigger':'auto'})
r=[]
for k in range(3): r+=tratto(k,2000)+[conf()]
base=r+tratto('grande',2000)
peso_t=sum(len(json.dumps(x))+1 for x in base[len(r):])
env={'PATH':os.environ['PATH'],'HOME':str(d/'casa'),'CLAUDE_PROJECT_DIR':str(p),'PONTE_INTERO':'1000000'}
def vai(modo,nome):
    t=time.time(); o=subprocess.run([sys.executable,'-I',str(p/'.claude/hooks/ponte-riassunto.py'),modo],input=json.dumps({'transcript_path':str(d/nome),'session_id':'s'}),capture_output=True,text=True,env=env,cwd=p); assert o.stdout.strip(),o.stderr; return round(time.time()-t,2),o.stdout
S=lambda nome,x:(d/nome).write_text(''.join(json.dumps(y)+'\n' for y in x))
print('tratto',round(peso_t/1e6,1),'MB')
for giro in range(3):
    nome=f'g{giro}.jsonl'; S(nome,r[:-1]+[]); vai('prima',nome)
    f=d/'casa/.claude/registri-chat'/f'g{giro}'/'riassunti.jsonl'; t0=time.time()
    while time.time()-t0<30 and not (f.exists() and '"costruttore"' in f.read_text()): time.sleep(.1)
    S(nome,r); S(nome,base)
    t1,_=vai('prima',nome); t1b,_=vai('prima',nome)
    com=[vai(m,nome) for m in ('dopo','dopo2')]
    ora=time.time()+3
    S(nome,base+[um('ARRIVATA',ora)]+[f(i,ora+i) if f is io else f(ora+i) for i in range(25) for f in (io,esito)])
    rin=[vai(m,nome) for m in ('dopo','dopo2')]
    assert 'ARRIVATA' in rin[0][1] and 'ARRIVATA' not in com[0][1] and 'COSTRUZIONE' not in rin[0][1]
    print('giro',giro,'prima',t1b,'| senza rinfresco: dopo',com[0][0],'dopo2',com[1][0],'| col rinfresco: dopo',rin[0][0],'dopo2',rin[1][0])
