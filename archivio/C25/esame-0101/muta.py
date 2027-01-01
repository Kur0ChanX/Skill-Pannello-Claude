"""E2 · guasti finti nei controlli: uno alla volta, poi la prova di quel controllo. Sopravvive = nessuna prova se ne accorge.
uso: muta.py <banco> <secondi per controllo> <hook> [<hook>…]   (banco = clone usa e getta)"""
import ast,json,os,random,subprocess,sys,time,shutil
S='/tmp/claude-0/s/765275681647/scratchpad'
banco,secondi,hooks=sys.argv[1],float(sys.argv[2]),sys.argv[3:]
B=f'{S}/esame/banco{banco}'
if not os.path.isdir(B):
    subprocess.run(['git','clone','-q','--shared',S+'/wt-esame',B],check=True)
    subprocess.run(['git','-C',B,'checkout','-q','-B','claude/kit-ramo-definitivo'],check=True)
    subprocess.run(['git','-C',B,'remote','set-url','origin','https://github.com/Kur0ChanX/Skill-Pannello-Claude'],check=True)
    subprocess.run(['git','-C',B,'remote','set-url','--push','origin','nessuno'],check=True)
    subprocess.run(['git','-C',B,'update-ref','refs/remotes/origin/claude/kit-ramo-definitivo','HEAD'],check=True)
OP={ast.Eq:('==','!='),ast.NotEq:('!=','=='),ast.Lt:('<','<='),ast.LtE:('<=','<'),ast.Gt:('>','>='),ast.GtE:('>=','>'),ast.In:('in','not in'),ast.NotIn:('not in','in'),ast.Is:('is','is not'),ast.IsNot:('is not','is')}
def mutanti(src):
    righe=src.encode().splitlines(keepends=True);ini=[0]
    for r in righe: ini.append(ini[-1]+len(r))
    b=src.encode();pos=lambda l,c:ini[l-1]+c
    t=ast.parse(src);out=[]
    def add(tipo,a,z,nuovo,n): out.append((tipo,n.lineno,b[a:z].decode(),nuovo,a,z))
    for n in ast.walk(t):
        if isinstance(n,(ast.If,ast.IfExp,ast.While)) :
            x=n.test;a,z=pos(x.lineno,x.col_offset),pos(x.end_lineno,x.end_col_offset)
            if isinstance(n,ast.While): continue
            add('mai',a,z,'False',n.test);add('sempre',a,z,'True',n.test)
        if isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in OP:
            a,z=pos(n.left.end_lineno,n.left.end_col_offset),pos(n.comparators[0].lineno,n.comparators[0].col_offset)
            v,w=OP[type(n.ops[0])];s=b[a:z].decode()
            if s.count(v)==1: add('confronto',a,z,s.replace(v,w),n)
        if isinstance(n,ast.BoolOp):
            x,y=n.values[0],n.values[1];a,z=pos(x.end_lineno,x.end_col_offset),pos(y.lineno,y.col_offset);s=b[a:z].decode()
            v,w=('and','or') if isinstance(n.op,ast.And) else ('or','and')
            if s.count(v)==1 and '#' not in s: add('e/o',a,z,s.replace(v,w),n)
        if isinstance(n,ast.Constant) and type(n.value) is int and n.value>1: add('numero',pos(n.lineno,n.col_offset),pos(n.end_lineno,n.end_col_offset),str(n.value+1),n)
        if isinstance(n,ast.Return) and isinstance(n.value,ast.Constant) and type(n.value.value) is bool:
            add('ritorno',pos(n.value.lineno,n.value.col_offset),pos(n.value.end_lineno,n.value.end_col_offset),str(not n.value.value),n)
    ok=[]
    for m in out:
        nuovo=b[:m[4]]+m[3].encode()+b[m[5]:]
        try: ast.parse(nuovo.decode()); ok.append((m,nuovo))
        except (SyntaxError,UnicodeDecodeError): pass
    return ok
def prova(h,limite):
    td=f'{B}-tmp';shutil.rmtree(td,ignore_errors=True);os.makedirs(td)
    t=time.time()
    try: r=subprocess.run(['python3','-I',f'{B}/tools/test-{h.replace("_","-")}.py'],cwd=B,capture_output=True,text=True,timeout=limite,env=dict(os.environ,TMPDIR=td,CLAUDE_PROJECT_DIR=B))
    except subprocess.TimeoutExpired: return 'tempo',time.time()-t,''
    return ('verde' if r.returncode==0 else 'rossa'),time.time()-t,(r.stdout+r.stderr)[-300:]
for h in hooks:
    f=f'{B}/.claude/hooks/{h}.py';orig=open(f,encoding='utf-8').read()
    e,dt,c=prova(h,300)
    if e!='verde': print(json.dumps({'hook':h,'base':e,'s':round(dt),'coda':c}),flush=True);continue
    ms=mutanti(orig);random.Random(h).shuffle(ms);n=max(6,int(secondi/max(dt,.5)));ris=[]
    fine=time.time()+secondi
    for m,nuovo in ms[int(os.environ.get('SALTA','0')):][:n]:
        if time.time()>fine and len(ris)>=6: break
        open(f,'wb').write(nuovo)
        e,_,_=prova(h,max(20,dt*3));ris.append((e,*m[:4]))
    open(f,'w',encoding='utf-8').write(orig)
    vivi=[x[1:] for x in ris if x[0]=='verde']
    print(json.dumps({'hook':h,'base':'verde','s':round(dt,1),'possibili':len(ms),'provati':len(ris),'vivi':len(vivi),'elenco':vivi},ensure_ascii=False),flush=True)
