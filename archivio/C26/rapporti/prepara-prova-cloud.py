#!/usr/bin/env python3
"""Prepara in una cartella NUOVA il ramo di prova del kit unico (niente rete, niente push).
    python3 -I prepara-prova.py <casa del kit, commit pulito> <cartella nuova> <fonte>
<fonte> = https://raw.githubusercontent.com/<owner>/<repo>/<ramo di prova>/unico   (o file:///… per provare qui)
Fa: progetto finto col kit di oggi → quattro pacchi → passaggio al kit unico → `controlla.py` → UN ramo pronto."""
import json, os, re, shutil, subprocess, sys, tempfile

CASA, FUORI, FONTE = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
RAMO = 'claude/prova-kit-unico'
PY = [sys.executable, '-I']


def fai(*a, cwd=None, env=None, puo=False):
    r = subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode and not puo:
        sys.exit(f'FERMO: {" ".join(a)[:150]}\n{(r.stdout + r.stderr)[-600:]}')
    return r.stdout.strip()


def leggi(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def scrivi(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(t)


CONTROLLA = '''#!/usr/bin/env python3
"""Fotografa lo stato del kit unico in questa chat: esito-<fase>.json. Uso: python3 -I controlla.py <fase>"""
import json, os, subprocess, sys, time
Q = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(os.path.expanduser('~'), '.kit-ynoy')
def leggi(p):
    try:
        with open(p, encoding='utf-8') as f: return f.read()
    except OSError: return ''
def git(*a): return subprocess.run(['git', '-C', Q, *a], capture_output=True, text=True).stdout.strip()
kit = json.loads(leggi(C + '/corrente/kit.json') or '{}'); tab = leggi(os.path.expanduser('~/.claude/settings.json'))
progetto = json.loads(leggi(Q + '/.claude/settings.json'))
esito = {'fase': sys.argv[1], 'quando': time.strftime('%d/%m/%Y %H:%M:%S UTC', time.gmtime()), 'kit_acceso': kit.get('numero'),
 'parola_nelle_regole': [r for r in leggi(Q + '/docs/kit-progetto/REGOLE.md').split('\\n') if r.startswith('PAROLA DI PROVA')],
 'strumenti_collegati': sum(os.path.islink(os.path.join(Q, 'tools', x)) for x in (os.listdir(Q + '/tools') if os.path.isdir(Q + '/tools') else [])), 'regole_copia_vera': os.path.isfile(Q + '/docs/kit-progetto/REGOLE.md') and not os.path.islink(Q + '/docs/kit-progetto/REGOLE.md'),
 'controlli_utente': tab.count('.kit-ynoy/corrente/'), 'guscio_utente': tab.count('.kit-ynoy/guscio.py'), 'git_sporco': [x for x in git('status', '--porcelain').split('\\n') if x and 'esito-' not in x][:10],
 'prova_lampo': subprocess.run([sys.executable, '-I', C + '/corrente/attiva.py', 'prova'], capture_output=True, text=True).stdout.strip(),
 'collegamenti_in_git': sum(r.startswith('120000') for r in git('ls-files', '-s').split('\\n')), 'cartella': Q, 'ramo': git('branch', '--show-current'),
 'fonte': leggi(C + '/fonte').strip(), 'registro': leggi(C + '/registro.txt').split('\\n')[-12:], 'claude': os.environ.get('CLAUDE_CODE_VERSION', ''), 'remoto': os.environ.get('CLAUDE_CODE_REMOTE', '')}
with open(f'{Q}/esito-{sys.argv[1]}.json', 'w', encoding='utf-8') as f: json.dump(esito, f, ensure_ascii=False, indent=1)
print(json.dumps(esito, ensure_ascii=False, indent=1))
'''

if os.path.exists(FUORI):
    sys.exit('la cartella c\'è già: scegline una nuova')
lavoro = tempfile.mkdtemp(prefix='prova-kit-')
K = lavoro + '/casa'
fai('git', 'clone', '-q', CASA, K)
unico = lavoro + '/unico'
regole, versione = K + '/docs/kit-progetto/REGOLE.md', K + '/docs/kit-progetto/VERSIONE'
base, vere, attiva = leggi(regole), leggi(versione), leggi(K + '/casa/guscio/attiva.py')
n = int(re.search(r'Kit (\d+)', vere).group(1))
for fase, parola, rotto in ((1, 'GIRASOLE', False), (2, 'LANTERNA', False), (3, 'ROTTO', True), (4, 'ANCORA', False)):
    scrivi(regole, base.rstrip() + f'\n\nPAROLA DI PROVA: {parola}\n')
    scrivi(versione, re.sub(r'Kit \d+', f'Kit {n + 9000 + fase}', vere))
    scrivi(K + '/casa/guscio/attiva.py', attiva.replace('def accendi():\n', 'def accendi():\n    sys.exit("rotto apposta")\n') if rotto else attiva)
    fai(*PY, K + '/casa/guscio/impacchetta.py', unico, cwd=K)
    shutil.copy(unico + '/stabile.json', f'{unico}/fase-{fase}.json')
    if fase == 1:
        fai(*PY, 'tools/manifesto-kit.py', '--progetto-finto', FUORI, cwd=K)
shutil.copy(unico + '/fase-1.json', unico + '/stabile.json')
g = lambda *a: fai('git', '-C', FUORI, '-c', 'user.name=prova', '-c', 'user.email=prova@prova', *a)
g('remote', 'remove', 'origin')
g('checkout', '-q', '-B', RAMO)
shutil.copytree(unico, FUORI + '/unico')
scrivi(FUORI + '/controlla.py', CONTROLLA)
scrivi(FUORI + '/.claude/kit/fonte-di-prova', FONTE + '\n')
scrivi(FUORI + '/.claude/ramo-di-lavoro.txt', RAMO + '\n')
g('add', '-A')
g('commit', '-qm', 'Prova del kit unico: progetto finto col kit normale')
casetta = lavoro + '/home'
os.makedirs(casetta)
print(fai(*PY, 'tools/passa-al-kit-unico.py', cwd=FUORI, env={'PATH': os.environ['PATH'], 'HOME': casetta, 'KIT_FONTE': 'file://' + FUORI + '/unico'}))
# solo nel ramo di prova: la fonte è questo ramo, non il contenitore di tutti
s = json.loads(leggi(FUORI + '/.claude/settings.json'))
PRIMA = 'mkdir -p "$HOME/.kit-ynoy" && cp "$CLAUDE_PROJECT_DIR/.claude/kit/fonte-di-prova" "$HOME/.kit-ynoy/fonte"; '
messi = 0
for gruppi in s['hooks'].values():
    for x in gruppi:
        for h in x['hooks']:
            if h['command'].startswith('grep -qs kit-ynoy/guscio.py'):
                h['command'], messi = PRIMA + h['command'], messi + 1
if messi != 2:
    sys.exit(f'FERMO: attese 2 righe del guscio, trovate {messi}')
scrivi(FUORI + '/.claude/settings.json', json.dumps(s, ensure_ascii=False, indent=2) + '\n')
g('add', '-A')
g('commit', '-qm', 'Passo al kit unico (fonte: questo ramo)')
print(f'PRONTO: {FUORI} · ramo {RAMO} · {len(g("ls-files").split())} file · niente spinto')
