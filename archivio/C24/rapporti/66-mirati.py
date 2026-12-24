"""C24-y: rimette i guasti sfuggiti (o quelli di una lista) e guarda se ORA la prova li vede.
uso: mirati.py <clone> <esiti.jsonl> <uscita.jsonl> <prova>=<pezzo del nome del programma> …"""
import json,os,subprocess,sys,time,importlib.util
QUI=os.path.dirname(os.path.abspath(__file__)); clone,ein,eout=sys.argv[1:4]
src=open(QUI+'/guasti.py',encoding='utf-8').read().split("for voce in sys.argv[4:]")[0].replace("clone,esito,seme=sys.argv[1:4]; ","")
g={'__file__':QUI+'/guasti.py'}; exec(compile(src,'guasti','exec'),g)
mappa=dict(x.split('=')[::-1] for x in sys.argv[4:])
for p in {q for v in mappa.values() for q in v.split('+')}:  # senza guasto deve essere verde, sennò «visto» non vale niente
    if subprocess.run([sys.executable,'-I',QUI+'/chiuso.py',sys.executable,'-I','tools/test-%s.py'%p],cwd=clone,capture_output=True).returncode: sys.exit('ROSSA SENZA GUASTO: '+p)
for r in open(ein,encoding='utf-8'):
    d=json.loads(r)
    if d['visto']: continue
    prove=[p for k,p in mappa.items() if k in d['prog']]
    if not prove: continue
    f=os.path.join(clone,d['prog']); buono=open(f,'rb').read()
    cand=[(abs(x[2]-d['riga']),x) for x in g['guasti'](buono.decode()) if x[3]==d['tipo'] and buono[x[0][0]:x[0][1]].decode()[:160]==d['era']]
    if not cand: print('SPARITO',d['prog'],d['riga'],d['era'][:60]); continue
    (i,j),nuovo,riga,tipo=min(cand)[1]; visto=None; t0=time.time()
    try:
        open(f,'wb').write(buono[:i]+nuovo.encode()+buono[j:])
        for p in prove[0].split('+'):
            try: rc=subprocess.run([sys.executable,'-I',QUI+'/chiuso.py',sys.executable,'-I','tools/test-%s.py'%p],cwd=clone,capture_output=True,timeout=110).returncode
            except subprocess.TimeoutExpired: rc='tempo'
            if rc: visto=p; break
    finally: open(f,'wb').write(buono)
    print('VISTO ' if visto else 'NO    ',os.path.basename(d['prog']),riga,tipo,'|',d['era'][:70].replace('\n',' '),'|',round(time.time()-t0),'s',flush=True)
    open(eout,'a').write(json.dumps(dict(d,ora=visto),ensure_ascii=False)+'\n')
