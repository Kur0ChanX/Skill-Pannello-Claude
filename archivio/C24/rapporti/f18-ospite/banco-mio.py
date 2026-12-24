# banco mio: A = kit senza la cura, B = con la cura, C = casa con la cura. Stessi difetti in tutti.
import os,subprocess,sys,concurrent.futures as cf
S='/tmp/claude-0/s/221577547265/scratchpad'
def sh(c,d=None): return subprocess.run(c,shell=True,cwd=d,capture_output=True,text=True)
def prepara(nome,da,casa):
    d=f'{S}/b455-mio/{nome}'
    if not os.path.isdir(d):
        sh(f'git clone -q {da} {d}')
        if not casa: sh('git rm -rq --cached casa && mv casa ../casa-tolta-'+nome,d)
    return d
def semina(d,quale):
    sh('git checkout -q -- docs CLAUDE.md .github .claude tools 2>/dev/null; git stash list',d)
    p=lambda x: os.path.join(d,x)
    if quale=='promesse':
        t=open(p('docs/DA-FARE.md'),encoding='utf-8').read().split('\n'); i=max(i for i,r in enumerate(t) if r.startswith('| C2'))
        t.insert(i+1,'| C999 | 24/12 · **Prova** 👁 Lo vedi: da qualche parte | Claude | 🟡 |'); open(p('docs/DA-FARE.md'),'w',encoding='utf-8').write('\n'.join(t))
    if quale=='kit-rotto':
        f=p('.claude/hooks/promesse.py'); t=open(f,encoding='utf-8').read()
        import re
        n=t.replace('--controlla" in','--controlla" in',1); k=re.search(r'\ndef controlla\w*\([^\n]*\n',t)
        t=t[:k.end()]+'    raise RuntimeError("guasto del kit")\n'+t[k.end():]; open(f,'w',encoding='utf-8').write(t)
    if quale=='tetti': open(p('CLAUDE.md'),'a',encoding='utf-8').write('\n'+'Riga lunga di prova del progetto. '*700)
    if quale=='tag': open(p('.github/workflows/uscita.yml'),'w').write("name: uscita\non:\n  push:\n    tags: ['v*']\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ciao\n")
    if quale=='prove-yml': open(p('.github/workflows/prove.yml'),'w').write("name: prove\non:\n  workflow_dispatch:\njobs:\n  altro:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ciao\n")
    if quale=='scorte':
        f=p('.github/workflows/pulisci-scorte.yml'); t=open(f,encoding='utf-8').read()
        t='\n'.join(r for r in t.split('\n') if 'archivio-messaggi' not in r); open(f,'w',encoding='utf-8').write(t)
PROVA={'sano':None,'promesse':'promesse','kit-rotto':'promesse','tetti':'tetti','tag':'giri-fermi','prove-yml':'scegli-giro','scorte':'archivio-messaggi'}
def giro(nome,d):
    for q,t in PROVA.items():
        if not t: continue
        semina(d,q); r=subprocess.run([sys.executable,'-I',f'tools/test-{t}.py'],cwd=d,capture_output=True,text=True,timeout=200)
        u=r.stdout+r.stderr; av=[x for x in u.splitlines() if x.startswith('AVVISO (file del progetto')]
        print(f'{nome:7} {q:10} {"ROSSA" if r.returncode else "verde"} · avvisi {len(av)}'+(f' · {av[0][43:170]}' if av else ''),flush=True)
        if q in('tag','prove-yml'): os.path.exists(f'{d}/.github/workflows/uscita.yml') and os.rename(f'{d}/.github/workflows/uscita.yml',f'{S}/b455-mio/uscita-{nome}.yml')
G=[('senza',prepara('A',S+'/mio-entra',False)),('con',prepara('B',S+'/pacchetto',False)),('casa',prepara('C',S+'/pacchetto',True))]
with cf.ThreadPoolExecutor(2) as e: list(e.map(lambda x: giro(*x),G))
