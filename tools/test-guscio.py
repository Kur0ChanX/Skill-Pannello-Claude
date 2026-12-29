#!/usr/bin/env python3
"""Prova del kit unico (C26): guscio.py, attiva.py, impacchetta.py con una casa, un progetto e una fonte finti, e i casi
brutti: kit rotto, impronta sbagliata, senza rete, fonte muta, due avvii insieme, progetto non pronto, ritorno indietro.
    python3 -I tools/test-guscio.py"""
import http.server, json, os, shutil, subprocess, sys, tempfile, threading, time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = tempfile.mkdtemp(prefix='test-guscio-')
errori, chieste, sonno = [], [], [0]


def ok(cosa, vero, extra=''):
    print(('ok    ' if vero else 'ROSSA ') + cosa + ('' if vero else f' · {str(extra)[:300]}'))
    if not vero:
        errori.append(cosa)


def leggi(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def scrivi(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(t)


class Fonte(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        chieste.append(self.path)
        time.sleep(sonno[0])
        p = os.path.join(T, 'fonte', os.path.basename(self.path))
        b = open(p, 'rb').read() if os.path.isfile(p) else b''
        try:
            self.send_response(200 if b else 404)
            self.send_header('content-length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        except OSError:
            pass


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fonte)
threading.Thread(target=server.serve_forever, daemon=True).start()
URL, SPENTA = f'http://127.0.0.1:{server.server_port}', 'http://127.0.0.1:9'

# ── casa finta: un kit piccolo coi tre pezzi veri ──
CASA = T + '/casa-kit'
for f in ('.claude/kit/guscio.py', 'casa/guscio/attiva.py', 'casa/guscio/impacchetta.py', 'tools/passa-al-kit-unico.py'):
    os.makedirs(os.path.dirname(f'{CASA}/{f}'), exist_ok=True)
    shutil.copy(f'{RADICE}/{f}', f'{CASA}/{f}')
GUARDIA = ('import json,sys\nc=json.load(sys.stdin)["tool_input"]["command"]\nif "--force" in c:\n print(json.dumps({"hookSpecificOutput":'
           '{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"no"}}))\n')
REGOLE, SKILL, MISURA = 'docs/kit-progetto/REGOLE.md', '.claude/skills/prova/SKILL.md', 'tools/misura.mjs'
MISURO = "import { pathToFileURL } from 'node:url';\nif (import.meta.url === pathToFileURL(process.argv[1]).href) console.log('misuro');\n"
BASE = {'.claude/hooks/guardia.py': GUARDIA, '.claude/hooks/saluto.py': 'print("saluto uno")\n', 'tools/arnese.py': 'print("arnese uno")\n',
        '.claude/agents/aiuto.md': '---\nname: aiuto\ndescription: aiuto\n---\n', SKILL: '---\nname: prova\ndescription: prova\n---\n', REGOLE: 'regole uno\n',
        MISURA: MISURO,
        'docs/kit-progetto/VERSIONE': 'Kit 1 · 25/12/2026\n', '.mcp.json': '{}\n', 'tools/test-arnese.py': 'pass\n'}
GUSCIO_CASA = CASA + '/.claude/kit/guscio.py'


def comando(f, coda=''):
    return {'type': 'command', 'command': f'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/{f}"{coda}', 'timeout': 10}


def tabella(deny=('Bash(primo*)',), extra=False):
    h = {'PreToolUse': [{'matcher': 'Bash', 'hooks': [comando('guardia.py')]}], 'SessionStart': [{'hooks': [comando('saluto.py')]}]}
    if extra:
        h['Stop'] = [{'hooks': [comando('saluto.py', ' fine')]}]
    return json.dumps({'hooks': h, 'permissions': {'deny': list(deny)}, 'autoCompactWindow': 1000})


def pubblica(n, file=(), tab=None, canale='stabile'):
    for p, t in {**(BASE if n == 1 else {}), **dict(file)}.items():
        scrivi(f'{CASA}/{p}', t)
    nomi = sorted(p for p in (os.path.relpath(os.path.join(d, x), CASA) for d, _, ff in os.walk(CASA) for x in ff) if not p.startswith('casa/'))
    scrivi(CASA + '/casa/elenco.txt', '# elenco\n' + ''.join(f'uguale  {p}\n' for p in nomi if '__pycache__' not in p))
    if tab or n == 1:
        scrivi(CASA + '/casa/modelli/.claude/settings.json.modello', tab or tabella())
    r = subprocess.run([sys.executable, '-I', CASA + '/casa/guscio/impacchetta.py', T + '/fonte', '--numero', str(n), '--canale', canale, '--senza-prova'],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(leggi(f'{T}/fonte/{canale}.json'))


def ambiente(casa, progetto=None, fonte=None):
    e = {'HOME': casa, 'PATH': os.environ['PATH'], 'KIT_FONTE': fonte or URL}
    return dict(e, CLAUDE_PROJECT_DIR=progetto) if progetto else e


def installa(casa, fonte=None):
    return subprocess.run([sys.executable, '-I', GUSCIO_CASA, 'installa'], capture_output=True, text=True, env=ambiente(casa, fonte=fonte))


def guscio(casa, progetto, ev='UserPromptSubmit', subito=True, quale=None):
    """→ (testo aggiunto alla chat, secondi). `subito`: dimentica lo sguardo di prima."""
    segno = casa + '/.kit-ynoy/guardato'
    if subito and os.path.exists(segno):
        os.unlink(segno)
    a = time.time()
    r = subprocess.run([sys.executable, '-I', quale or casa + '/.kit-ynoy/guscio.py', ev], capture_output=True, text=True,
                       input=json.dumps({'source': 'startup', 'hook_event_name': ev}), env=ambiente(casa, progetto), cwd=progetto)
    if r.returncode or r.stderr:
        ok(f'il guscio esce sempre 0 e zitto ({ev})', False, r.stderr)
    return json.loads(r.stdout or '{}').get('hookSpecificOutput', {}).get('additionalContext', ''), time.time() - a


def git(p, *a):
    return subprocess.run(['git', '-C', p, '-c', 'user.name=x', '-c', 'user.email=x@x', *a], capture_output=True, text=True)


def pulito(p):
    return git(p, 'status', '-s').stdout == ''


def progetto(nome, pronto=True, copie=()):
    p = f'{T}/{nome}'
    scrivi(p + '/CLAUDE.md', '@docs/kit-progetto/REGOLE.md\n')
    for c in copie:
        scrivi(f'{p}/{c}', 'copia vecchia\n')
    if pronto:
        scrivi(p + '/.claude/kit-unico.json', '{}\n')
    git(T, 'init', '-q', '-b', 'base', p)
    git(p, 'add', '-A')
    git(p, 'commit', '-qm', 'uno')
    return p


def riserva(p):
    """Mette nel progetto guscio e pacco di riserva (il kit acceso in H), come fa il passaggio."""
    scrivi(p + '/.claude/kit/guscio.py', leggi(GUSCIO_CASA))
    shutil.copy(H + '/.kit-ynoy/corrente/pacco.tgz', p + '/.claude/kit/riserva.tgz')
    git(p, 'add', '-A')
    git(p, 'commit', '-qm', 'riserva')
    return p + '/.claude/kit/guscio.py'


def tab(casa):
    return json.loads(leggi(casa + '/.claude/settings.json'))


def tab_di(progetto):
    return json.loads(leggi(progetto + '/.claude/settings.json'))


def quanti(casa, cosa):
    return json.dumps(tab(casa)).count(cosa)


def acceso(casa):
    return json.loads(leggi(casa + '/.kit-ynoy/corrente/kit.json'))['numero']


def lancia(casa, prog, ev, ingresso):
    """I comandi della tabella dell'utente, come li lancerebbe Claude Code."""
    fuori = ''
    for g in tab(casa).get('hooks', {}).get(ev, []):
        for h in g['hooks']:
            if '.kit-ynoy/guscio.py' not in h['command']:
                r = subprocess.run(h['command'], shell=True, input=json.dumps(ingresso), capture_output=True, text=True, env=ambiente(casa, prog))
                fuori += r.stdout + r.stderr
    return fuori


def carica_passa():
    import importlib.util
    s = importlib.util.spec_from_file_location('passa', RADICE + '/tools/passa-al-kit-unico.py')
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def nega(casa, prog, comando='esempio --force'):
    return '"deny"' in lancia(casa, prog, 'PreToolUse', {'tool_name': 'Bash', 'tool_input': {'command': comando}})


try:
    pubblica(1)
    # 1. il testo da incollare, su una casa che ha già cose sue
    H = T + '/h1'
    scrivi(H + '/.claude/settings.json', json.dumps({'hooks': {'PreToolUse': [{'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'echo suo'}]}]},
                                                     'permissions': {'deny': ['Bash(suo)']}, 'model': 'x'}))
    testo = subprocess.run([sys.executable, '-I', CASA + '/casa/guscio/impacchetta.py', '--testo'], capture_output=True, text=True).stdout
    r = subprocess.run(['bash', '-c', testo], capture_output=True, text=True, env=ambiente(H), cwd=T)
    s = tab(H)
    ok('testo incollato: kit preso e detto', 'Kit 1 acceso' in r.stdout and r.returncode == 0, r.stdout + r.stderr)
    ok('ciò che c\'era nelle impostazioni resta', s['model'] == 'x' and 'Bash(suo)' in s['permissions']['deny'] and 'echo suo' in json.dumps(s['hooks']))
    ok('guscio e controlli del kit in tabella', quanti(H, '.kit-ynoy/guscio.py') == 2 and quanti(H, 'corrente/.claude/hooks/guardia.py') == 1, s)
    ok('divieti del kit aggiunti', 'Bash(primo*)' in s['permissions']['deny'])
    ok('prove e .mcp.json non viaggiano', not os.path.exists(H + '/.kit-ynoy/corrente/tools/test-arnese.py') and not os.path.exists(H + '/.kit-ynoy/corrente/.mcp.json'))

    # 2. progetto NON pronto: non cambia niente
    N = progetto('non-pronto', pronto=False, copie=['tools/arnese.py', '.claude/hooks/guardia.py'])
    guscio(H, N, 'SessionStart')
    ok('progetto non pronto: niente collegamenti, copie sue intatte', leggi(N + '/tools/arnese.py') == 'copia vecchia\n'
       and not os.path.lexists(N + '/docs') and pulito(N), git(N, 'status', '-s').stdout)
    ok('progetto non pronto: i controlli dell\'utente si fanno da parte', not nega(H, N))

    # 3. progetto pronto
    P = progetto('pronto')
    guscio(H, P, 'SessionStart')
    ok('pronto: strumenti e guide ci sono', leggi(P + '/tools/arnese.py') == BASE['tools/arnese.py'] and os.path.exists(f'{P}/{SKILL}'))
    ok('pronto: le regole sono una copia vera, non un collegamento', leggi(f'{P}/{REGOLE}') == 'regole uno\n' and not os.path.islink(f'{P}/{REGOLE}'))
    r = subprocess.run(['node', MISURA], capture_output=True, text=True, cwd=P).stdout if shutil.which('node') else 'misuro\n'
    ok('pronto: gli strumenti in JavaScript sono copie vere (da un collegamento Node li fa uscire «0» senza lavorare)',
       r == 'misuro\n' and not os.path.islink(f'{P}/{MISURA}'), r)
    ok('pronto: git non vede niente, nemmeno con «add -A»', pulito(P) and git(P, 'add', '-A').returncode == 0 and pulito(P))
    ok('aiutanti: nella cartella dell\'utente, non nel progetto', os.path.isfile(H + '/.claude/agents/aiuto.md') and not os.path.lexists(P + '/.claude/agents/aiuto.md'))
    ok('pronto: la guardia nega, un comando buono passa', nega(H, P) and not nega(H, P, 'ls'))
    prima, n = json.dumps(tab(H)), len(chieste)
    t, _ = guscio(H, P, subito=False)
    ok('stesso minuto: non chiede niente in rete e tace', len(chieste) == n and t == '', (chieste[n:], t))
    t, _ = guscio(H, P)
    ok('stesso kit: guarda solo il puntatore, tace, tabella uguale', len(chieste) == n + 1 and t == '' and json.dumps(tab(H)) == prima, (chieste[n:], t))

    # registro del kit: ora italiana anche sulle macchine del cloud, che vanno in UTC (SPA, 28/12: un'ora indietro)
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    riga = ([r for r in leggi(H + '/.kit-ynoy/registro.txt').splitlines() if ' acceso' in r] or [''])[0]
    roma = datetime.now(ZoneInfo('Europe/Rome')).replace(tzinfo=None)
    try:
        scritta = datetime.strptime(f'{roma.year}/{riga[:14]}', '%Y/%d/%m %H:%M:%S')
    except ValueError:
        scritta = datetime.min
    ok('registro del kit: l\'ora scritta è quella italiana', abs(roma - scritta) < timedelta(minutes=10), riga)

    # 4. kit nuovo a chat aperta
    HS, HM, HZ = T + '/hs', T + '/hm', T + '/h-veri'
    installa(HS), installa(HM), installa(HZ)
    veri = []                       # Kit 145: file veri («restano»): pari al kit, uno che la chat sta cambiando, secondo progetto sullo stesso kit
    for nome in ('veri', 'veri-toccati', 'veri-secondo'):
        V0 = progetto(nome, copie=['tools/arnese.py'])
        scrivi(V0 + '/.claude/kit-unico.json', '{"restano": ["tools/arnese.py"]}\n')
        guscio(HZ, V0, 'SessionStart')
        git(V0, 'commit', '-qam', 'pari')
        veri.append(V0)
    scrivi(veri[1] + '/tools/arnese.py', 'ci sto lavorando\n')
    pari = [leggi(x + '/tools/arnese.py') for x in veri]
    progetto('madre/dentro')
    pubblica(2, {'tools/arnese.py': 'import os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nimport nuovo\nprint("arnese due")\n',
                 'tools/nuovo.py': 'pass\n', 'tools/passa-al-kit-unico.py': leggi(RADICE + '/tools/passa-al-kit-unico.py'), REGOLE: 'regole due\n'}, tabella(deny=('Bash(secondo*)',), extra=True))
    t, _ = guscio(H, P)
    ok('kit nuovo: lo dice e dice di rileggere le regole', 'Kit 2 acceso' in t and 'rileggi' in t, t)
    ok('kit nuovo: file, regole e file aggiunti subito', 'due' in leggi(P + '/tools/arnese.py') and leggi(f'{P}/{REGOLE}') == 'regole due\n'
       and os.path.exists(P + '/tools/nuovo.py') and pulito(P))
    s = tab(H)
    ok('kit nuovo: tabella e divieti cambiati, quelli non miei restano', 'Stop' in s['hooks'] and 'Bash(secondo*)' in s['permissions']['deny']
       and 'Bash(primo*)' not in s['permissions']['deny'] and 'Bash(suo)' in s['permissions']['deny'] and 'echo suo' in json.dumps(s), s['permissions'])
    ok('kit nuovo: nessun controllo doppio', quanti(H, 'corrente/.claude/hooks/guardia.py') == 1)
    detto = [guscio(HZ, x)[0] for x in veri]
    ok('Kit 145: kit nuovo a chat aperta: anche i file veri vanno pari subito, e lo dice (Stato Avanzamento, 28/12: numero col sistema vecchio)',
       pari[0] == BASE['tools/arnese.py'] and 'due' in leggi(veri[0] + '/tools/arnese.py') and 'tools/arnese.py' in detto[0], (pari, detto[0]))
    ok('Kit 145: … ma quello che la chat sta cambiando resta com\'è', leggi(veri[1] + '/tools/arnese.py') == 'ci sto lavorando\n', detto[1])
    ok('Kit 145: … e vale anche se il kit nuovo l\'ha preso un\'altra chat', 'due' in leggi(veri[2] + '/tools/arnese.py') and 'tools/arnese.py' in detto[2], detto[2])
    # RVC 29/12: il 146 ha aggiunto un pezzo a due file veri; l'elenco era fermo al giorno del passaggio, e su GitHub il lavoro notturno si rompeva
    git(veri[0], 'commit', '-qam', 'pari al due')
    CI2 = T + '/su-github-due'
    git(T, 'clone', '-q', veri[0], CI2)
    r = subprocess.run([sys.executable, '-I', 'tools/arnese.py'], capture_output=True, text=True, cwd=CI2)
    ok('kit nuovo che aggiunge un pezzo a un file vero: il pezzo diventa vero, entra nel commit e su GitHub funziona', r.stdout == 'arnese due\n'
       and json.loads(leggi(veri[0] + '/.claude/kit-unico.json'))['restano'] == ['tools/arnese.py', 'tools/nuovo.py'] and pulito(veri[0])
       and not os.path.islink(veri[0] + '/tools/nuovo.py') and 'tools/nuovo.py' in detto[0], (r.stderr[-200:], detto[0], git(veri[0], 'status', '-s').stdout))
    scrivi(veri[0] + '/tools/arnese.py', 'scelta salvata dal progetto\n')
    git(veri[0], 'commit', '-qam', 'suo')
    ok('Kit 145: senza un kit nuovo un messaggio non tocca i file veri', guscio(HZ, veri[0])[0] == '' and 'scelta salvata' in leggi(veri[0] + '/tools/arnese.py') and pulito(veri[0]))
    t, _ = guscio(HS, N, 'SessionStart')
    ok('C32: kit nuovo in un progetto senza segnale (lavora con le sue copie): si accende e tace, le sue regole non sono cambiate', acceso(HS) == 2 and t == '', t)
    t, _ = guscio(HM, T + '/madre', 'SessionStart')
    ok('C32: chat nella cartella che contiene un progetto pronto: lo dice', 'Kit 2 acceso' in t and 'rileggi' in t, t)
    t, _ = guscio(T + '/hvuota', N, 'SessionStart', quale=GUSCIO_CASA)
    ok('C32: progetto senza segnale, kit preso adesso: niente frase', acceso(T + '/hvuota') == 2 and t == '', t)

    # 5. kit rotto: sintassi, guardia che non nega, guasto mentre si accende
    for nome, rotto in (('sintassi', {'tools/nuovo.py': 'def (\n'}), ('guardia addormentata', {'tools/nuovo.py': 'pass\n', '.claude/hooks/guardia.py': 'pass\n'})):
        pubblica(3, rotto)
        t, _ = guscio(H, P)
        ok(f'kit rotto ({nome}): resta il 2 e lo dice', 'difettoso' in t and 'Kit 2' in t and 'due' in leggi(P + '/tools/arnese.py') and nega(H, P), t)
        if nome == 'sintassi':                           # una chat nuova non ha un kit di prima suo: lo nomina il puntatore
            HN, PN = T + '/hn', progetto('chat-nuova')
            t, _ = guscio(HN, PN, 'SessionStart', quale=riserva(PN))
            t2, _ = guscio(HN, PN)
            ok('kit rotto, chat NUOVA: accende la riserva del progetto e lo dice una volta', 'riserva del progetto, il Kit 2' in t and t2 == '' and acceso(HN) == 2
               and nega(HN, PN) and not nega(HN, PN, 'ls'), (t, t2))
        n = len(chieste)
        t, _ = guscio(H, P)
        ok(f'kit rotto ({nome}): non lo riscarica e non lo ripete', len(chieste) == n + 1 and t == '', (chieste[n:], t))
    scrivi(CASA + '/.claude/hooks/guardia.py', GUARDIA)
    vera = leggi(CASA + '/casa/guscio/attiva.py')
    scrivi(CASA + '/casa/guscio/attiva.py', vera.replace('def accendi():\n', 'def accendi():\n    sys.exit("guasto finto")\n'))
    pubblica(4)
    t, _ = guscio(H, P)
    ok('si guasta accendendosi: torna quello di prima', 'difettoso' in t and acceso(H) == 2 and nega(H, P), t)
    scrivi(CASA + '/casa/guscio/attiva.py', vera)

    scrivi(CASA + '/.claude/kit/guscio.py', leggi(RADICE + '/.claude/kit/guscio.py') + 'def (\n')
    pubblica(4)
    t, _ = guscio(H, P)
    scrivi(CASA + '/.claude/kit/guscio.py', leggi(RADICE + '/.claude/kit/guscio.py'))
    ok('kit col guscio rotto: bocciato (acceso, avrebbe fermato per sempre ogni kit dopo)', 'difettoso' in t and acceso(H) == 2
       and leggi(H + '/.kit-ynoy/guscio.py') == leggi(GUSCIO_CASA), t)
    shutil.copy(GUSCIO_CASA, H + '/.kit-ynoy/guscio.py')

    # 6. impronta sbagliata (scarico a metà): non si accende, ma si riprova
    p = pubblica(5)
    with open(f'{T}/fonte/{p["file"]}', 'rb') as f:
        intero = f.read()
    with open(f'{T}/fonte/{p["file"]}', 'wb') as f:
        f.write(intero[:len(intero) // 2])
    t, _ = guscio(H, P)
    ok('impronta sbagliata: resta il 2, zitto', t == '' and acceso(H) == 2, t)
    with open(f'{T}/fonte/{p["file"]}', 'wb') as f:
        f.write(intero)
    t, _ = guscio(H, P)
    ok('scarico tornato intero: si accende', 'Kit 5 acceso' in t, t)
    resti = [x for x in os.listdir(H + '/.kit-ynoy') if x.startswith('kit-')]
    ok('kit bocciati e scarichi a metà non restano sul disco', len(resti) <= 3, resti)

    # 7. fonte muta e senza rete
    sonno[0] = 4
    t, secondi = guscio(H, P)
    ok('fonte muta: aspetta poco, resta il kit, zitto', t == '' and secondi < 3.5, (t, secondi))
    t, secondi = guscio(H, P, subito=False)
    ok('dopo il guasto fa pausa: il messaggio dopo è subito', secondi < 1, secondi)
    sonno[0] = 0
    vuota = T + '/h2'
    r = installa(vuota, SPENTA)
    ok('mai avuto un kit e senza rete: lo dice forte, esce 0, resta acceso per riprovare', 'KIT NON CARICATO' in r.stdout and r.returncode == 0
       and quanti(vuota, 'guscio.py') == 2, r.stdout + r.stderr)
    t, _ = guscio(vuota, P, 'SessionStart', subito=False)
    ok('torna la rete: al primo evento il kit c\'è', 'Kit 5 acceso' in t, t)
    ok('progetto aperto da un\'altra casa: collegamenti rifatti verso la sua, git pulito',
       os.readlink(P + '/tools/arnese.py').startswith(vuota) and pulito(P), git(P, 'status', '-s').stdout)

    # 8. solo il guscio del progetto (niente incollato nell'ambiente)
    nuda, Q = T + '/h3', progetto('solo-progetto')
    t, _ = guscio(nuda, Q, 'SessionStart', quale=GUSCIO_CASA)
    ok('solo guscio del progetto: kit, regole e controlli d\'avvio lanciati una volta', 'Kit 5 acceso' in t and t.count('saluto uno') == 1
       and leggi(f'{Q}/{REGOLE}') == 'regole due\n', t)
    ok('solo guscio del progetto: si registra per i messaggi dopo', os.path.isfile(nuda + '/.kit-ynoy/guscio.py') and nega(nuda, Q))

    # 8b. chat con due progetti: la cartella della chat è quella che li contiene
    DUE = T + '/due'
    os.makedirs(DUE)
    progetto('due/a')
    progetto('due/b', pronto=False)
    t, _ = guscio(H, DUE, 'SessionStart')
    ok('due progetti insieme: guardia accesa, file del kit solo in quello pronto', nega(H, DUE) and os.path.islink(DUE + '/a/tools/arnese.py')
       and not os.path.lexists(DUE + '/b/tools') and 'a/' + REGOLE in t and pulito(DUE + '/a'), t)
    ok('cartella senza progetti pronti: tutto si fa da parte', not nega(H, T + '/non-pronto'))

    # 8c. impostazioni dell'utente azzerate a chat aperta: alla prima occasione torna tutto
    rete = [h['command'] for ev in ('UserPromptSubmit',) for h in [carica_passa().rete()[ev]]][0]
    scrivi(Q + '/.claude/kit/guscio.py', leggi(GUSCIO_CASA))
    muta = subprocess.run(rete, shell=True, input='{}', capture_output=True, text=True, env=ambiente(nuda, Q), cwd=Q)
    scrivi(nuda + '/.claude/settings.json', '{}\n')
    subprocess.run(rete, shell=True, input='{}', capture_output=True, text=True, env=ambiente(nuda, Q), cwd=Q)
    ok('impostazioni azzerate: il guscio del progetto rimette i controlli, e quando ci sono sta zitto', muta.stdout == '' and nega(nuda, Q)
       and quanti(nuda, '.kit-ynoy/guscio.py') == 2, (muta.stdout, tab(nuda)))
    os.unlink(Q + '/.claude/kit/guscio.py')

    # 8d. controlli d'avvio lenti: insieme, non in fila, e chi non finisce non si porta via gli altri
    LENTI = progetto('lenti')
    lento = {'type': 'command', 'command': 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/lento.py"', 'timeout': 3}
    t3 = json.loads(tabella(deny=('Bash(secondo*)',), extra=True))
    t3['hooks']['SessionStart'] += [{'hooks': [lento, dict(lento), dict(lento)]}]
    pubblica(5, {'.claude/hooks/lento.py': 'import time\ntime.sleep(8)\n'}, json.dumps(t3), canale='prova')
    HL = T + '/hl'
    scrivi(HL + '/.kit-ynoy/canale', 'prova\n')
    t, secondi = guscio(HL, LENTI, 'SessionStart', quale=GUSCIO_CASA)
    ok('controlli d\'avvio lenti: insieme, e quello svelto si sente lo stesso', 'saluto uno' in t and 'non ha finito' in t and secondi < 7, (t, secondi))
    os.unlink(CASA + '/.claude/hooks/lento.py')
    scrivi(CASA + '/casa/modelli/.claude/settings.json.modello', tabella(deny=('Bash(secondo*)',), extra=True))

    # 8e. un file del kit cambiato in chat: la modifica qui vale fino al kit dopo, e lo si dice una volta
    for f in ('tools/arnese.py', MISURA):
        with open(f'{Q}/{f}', 'a', encoding='utf-8') as g:
            g.write('// mia\n' if f == MISURA else '# mia\n')
    t, _ = guscio(nuda, Q)
    t2, _ = guscio(nuda, Q)
    ok('file del kit cambiati in chat: lo dice una volta sola e non li tocca', 'tools/arnese.py' in t and MISURA in t and 'git add -f' in t and t2 == ''
       and 'mia' in leggi(f'{Q}/{MISURA}') and 'mia' in leggi(Q + '/tools/arnese.py') and pulito(Q), (t, t2))

    # 8f. un aiutante dell'utente con lo stesso nome non si copre
    HA = T + '/ha'
    scrivi(HA + '/.claude/agents/aiuto.md', 'mio\n')
    installa(HA)
    ok('aiutante dell\'utente con lo stesso nome: resta il suo', leggi(HA + '/.claude/agents/aiuto.md') == 'mio\n' and acceso(HA) == 5)

    # 9. file veri del progetto: vincono loro
    R = progetto('con-suo', copie=['tools/arnese.py'])
    t, _ = guscio(H, R, 'SessionStart')
    ok('file salvato nel progetto: vince e lo dice', leggi(R + '/tools/arnese.py') == 'copia vecchia\n' and 'tools/arnese.py' in t and pulito(R), t)

    # 10. ritorno indietro: via il segnale, via i collegamenti; un ramo con le copie vere si apre senza intoppi
    git(P, 'checkout', '-qb', 'indietro')
    git(P, 'rm', '-q', '.claude/kit-unico.json')
    git(P, 'commit', '-qm', 'indietro')
    guscio(H, P)
    ok('segnale tolto: via i collegamenti e la copia delle regole', not os.path.lexists(P + '/tools/arnese.py') and not os.path.lexists(f'{P}/{REGOLE}')
       and 'kit unico' not in leggi(P + '/.git/info/exclude'))
    git(R, 'checkout', '-qb', 'copie')
    os.unlink(R + '/tools/nuovo.py')
    scrivi(R + '/tools/nuovo.py', 'copia vera\n')
    git(R, 'add', '-f', 'tools/nuovo.py')
    git(R, 'commit', '-qm', 'copia')
    git(R, 'checkout', '-q', 'base')
    guscio(H, R)
    collegato = os.path.islink(R + '/tools/nuovo.py')
    r = git(R, 'checkout', 'copie')
    ok('un ramo con le copie vere si apre e vince; il kit unico non viene toccato', collegato and r.returncode == 0
       and leggi(R + '/tools/nuovo.py') == 'copia vera\n' and leggi(H + '/.kit-ynoy/corrente/tools/nuovo.py') == 'pass\n', (collegato, r.stderr))

    # 10b. a metà turno, senza un messaggio in mezzo: ramo vecchio e ritorno, cartelle di lavoro, unione del passaggio
    G = progetto('rami', pronto=False, copie=['tools/arnese.py', REGOLE])
    git(G, 'branch', 'vecchio')
    git(G, 'rm', '-q', 'tools/arnese.py', REGOLE)
    scrivi(G + '/.claude/kit-unico.json', '{}\n')
    git(G, 'add', '-A')
    git(G, 'commit', '-qm', 'passo')
    guscio(H, G)
    git(G, 'checkout', '-q', 'vecchio')
    git(G, 'checkout', '-q', 'base')
    senza = os.path.lexists(G + '/tools/arnese.py')
    lancia(H, G, 'PostToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'git checkout base'}})
    ok('ramo vecchio e ritorno nello stesso turno: strumenti e regole tornano subito dopo il comando', not senza and os.path.islink(G + '/tools/arnese.py')
       and os.path.isfile(f'{G}/{REGOLE}') and pulito(G))
    git(G, 'worktree', 'add', '-q', T + '/altra-cartella', 'vecchio')
    guscio(H, T + '/altra-cartella')
    ok('seconda cartella di lavoro senza segnale: nella prima git non vede i collegamenti', pulito(G), git(G, 'status', '-s').stdout)
    scrivi(G + '/.git/info/exclude', '')
    guscio(H, G)
    ok('elenco nascosto perso: le copie del kit si riconoscono lo stesso', pulito(G), git(G, 'status', '-s').stdout)
    HV2 = T + '/hv2'
    os.makedirs(HV2 + '/.claude')
    scrivi(G + '/.claude/kit/guscio.py', leggi(GUSCIO_CASA))
    for c in ('tools/arnese.py', REGOLE):
        os.unlink(f'{G}/{c}')
    g = [h['command'] for x in tab(H)['hooks']['PreToolUse'] for h in x['hooks'] if 'guardia.py' in h['command']][0]
    r = [subprocess.run(g, shell=True, input=json.dumps({'tool_name': 'Bash', 'tool_input': {'command': c}}), capture_output=True, text=True,
                        env=ambiente(HV2, G), cwd=G).stdout for c in ('ls', 'esempio --force')]
    ok('chat vecchia che riceve il passaggio a metà turno: la guardia prende il kit da sola', r[0] == '' and '"deny"' in r[1]
       and os.path.exists(HV2 + '/.kit-ynoy/corrente') and os.path.exists(G + '/tools/arnese.py'), r)

    # 11. impostazioni dell'utente rotte: non le sovrascrivo
    H4 = T + '/h4'
    scrivi(H4 + '/.claude/settings.json', '{rotto')
    r = installa(H4)
    ok('impostazioni rotte: restano com\'erano, uscita 0', leggi(H4 + '/.claude/settings.json') == '{rotto' and r.returncode == 0, r.stdout)

    # 12. quattro avvii insieme sulla stessa casa
    H5, S1, S2 = T + '/h5', progetto('insieme-a'), progetto('insieme-b')
    installa(H5, SPENTA)
    pp = [subprocess.Popen([sys.executable, '-I', H5 + '/.kit-ynoy/guscio.py', 'SessionStart'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, text=True, env=ambiente(H5, x)) for x in (S1, S2, S1, S2)]
    usciti = [x.communicate(timeout=60) for x in pp]
    ok('quattro avvii insieme: tabella giusta una volta sola, kit intero', quanti(H5, 'corrente/.claude/hooks/guardia.py') == 1
       and quanti(H5, '.kit-ynoy/guscio.py') == 2 and nega(H5, S1) and nega(H5, S2) and not any(e for _, e in usciti), usciti)

    # 13. canale di prova separato da quello di tutti
    pubblica(6, {'tools/arnese.py': 'print("arnese sei")\n'}, canale='prova')
    guscio(H, Q)
    tutti = acceso(H)
    scrivi(H + '/.kit-ynoy/canale', 'prova\n')
    t, _ = guscio(H, Q)
    ok('canale «prova»: lo prende solo chi lo ha scritto', tutti == 5 and 'Kit 6 acceso' in t, (tutti, t))

    scrivi(CASA + '/tools/nuovo.py', 'def (\n')
    r = subprocess.run([sys.executable, '-I', CASA + '/casa/guscio/impacchetta.py', T + '/rotta', '--numero', '8'], capture_output=True, text=True)
    ok('un kit rotto non esce nemmeno dalla casa', r.returncode == 1 and 'difettoso' in r.stderr and not os.path.exists(T + '/rotta'), r.stdout + r.stderr)
    scrivi(CASA + '/tools/nuovo.py', 'pass\n')
    n = [x for x in os.listdir(T + '/fonte') if x.endswith('.tgz')]
    subprocess.run([sys.executable, '-I', CASA + '/casa/guscio/impacchetta.py', T + '/fonte', '--numero', '7', '--tieni', '1'], capture_output=True, check=True)
    dopo = sorted(x.split('-')[1] for x in os.listdir(T + '/fonte') if x.endswith('.tgz'))
    ok('pacchi vecchi: via, ma mai uno ancora nominato da un canale', len(n) > 4 and dopo == ['6', '7'], (n, dopo))

    # 13b. attacchi del 26/12: niente silenzi senza kit, niente di altri perso
    pubblica(8)

    def limite(casa, prog, ev='SessionStart'):
        r = subprocess.run(['bash', '-c', 'ulimit -f 0; exec "$0" -I "$1" "$2"', sys.executable, casa + '/.kit-ynoy/guscio.py', ev], capture_output=True,
                           text=True, input='{}', env=ambiente(casa, prog), cwd=prog)
        return json.loads(r.stdout or '{}').get('hookSpecificOutput', {}).get('additionalContext', '')
    HB, latino = T + '/hb', '{"model":"x","nota":"perch\u00e9"}'.encode('latin-1')
    scrivi(HB + '/vere/settings.json', '')
    os.makedirs(HB + '/.claude/agents')
    os.symlink('../vere/settings.json', HB + '/.claude/settings.json')
    for f, b in (('settings.json', latino), ('agents/aiuto.md', b'mio perch\xe9')):
        with open(f'{HB}/.claude/{f}', 'wb') as g:
            g.write(b)
    os.chmod(HB + '/vere/settings.json', 0o600)
    installa(HB)
    with open(HB + '/vere/settings.json', 'rb') as f:
        b = f.read()
    ok('impostazioni con un byte non UTF-8: resta tutto, collegamento e permessi compresi', b'"model"' in b and b'perch\xe9' in b and b'corrente/' in b
       and os.path.islink(HB + '/.claude/settings.json') and os.stat(HB + '/vere/settings.json').st_mode & 0o777 == 0o600, b[:200])
    with open(HB + '/.claude/agents/aiuto.md', 'rb') as f:
        ok('aiutante dell\'utente non UTF-8: resta il suo', f.read() == b'mio perch\xe9')
    HC = T + '/hc'
    installa(HC)
    P1 = progetto('escluso')
    with open(P1 + '/.git/info/exclude', 'wb') as f:
        f.write(b'# perch\xe9\n/segreto.txt\n')
    scrivi(P1 + '/segreto.txt', 'x')
    guscio(HC, P1)
    ok('elenco dei file nascosti non UTF-8: le righe del progetto restano', pulito(P1), git(P1, 'status', '-s').stdout)
    t = limite(HC, progetto('disco-pieno'))
    ok('disco pieno col kit già acceso: dice che le regole non sono arrivate', 'REGOLE.md' in t and '⚠️' in t, t)
    P2 = progetto('conflitto')
    scrivi(P2 + '/.claude/kit-unico.json', '<<<<<<< HEAD\n{}\n')
    t, _ = guscio(HC, P2, 'SessionStart')
    ok('segnale scritto male: lo dice e le regole arrivano annunciate', 'scritto male' in t and 'comparsi' in t, t)
    P3 = T + '/senza-git'
    scrivi(P3 + '/.claude/kit-unico.json', '{}')
    t, _ = guscio(HC, P3, 'SessionStart')
    ok('git non risponde: non dice che i file sono comparsi se non è vero', 'non sono arrivati' in t and 'comparsi' not in t, t)
    HD = T + '/hd'
    scrivi(HD + '/.claude/settings.json', '{"permissions": null}')
    guscio(HD, P1, 'SessionStart', quale=GUSCIO_CASA)
    scrivi(HD + '/.claude/settings.json', '{}')
    t, _ = guscio(HD, P1, 'SessionStart', quale=GUSCIO_CASA)
    ok('kit bocciato e nessun altro kit: mai in silenzio', 'KIT NON CARICATO' in t, t)
    for f in os.listdir(HD + '/.kit-ynoy'):
        if f.startswith('rotto-'):
            os.utime(f'{HD}/.kit-ynoy/{f}', (time.time() - 4000,) * 2)
    t, _ = guscio(HD, P1, 'SessionStart', quale=GUSCIO_CASA)
    ok('kit bocciato per un guasto del computer: più tardi si riprova', 'Kit 8 acceso' in t and nega(HD, P1), t)
    scrivi(HC + '/.kit-ynoy/guardato', f'{time.time() + 9e6:.0f} 60')
    scrivi(CASA + '/casa/guscio/attiva.py', vera.replace('def accendi():\n', 'def accendi():\n    if os.path.exists("%s/FERMA"): sys.exit(time.sleep(4) or 1)\n' % T))
    pubblica(9, {}, tabella(deny=('Bash(nono*)',), extra=True))
    t, _ = guscio(HC, P1, subito=False)
    ok('orologio tornato indietro: il kit nuovo si prende lo stesso', 'Kit 9 acceso' in t, t)
    pubblica(10, {}, tabella(deny=('Bash(decimo*)',), extra=True))
    scrivi(T + '/FERMA', '')
    os.unlink(HC + '/.kit-ynoy/guardato')
    try:
        subprocess.run([sys.executable, '-I', HC + '/.kit-ynoy/guscio.py', 'UserPromptSubmit'], input='{}', text=True, capture_output=True,
                       env=ambiente(HC, P1), cwd=P1, timeout=2.5)
    except subprocess.TimeoutExpired:
        pass
    time.sleep(4)
    os.unlink(T + '/FERMA')
    guscio(HC, P1, subito=False)
    ok('fermato fra il collegamento e i controlli: al messaggio dopo i controlli sono quelli nuovi', acceso(HC) == 10 and 'Bash(decimo*)' in tab(HC)['permissions']['deny'],
       (acceso(HC), tab(HC)['permissions']))
    scrivi(CASA + '/casa/guscio/attiva.py', vera)
    ALB = T + '/albero'
    git(P1, 'worktree', 'add', '-q', '-b', 'vecchio', ALB)
    git(ALB, 'rm', '-q', '.claude/kit-unico.json')
    git(ALB, 'commit', '-qm', 'senza segnale')
    scrivi(f'{ALB}/{MISURA}', '// lavoro mio\n')
    guscio(HC, ALB)
    ok('secondo albero git senza segnale: il suo file nuovo resta e il principale non vede i file del kit', os.path.exists(f'{ALB}/{MISURA}') and pulito(P1),
       (os.path.exists(f'{ALB}/{MISURA}'), git(P1, 'status', '-s').stdout))
    P4 = progetto('sotto')
    guscio(HC, P4)
    scrivi(P4 + '/src/x.txt', 'x')
    git(P4, 'add', '-A')
    git(P4, 'commit', '-qm', 'src')
    t, _ = guscio(HC, P4 + '/src', 'SessionStart')
    ok('chat aperta in una sottocartella: dice che la guardia non c\'è e non scopre i file del kit a git', 'sottocartella' in t and pulito(P4), (t, git(P4, 'status', '-s').stdout))
    P5 = progetto('cartella-fuori')
    os.makedirs(T + '/altrui')
    os.symlink(T + '/altrui', P5 + '/tools')
    guscio(HC, P5)
    ok('cartella del progetto che porta fuori: lì non scrivo', os.listdir(T + '/altrui') == [], os.listdir(T + '/altrui'))
    os.makedirs(T + '/duo')
    scrivi(progetto('duo/a') + '/docs', 'un file')
    B2 = progetto('duo/b')
    t, _ = guscio(HC, T + '/duo', 'SessionStart')
    ok('due progetti, uno guasto: l\'altro ha le regole e lo si dice', os.path.exists(f'{B2}/{REGOLE}') and 'non arrivati in: a' in t, t)
    scrivi(P2 + '/.claude/kit/guscio.py', leggi(GUSCIO_CASA))
    os.rename(HC + '/.kit-ynoy', HC + '/spostata')
    r = subprocess.run(carica_passa().rete()['UserPromptSubmit']['command'], shell=True, input='{}', capture_output=True, text=True, env=ambiente(HC, P2), cwd=P2)
    ok('~/.kit-ynoy tolta a chat aperta: la rete del progetto la rimette', 'acceso' in r.stdout and nega(HC, P2), r.stdout)

    # 13c. chat nuova senza rete, puntatore vecchio, casa vuota, avvio a mano (Projects: i controlli del progetto non partono)
    PR, HR = progetto('riserva'), T + '/hr'
    quale = riserva(PR)
    ha = json.loads(leggi(H + '/.kit-ynoy/corrente/kit.json'))['numero']

    def rete(fonte, ev='UserPromptSubmit', q=None, **altro):
        if os.path.exists(HR + '/.kit-ynoy/guardato'):
            os.unlink(HR + '/.kit-ynoy/guardato')
        r = subprocess.run([sys.executable, '-I', q or HR + '/.kit-ynoy/guscio.py', ev], capture_output=True, text=True, input='{}', cwd=PR,
                           env=dict(ambiente(HR, PR, fonte), **altro))
        return json.loads(r.stdout or '{}').get('hookSpecificOutput', {}).get('additionalContext', '')
    t = rete(SPENTA, 'SessionStart', quale)
    ok('chat nuova senza rete: parte dalla riserva del progetto, con guardia e regole', f'riserva del progetto, il Kit {ha}' in t and nega(HR, PR)
       and os.path.isfile(f'{PR}/{REGOLE}') and pulito(PR), t)
    ok('senza rete: al messaggio dopo tace', rete(SPENTA) == '')
    pubblica(20)
    t = rete(None)
    ok('tornata la rete: prende il kit di oggi', 'Kit 20 acceso' in t and acceso(HR) == 20, t)
    p20 = leggi(T + '/fonte/stabile.json')
    p6 = json.dumps({'numero': 6, 'file': next(x for x in os.listdir(T + '/fonte') if x.startswith('kit-6-')), 'sha256': json.loads(leggi(T + '/fonte/prova.json'))['sha256']})
    scrivi(T + '/fonte/stabile.json', p6)
    ok('puntatore più vecchio (memoria della rete): resta il kit nuovo, in silenzio', rete(None) == '' and acceso(HR) == 20, acceso(HR))
    scrivi(T + '/fonte/stabile.json', json.dumps(dict(json.loads(p6), indietro=True)))
    t = rete(None)
    ok('puntatore che dice «indietro»: torna al kit di prima', acceso(HR) == 6, (t, acceso(HR)))
    scrivi(T + '/fonte/stabile.json', p20)
    ok('HOME vuota: non scrive nella radice del computer e lo dice', 'KIT NON CARICATO' in rete(None, 'SessionStart', quale, HOME='') and not os.path.exists('/.kit-ynoy'))
    HM, PM = T + '/hm', progetto('a-mano')
    quale = riserva(PM)
    r = subprocess.run([sys.executable, '-I', '.claude/kit/guscio.py', 'SessionStart'], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=PM, env=ambiente(HM))
    ok('lanciato a mano dalla chat, senza la cartella del progetto detta: regole e controlli arrivano', 'comparsi adesso' in r.stdout and nega(HM, PM)
       and os.path.isfile(f'{PM}/{REGOLE}') and pulito(PM), r.stdout + r.stderr)

    # 14. il kit vero di questa casa: due pacchi uguali e prova lampo superata
    if os.path.isfile(RADICE + '/casa/elenco.txt'):
        due = []
        for i in (1, 2):
            subprocess.run([sys.executable, '-I', RADICE + '/casa/guscio/impacchetta.py', f'{T}/vero{i}', '--numero', '999'], capture_output=True, check=True)
            due.append(json.loads(leggi(f'{T}/vero{i}/stabile.json')))
        ok('kit vero: due pacchi uguali al byte', due[0] == due[1])
        shutil.unpack_archive(f'{T}/vero1/{due[0]["file"]}', T + '/aperto', 'gztar', filter='data')
        r = subprocess.run([sys.executable, '-I', T + '/aperto/attiva.py', 'prova'], capture_output=True, text=True, env=ambiente(T + '/h9'))
        ok('kit vero: supera la prova lampo', r.returncode == 0, r.stdout + r.stderr)

        # 15. un progetto di oggi, col kit intero, passa al kit unico e torna indietro
        for f in os.listdir(T + '/vero1'):
            shutil.copy(f'{T}/vero1/{f}', T + '/fonte/')
        V, HV = T + '/progetto-vero', T + '/h10'
        r = subprocess.run([sys.executable, '-I', RADICE + '/tools/manifesto-kit.py', '--progetto-finto', V], capture_output=True, text=True, cwd=RADICE)
        assert os.path.isdir(V + '/tools'), r.stdout + r.stderr
        with open(V + '/tools/taglia-foto.py', 'a', encoding='utf-8') as f:
            f.write('# riga del progetto\n')
        with open(V + '/tools/archivio-messaggi.py', 'a', encoding='utf-8') as f:
            f.write('# riga del progetto in un file di notte\n')
        scrivi(V + '/package.json', '{"scripts": {"misura": "node tools/allineamenti.mjs", "giri": "python3 tools/giri-fermi.py"}}\n')
        scrivi(V + '/.github/workflows/mie-prove.yml', 'jobs:\n  prove:\n    steps:\n      - run: python3 -I tools/test-kit-check.py\n')
        s = json.loads(leggi(V + '/.claude/settings.json'))
        s['hooks'].setdefault('Stop', []).append({'hooks': [{'type': 'command', 'command': 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/solo-mio.py"'}]})
        scrivi(V + '/.claude/settings.json', json.dumps(s, indent=2))
        git(V, 'add', '-A')
        git(V, 'commit', '-qm', 'di oggi')
        prima, quanti_file = git(V, 'rev-parse', 'HEAD^{tree}').stdout, len(git(V, 'ls-files').stdout.split('\n'))

        def passa(*a, fonte=None):
            return subprocess.run([sys.executable, '-I', 'tools/passa-al-kit-unico.py', *a], capture_output=True, text=True, cwd=V, env=ambiente(HV, V, fonte))
        r = passa('--prova')
        ok('passaggio, prova a vuoto: racconta e non tocca niente', r.returncode == 0 and 'taglia-foto.py' in r.stdout and pulito(V), r.stdout + r.stderr)
        # Jona 28/12 (sua B67): sconsigliava il kit unico perché «la guardia cambierebbe da sola, senza il tuo sì». È falso, e nessun testo lo diceva
        ok('passaggio: dice chi approva i cambi della guardia', 'solo col sì di Mario' in r.stdout and 'guardia' in r.stdout, r.stdout)
        r = passa(fonte=SPENTA)
        ok('passaggio senza rete: si ferma e non tocca niente', r.returncode == 1 and 'contenitore' in r.stdout and pulito(V), r.stdout + r.stderr)
        r = passa()
        ok('passaggio: fatto', r.returncode == 0 and 'FATTO' in r.stdout, r.stdout + r.stderr)
        # RVC 28/12: una prova del kit nominata da un lavoro automatico restava senza i file che legge, e su GitHub era rossa (14 su 85)
        ok('passaggio: le prove del kit non restano nel progetto, e dice quale lavoro le lancia ancora', 'mie-prove.yml' in r.stdout
           and 'test-kit-check.py' in r.stdout and 'tools/test-' not in git(V, 'ls-files').stdout, (r.stdout, git(V, 'ls-files', 'tools/test-*').stdout))
        git(V, 'commit', '-qm', 'Passo al kit unico')
        s, veri = tab_di(V), git(V, 'ls-files').stdout
        ok('passaggio: git pulito e molte copie in meno', pulito(V) and len(veri.split('\n')) < quanti_file - 80, (git(V, 'status', '-s').stdout, len(veri.split('\n')), quanti_file))
        ok('passaggio: resta ciò che è del progetto (controllo suo, file con righe sue, file dei lavori di notte)', 'solo-mio.py' in json.dumps(s)
           and 'tools/taglia-foto.py' in veri and 'tools/pulisci-scorte.py' in veri and 'CLAUDE.md' in veri, veri[:300])
        ok('passaggio: riserva identica al pacco e riga per le chat dove i controlli non partono', os.path.getsize(V + '/.claude/kit/riserva.tgz') > 100_000
           and 'guscio.py SessionStart' in leggi(V + '/CLAUDE.md') and leggi(V + '/CLAUDE.md').count('@docs/kit-progetto/REGOLE.md') == 1, leggi(V + '/CLAUDE.md')[:400])
        segnale, diario = json.loads(leggi(V + '/.claude/kit-unico.json')), leggi(V + '/docs/ERRORI.md')
        scrivi(V + '/.claude/kit-unico.json', json.dumps(dict(segnale, visti=dict(segnale['visti'], **{'.mcp.json': 'altra', 'docs/ERRORI.md': 'altra'}))))
        scrivi(V + '/docs/ERRORI.md', diario.replace('## Lezioni ereditate', '## Lezioni ereditate\n- lezione vecchia', 1))
        t, _ = guscio(HV, V, 'SessionStart')
        with open(os.path.join(V, '.claude/kit/guscio.py'), 'a', encoding='utf-8') as f:
            f.write('# quello di un kit fa\n')
        r = passa('aggiorna')
        ok('«aggiorna» rinfresca anche il guscio di partenza (RVC 28/12: restava quello di un kit fa)',
           open(os.path.join(V, '.claude/kit/guscio.py'), encoding='utf-8').read() == open(os.path.join(HV, '.kit-ynoy/corrente/unico/guscio.py'), encoding='utf-8').read())
        t2, _ = guscio(HV, V, 'SessionStart')
        ok('modelli del kit cambiati: l\'avvio lo dice, «aggiorna» rimette le lezioni e poi tace', '.mcp.json, docs/ERRORI.md' in t and r.returncode == 0
           and 'sono cambiati i modelli' not in t2 and leggi(V + '/docs/ERRORI.md') == diario and json.loads(leggi(V + '/.claude/kit-unico.json')) == segnale,
           (t[:300], r.stdout + r.stderr, t2[:200]))
        git(V, 'reset', '-q')
        git(V, 'checkout', '-q', '--', '.')
        # RVC 29/12: passata quando le prove del kit restavano ancora nel progetto. Il pacco non le porta: ferme per sempre, e rosse al kit dopo.
        # E la guardia scritta nelle impostazioni restava quella del giorno del passaggio, senza gli strumenti aggiunti dopo
        buono, pari = git(V, 'rev-parse', 'HEAD').stdout.strip(), leggi(V + '/.claude/settings.json')
        scrivi(V + '/tools/test-titolo-giallo.py', '# quella di due kit fa\n')
        scrivi(V + '/tools/test-solo-mia.py', '# prova del progetto\n')
        os.unlink(V + '/tools/tutte-le-prove.py')
        scrivi(V + '/tools/tutte-le-prove.py', leggi(RADICE + '/tools/tutte-le-prove.py'))     # file vero del kit che le nomina
        scrivi(V + '/.github/workflows/altre.yml', 'run: python3 -I tools/test-titolo-giallo.py\n')
        passata = dict(segnale, restano=sorted(segnale['restano'] + ['tools/tutte-le-prove.py']))
        scrivi(V + '/.claude/kit-unico.json', json.dumps(dict(passata, restano=sorted(passata['restano'] + ['tools/test-titolo-giallo.py'])), ensure_ascii=False, indent=2) + '\n')
        scrivi(V + '/.claude/settings.json', pari.replace('|mcp__Parallel_Search__web_fetch', ''))
        git(V, 'add', '-A')
        git(V, 'add', '-f', 'tools/tutte-le-prove.py')
        git(V, 'commit', '-qm', 'passata un kit fa')
        t, _ = guscio(HV, V, 'SessionStart')
        r = passa('aggiorna')
        rimasti = json.loads(leggi(V + '/.claude/kit-unico.json'))['restano']
        ok('prove ferme e guardia vecchia: l\'avvio lo dice e nomina il comando', leggi(V + '/.claude/settings.json') and 'passa-al-kit-unico.py aggiorna' in t
           and 'test-titolo-giallo.py' in t and 'guardia' in t, t[:600])
        ok('«aggiorna» toglie le prove ferme del kit, mai quelle del progetto', r.returncode == 0 and not os.path.lexists(V + '/tools/test-titolo-giallo.py')
           and os.path.isfile(V + '/tools/test-solo-mia.py') and set(passata['restano']) <= set(rimasti) and 'tools/test-titolo-giallo.py' not in rimasti, (r.stdout + r.stderr, git(V, 'status', '-s').stdout))
        ok('«aggiorna» nomina il lavoro del progetto che le lancia ancora, mai un file del kit', 'altre.yml nomina' in r.stdout and r.stdout.count('DA TOGLIERE A MANO') == 1, r.stdout)
        ok('«aggiorna» mette pari la guardia delle impostazioni e lascia i controlli del progetto', json.loads(leggi(V + '/.claude/settings.json')) == json.loads(pari)
           and 'solo-mio.py' in pari, git(V, 'diff', 'HEAD', '--', '.claude/settings.json').stdout[:600])
        git(V, 'commit', '-qm', 'pari')
        t, _ = guscio(HV, V, 'SessionStart')
        ok('dopo «aggiorna»: progetto pulito e avvio zitto', pulito(V) and 'passa-al-kit-unico.py aggiorna' not in t, (git(V, 'status', '-s').stdout, t[:400]))
        git(V, 'reset', '-q', '--soft', buono)
        git(V, 'reset', '-q')
        git(V, 'checkout', '-q', '--', '.')
        for f in git(V, 'ls-files', '-o', '--exclude-standard').stdout.split():
            os.unlink(f'{V}/{f}')
        guscio(HV, V, 'SessionStart')
        ok('dopo la scena delle prove ferme il progetto è quello di prima', pulito(V), git(V, 'status', '-s').stdout)
        kit_dopo = [h['command'] for gg in s['hooks'].values() for g in gg for h in g['hooks'] if '/hooks/' in h['command'] and '/solo-' not in h['command']]
        ok('passaggio: dei controlli del kit resta solo la guardia, identica a quella del kit unico', len(kit_dopo) == 1 and kit_dopo[0] in [h['command'] for g in tab(HV)['hooks']['PreToolUse'] for h in g['hooks']], kit_dopo)
        ok('passaggio: gli strumenti di sempre girano dal loro posto di sempre', os.path.islink(V + '/tools/lavoro.py')
           and 'uso:' in ''.join(map(str, subprocess.run([sys.executable, '-I', 'tools/lavoro.py'], capture_output=True, text=True, cwd=V).__dict__.values())))
        CI = T + '/su-github'
        git(T, 'clone', '-q', V, CI)
        rotti = [(f, r.stderr[-200:]) for f in ('tools/pulisci-scorte.py', 'tools/archivio-messaggi.py', 'tools/giri-fermi.py') for r in [subprocess.run(
            [sys.executable, '-I', f, '--help'], capture_output=True, text=True, cwd=CI, env={'PATH': os.environ['PATH'], 'HOME': T + '/niente'})]
            if 'No such file' in r.stderr or 'ModuleNotFound' in r.stderr]
        ok('su GitHub, senza kit unico: i file usati dai lavori e dal progetto ci sono e trovano i loro pezzi', not rotti
           and os.path.isfile(CI + '/tools/allineamenti.mjs'), rotti)
        restano = json.loads(leggi(V + '/.claude/kit-unico.json'))['restano']
        ok('passaggio: un file di notte con righe del progetto è del progetto, non lo riscrivo', 'tools/archivio-messaggi.py' not in restano
           and 'tools/allineamenti.mjs' in restano and len(restano) < 25, restano)
        ok('passaggio: la guardia vera nega', nega(HV, V, 'git push ' + '--force'))
        for f in ('tools/lavoro.py', 'docs/kit-progetto/INSTALLATO.txt'):     # un'unione con un ramo che aveva un kit normale
            os.unlink(f'{V}/{f}')
            scrivi(f'{V}/{f}', git(V, 'show', f'HEAD~1:{f}').stdout)
            git(V, 'add', '-f', f)
        git(V, 'commit', '-qm', 'unione')
        t, _ = guscio(HV, V, 'SessionStart')
        r = passa()
        git(V, 'commit', '-qm', 'via le copie')
        s2 = tab_di(V)
        ok('copie del kit tornate con un\'unione: l\'avvio lo dice e il passaggio, rifatto, toglie solo quelle', 'Un\'unione ha rimesso' in t and r.returncode == 0
           and os.path.islink(V + '/tools/lavoro.py') and s2 == s and pulito(V), (t, r.stdout + r.stderr, git(V, 'status', '-s').stdout[:200]))
        git(V, 'reset', '-q', '--soft', 'HEAD~2')
        guscio(HV, V)
        r = subprocess.run([sys.executable, '-I', 'tools/installa-kit.py'], capture_output=True, text=True, cwd=V)
        ok('dopo il passaggio l\'installatore di prima si rifiuta', r.returncode == 6 and pulito(V), r.stdout + r.stderr)
        scrivi(V + '/tools/pulisci-scorte.py', '# vecchio\n')
        git(V, 'commit', '-qam', 'vecchio')
        t, _ = guscio(HV, V, 'SessionStart')
        ok('file dei lavori di notte: tornano pari al kit e lo dice', 'pulisci-scorte.py' in t and leggi(V + '/tools/pulisci-scorte.py') == leggi(HV + '/.kit-ynoy/corrente/tools/pulisci-scorte.py'), t)
        git(V, 'checkout', '-q', '--', '.')
        git(V, 'revert', '--no-edit', 'HEAD', 'HEAD~1')
        ok('ritorno indietro: il progetto è identico a prima', git(V, 'rev-parse', 'HEAD^{tree}').stdout == prima and pulito(V), git(V, 'status', '-s').stdout[:300])
        guscio(HV, V)
        ok('ritorno indietro: anche dopo il guscio, file veri e git pulito', not os.path.islink(V + '/tools/lavoro.py') and pulito(V), git(V, 'status', '-s').stdout[:300])
finally:
    server.shutdown()
    shutil.rmtree(T, ignore_errors=True)
print(f'ERRORI: {len(errori)}')
sys.exit(1 if errori else 0)
