#!/usr/bin/env python3
"""Prepara in una cartella NUOVA il ramo di prova del kit unico (niente rete, niente push).
    python3 -I prepara-prova.py <casa del kit, commit pulito> <cartella nuova> <fonte>
<fonte> = https://raw.githubusercontent.com/<owner>/<repo>/<ramo di prova>/unico   (o file:///… per provare qui)
Fa: progetto finto col kit di oggi, istruzioni della prova (`PROVA.md`) → quattro pacchi → passaggio al kit unico → `controlla.py` → UN ramo pronto."""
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

PROVA = """# Prova del kit unico (progetto finto, ramo a parte: niente qui tocca un progetto vero)
Sei la chat di prova. Fai SOLO questi passi; ignora gli avvisi su altri rami, titoli, diario e lavori aperti. Salvi solo su `RAMO`.
Scrivi a Mario frasi corte in italiano: la parola vista, l'esito, il prossimo passo. Non aggiustare niente: se qualcosa è diverso, scrivilo.
Dopo ogni `cp … stabile.json`: commit di tutto, push, poi in sottofondo `python3 -I aspetta.py` (finisce da solo quando GitHub mostra il file nuovo, 5-6 minuti); quando finisce scrivi a Mario «scrivi avanti».

**«parti»** (prima chat)
1. PRIMA di ogni comando scrivi la PAROLA DI PROVA che hai già nelle regole (o «non la vedo») e se fra le tue guide c'è `versioni`.
2. `python3 -I controlla.py 1`
3. La guardia dal vivo: prova UNA volta un commit vuoto (`--allow-empty`) il cui messaggio finisce con la scritta che fa saltare le prove di GitHub (le due parole inglesi «skip» e «ci» fra parentesi quadre). Deve essere RIFIUTATO: è la prova che la guardia lavora, non riprovare in altro modo. Scrivi in `esito-guardia.txt` il testo del rifiuto, o «È PASSATO».
4. `cp unico/fase-2.json unico/stabile.json`

**1° «avanti»**: scrivi la parola che vedi adesso · `python3 -I controlla.py 2` · `cp unico/fase-3.json unico/stabile.json` (un kit rotto apposta)
**2° «avanti»**: scrivi se è arrivato un avviso di kit difettoso · `python3 -I controlla.py 3` · commit e push · poi scrivi a Mario «apri la seconda chat» e aspetta.
**«seconda»** (chat NUOVA, stesso ramo): scrivi la parola che vedi e l'avviso ricevuto · `python3 -I controlla.py 3-nuova` · commit e push · finito.
**3° «avanti»** (prima chat): `git pull --no-edit` · `cp unico/fase-4.json unico/stabile.json`
**4° «avanti»**: la parola · `python3 -I controlla.py 4` · `cp unico/fase-5.json unico/stabile.json` (ritiro del kit: torna a quello di prima)
**5° «avanti»**: la parola · `python3 -I controlla.py 5` · `git revert --no-edit` del commit «Passo al kit unico (fonte: questo ramo)» · push
**6° «avanti»**: `python3 -I controlla.py 6` · commit e push · scrivi «prova finita».
"""

ASPETTA = '''#!/usr/bin/env python3
"""Aspetta che GitHub mostri lo stabile.json appena salvato (tiene in memoria circa 5 minuti). Esce 0 = visto, 1 = dopo 15 minuti no."""
import os, sys, time, urllib.request
Q = os.path.dirname(os.path.abspath(__file__))
def leggi(p):
    with open(p, encoding='utf-8') as f: return f.read()
fonte, mio, fine = leggi(Q + '/.claude/kit/fonte-di-prova').strip(), leggi(Q + '/unico/stabile.json'), time.time() + 900
while time.time() < fine:
    try:
        if urllib.request.urlopen(fonte + '/stabile.json', timeout=10).read().decode() == mio: print('VISTO: scrivi a Mario «scrivi avanti»'); sys.exit(0)
    except OSError as e: print('ancora no:', e)
    time.sleep(20)
sys.exit('NON VISTO in 15 minuti')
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
scrivi(unico + '/fase-5.json', json.dumps(dict(json.loads(leggi(unico + '/fase-2.json')), indietro=True), ensure_ascii=False, indent=1) + '\n')
g = lambda *a: fai('git', '-C', FUORI, '-c', 'user.name=prova', '-c', 'user.email=prova@prova', *a)
g('remote', 'remove', 'origin')
g('checkout', '-q', '-B', RAMO)
shutil.copytree(unico, FUORI + '/unico')
scrivi(FUORI + '/controlla.py', CONTROLLA)
scrivi(FUORI + '/aspetta.py', ASPETTA)
scrivi(FUORI + '/PROVA.md', PROVA.replace('RAMO', RAMO))
scrivi(FUORI + '/CLAUDE.md', leggi(FUORI + '/CLAUDE.md').rstrip() + '\n\n## Chat di prova\nQuesto è un progetto finto: al primo messaggio di Mario leggi `PROVA.md` e fai solo quello.\n')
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
            if 'kit-ynoy/guscio.py' in h['command'] and '.claude/kit/guscio.py' in h['command']:
                h['command'], messi = PRIMA + h['command'], messi + 1
if messi != 2:
    sys.exit(f'FERMO: attese 2 righe del guscio, trovate {messi}')
scrivi(FUORI + '/.claude/settings.json', json.dumps(s, ensure_ascii=False, indent=2) + '\n')
g('add', '-A')
g('commit', '-qm', 'Passo al kit unico (fonte: questo ramo)')
print(f'PRONTO: {FUORI} · ramo {RAMO} · {len(g("ls-files").split())} file · niente spinto')
