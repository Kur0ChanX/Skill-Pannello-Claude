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
            if 'guscio.py' not in h['command']:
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

    # 4. kit nuovo a chat aperta
    pubblica(2, {'tools/arnese.py': 'print("arnese due")\n', 'tools/nuovo.py': 'pass\n', REGOLE: 'regole due\n'}, tabella(deny=('Bash(secondo*)',), extra=True))
    t, _ = guscio(H, P)
    ok('kit nuovo: lo dice e dice di rileggere le regole', 'Kit 2 acceso' in t and 'rileggi' in t, t)
    ok('kit nuovo: file, regole e file aggiunti subito', 'due' in leggi(P + '/tools/arnese.py') and leggi(f'{P}/{REGOLE}') == 'regole due\n'
       and os.path.exists(P + '/tools/nuovo.py') and pulito(P))
    s = tab(H)
    ok('kit nuovo: tabella e divieti cambiati, quelli non miei restano', 'Stop' in s['hooks'] and 'Bash(secondo*)' in s['permissions']['deny']
       and 'Bash(primo*)' not in s['permissions']['deny'] and 'Bash(suo)' in s['permissions']['deny'] and 'echo suo' in json.dumps(s), s['permissions'])
    ok('kit nuovo: nessun controllo doppio', quanti(H, 'corrente/.claude/hooks/guardia.py') == 1)

    # 5. kit rotto: sintassi, guardia che non nega, guasto mentre si accende
    for nome, rotto in (('sintassi', {'tools/nuovo.py': 'def (\n'}), ('guardia addormentata', {'tools/nuovo.py': 'pass\n', '.claude/hooks/guardia.py': 'pass\n'})):
        pubblica(3, rotto)
        t, _ = guscio(H, P)
        ok(f'kit rotto ({nome}): resta il 2 e lo dice', 'difettoso' in t and 'Kit 2' in t and 'due' in leggi(P + '/tools/arnese.py') and nega(H, P), t)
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
        r = passa(fonte=SPENTA)
        ok('passaggio senza rete: si ferma e non tocca niente', r.returncode == 1 and 'contenitore' in r.stdout and pulito(V), r.stdout + r.stderr)
        r = passa()
        ok('passaggio: fatto', r.returncode == 0 and 'FATTO' in r.stdout, r.stdout + r.stderr)
        git(V, 'commit', '-qm', 'Passo al kit unico')
        s, veri = tab_di(V), git(V, 'ls-files').stdout
        ok('passaggio: git pulito e molte copie in meno', pulito(V) and len(veri.split('\n')) < quanti_file - 80, (git(V, 'status', '-s').stdout, len(veri.split('\n')), quanti_file))
        ok('passaggio: resta ciò che è del progetto (controllo suo, file con righe sue, file dei lavori di notte)', 'solo-mio.py' in json.dumps(s)
           and 'tools/taglia-foto.py' in veri and 'tools/pulisci-scorte.py' in veri and 'CLAUDE.md' in veri, veri[:300])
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
