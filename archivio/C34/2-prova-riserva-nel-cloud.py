"""Il caso 3 della C26 nel cloud, col kit PUBBLICATO vero: computer senza nessun kit, kit di oggi rotto o rete ferma → parte la riserva."""
import hashlib, http.server, json, os, shutil, subprocess, sys, tempfile, threading, urllib.request
QUI = '/home/user/Skill-Pannello-Claude'
FONTE = 'https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/claude/kit-ramo-definitivo/unico'
T = tempfile.mkdtemp(prefix='vera-')
def prendi(n): return urllib.request.urlopen(f'{FONTE}/{n}', timeout=60).read()
punta = json.loads(prendi('stabile.json')); pacco = prendi(os.path.basename(punta['file']))
print('pubblicato: Kit', punta['numero'], '· impronta giusta:', hashlib.sha256(pacco).hexdigest() == punta['sha256'], '·', len(pacco) // 1024, 'KB')
rotta = T + '/fonte'; os.mkdir(rotta)
guasto = pacco[:len(pacco) // 2]                                   # pubblicato a metà, ma con la SUA impronta: scarico «giusto», pacco rotto
json.dump(dict(punta, numero=int(punta['numero']) + 1, sha256=hashlib.sha256(guasto).hexdigest(), file='rotto.tgz'), open(rotta + '/stabile.json', 'w'))
open(rotta + '/rotto.tgz', 'wb').write(guasto)
class Zitto(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=rotta, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Zitto); threading.Thread(target=srv.serve_forever, daemon=True).start()
def scena(nome, fonte, con_riserva=True):
    casa, pr = f'{T}/{nome}-casa', f'{T}/{nome}-progetto'
    os.makedirs(casa); os.makedirs(pr + '/.claude/kit')
    shutil.copy(QUI + '/.claude/kit/guscio.py', pr + '/.claude/kit/')
    if con_riserva: open(pr + '/.claude/kit/riserva.tgz', 'wb').write(pacco)
    open(pr + '/.claude/kit-unico.json', 'w').write('{}')
    subprocess.run(['git', 'init', '-q', pr])
    env = {'HOME': casa, 'PATH': os.environ['PATH'], 'KIT_FONTE': fonte, 'CLAUDE_PROJECT_DIR': pr}
    r = subprocess.run([sys.executable, '-I', pr + '/.claude/kit/guscio.py', 'SessionStart'], input='{"source":"startup","hook_event_name":"SessionStart"}', capture_output=True, text=True, env=env, cwd=pr)
    testo = json.loads(r.stdout or '{}').get('hookSpecificOutput', {}).get('additionalContext', '')
    k = casa + '/.kit-ynoy/corrente/kit.json'
    acceso = json.load(open(k)).get('numero') if os.path.isfile(k) else None
    print(f'{nome}: uscita {r.returncode} · acceso {acceso} · hook accesi {os.path.isfile(casa + "/.claude/settings.json")} · {testo[:230]!r} {r.stderr[:200]}')
scena('kit-rotto', f'http://127.0.0.1:{srv.server_port}')
scena('rete-ferma', 'http://127.0.0.1:9')
scena('senza-riserva', 'http://127.0.0.1:9', False)
