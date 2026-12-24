"""C24-y: mette UN guasto alla volta in un programma del kit e guarda se la SUA prova se ne accorge.
uso: guasti.py <clone> <esito.jsonl> <seme> <programma>:<prova>[+prova]:<quanti> …"""
import ast,json,os,random,subprocess,sys,time
clone,esito,seme=sys.argv[1:4]; QUI=os.path.dirname(os.path.abspath(__file__))
ROV={ast.Eq:'!=',ast.NotEq:'==',ast.Lt:'>=',ast.GtE:'<',ast.Gt:'<=',ast.LtE:'>',ast.In:'not in',ast.NotIn:'in',ast.Is:'is not',ast.IsNot:'is'}
def seg(t,n): return ast.get_source_segment(t,n)
def guasti(t):
    a=ast.parse(t); righe=t.encode().split(b'\n'); inizio=[0]
    for r in righe: inizio.append(inizio[-1]+len(r)+1)
    pos=lambda n:(inizio[n.lineno-1]+n.col_offset,inizio[n.end_lineno-1]+n.end_col_offset)
    out=[]
    for n in ast.walk(a):
        if isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in ROV:
            out.append((pos(n),'(%s %s %s)'%(seg(t,n.left),ROV[type(n.ops[0])],seg(t,n.comparators[0])),n.lineno,'confronto rovesciato'))
        elif isinstance(n,(ast.If,ast.IfExp)):
            out.append((pos(n.test),'(not (%s))'%seg(t,n.test),n.lineno,'condizione rovesciata'))
        elif isinstance(n,ast.BoolOp):
            op=' or ' if isinstance(n.op,ast.And) else ' and '
            out.append((pos(n),'('+op.join('(%s)'%seg(t,v) for v in n.values)+')',n.lineno,'e/o scambiati'))
        elif isinstance(n,ast.Return) and n.value is not None and not isinstance(n.value,ast.Constant):
            out.append((pos(n),'return None',n.lineno,'risposta vuota'))
        elif isinstance(n,ast.Expr) and isinstance(n.value,ast.Call):
            out.append((pos(n),'pass',n.lineno,'passo saltato'))
    return out
for voce in sys.argv[4:]:
    prog,prove,quanti=voce.split(':'); f=os.path.join(clone,prog); buono=open(f,'rb').read(); t=buono.decode()
    tutti=guasti(t); random.Random(seme+prog).shuffle(tutti); fatti=0
    for (i,j),nuovo,riga,tipo in tutti:
        if fatti>=int(quanti): break
        rotto=buono[:i]+nuovo.encode()+buono[j:]
        try: compile(rotto,prog,'exec')
        except (SyntaxError,ValueError): continue
        fatti+=1; visto=None; t0=time.time()
        try:
            open(f,'wb').write(rotto)
            for p in prove.split('+'):
                try: r=subprocess.run([sys.executable,'-I',QUI+'/chiuso.py',sys.executable,'-I','tools/test-%s.py'%p],cwd=clone,capture_output=True,timeout=150).returncode
                except subprocess.TimeoutExpired: r='tempo'
                if r: visto=p; break
        finally: open(f,'wb').write(buono)
        with open(esito,'a') as e: e.write(json.dumps({'prog':prog,'riga':riga,'tipo':tipo,'visto':visto,'era':buono[i:j].decode()[:160],'s':round(time.time()-t0)},ensure_ascii=False)+'\n')
