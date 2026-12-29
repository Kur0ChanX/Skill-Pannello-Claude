"""Per ogni prova del kit che un lavoro automatico del progetto nomina: copia spoglia coi soli file che `servono` lascia → verde?"""
import importlib.util, os, subprocess, sys, tempfile, shutil, concurrent.futures as cf
P = os.getcwd()
m = importlib.util.spec_from_file_location('passa', 'tools/passa-al-kit-unico.py'); passa = importlib.util.module_from_spec(m); m.loader.exec_module(passa)
elenco = [r.split(None, 1) for r in open('casa/elenco.txt', encoding='utf-8') if r.strip() and not r.startswith('#')]
file = sorted({p.strip() for _, p in elenco if os.path.isfile(p.strip())})
kit = [p for p in file if not p.startswith(('.github/', 'docs/'))]
prove = [p for p in kit if os.path.basename(p).startswith('test-') and p.endswith('.py')]
def una(p):
    d = tempfile.mkdtemp(prefix='nuda-', dir=sys.argv[1])
    try:
        os.makedirs(d + '/.github/workflows'); open(d + '/.github/workflows/prove.yml', 'w').write(f'run: python3 -I {p}\n')
        os.chdir(P)
        # stessa funzione del passaggio: chi la nomina è il lavoro automatico del progetto
        return p, d
    finally:
        pass
esiti = []
for p in prove:
    vero = passa.leggi
    trovati = set(); 
    # semina con la sola prova
    passa.leggi = lambda q, v=vero, p=p: f'python3 -I {p}' if q == 'FINTO.yml' else v(q)
    open('FINTO.yml', 'w').write('x')
    try: trovati = passa.servono(kit, set(kit) | {'FINTO.yml'})
    finally: os.remove('FINTO.yml'); passa.leggi = vero
    d = tempfile.mkdtemp(prefix='nuda-', dir=sys.argv[1])
    for q in trovati:
        os.makedirs(os.path.dirname(os.path.join(d, q)) or d, exist_ok=True); shutil.copy2(q, os.path.join(d, q))
    esiti.append((p, d, len(trovati)))
amb = dict(os.environ); [amb.pop(k, None) for k in list(amb) if k.startswith(('CLAUDE', 'KIT'))]
def corri(x):
    p, d, n = x
    subprocess.run('git init -q -b main . && git add -A && git -c user.name=x -c user.email=x@example.com commit -qm x', shell=True, cwd=d)
    h = tempfile.mkdtemp(prefix='casa-', dir=sys.argv[1])
    try: r = subprocess.run([sys.executable, '-I', p], cwd=d, env=dict(amb, HOME=h), capture_output=True, text=True, timeout=500)
    except subprocess.TimeoutExpired: return p, n, 'tempo', ''
    return p, n, r.returncode, ' '.join((r.stderr + r.stdout).split())[-170:]
with cf.ThreadPoolExecutor(6) as g:
    for p, n, e, t in g.map(corri, esiti): print(('ok  ' if e == 0 else 'ROSSA'), p, n, '' if e == 0 else f'{e} {t}', flush=True)
