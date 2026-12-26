#!/usr/bin/env python3
"""Confronto del kit unico (C26): lo stesso progetto col kit in COPIE vere e PASSATO al kit unico; ogni hook con lo stesso evento
e ogni strumento con lo stesso comando devono dare la stessa uscita, lo stesso codice e gli stessi file cambiati, e niente deve
nascere dentro ~/.kit-ynoy. Tutto in una cartella finta (casa, origine git e fonte del kit locali: niente rete).
    python3 -I confronto-b.py [--kit CARTELLA] [--dove CARTELLA] [--solo TESTO] [--lungo]
Esce 0 = differenze solo ATTESE · 1 = altre differenze o scritture nel kit."""
import argparse, concurrent.futures as cf, difflib, hashlib, json, os, re, subprocess, sys, tempfile, time

A = argparse.ArgumentParser()
A.add_argument('--kit', default='/tmp/claude-0/s/221577547265/scratchpad/aiuto-b')
A.add_argument('--dove')
A.add_argument('--solo', default='')
A.add_argument('--lungo', action='store_true', help='stampa per intero le due uscite')
O = A.parse_args()
KIT = os.path.abspath(O.kit)
T = os.path.join(O.dove or tempfile.gettempdir(), f'confronto-{os.getpid()}')      # niente «_»: il nome della cartella dei registri lo cambia
os.makedirs(T)
LATI = ('copie', 'unico')
SID = '11112222-3333-4444-5555-666677778888'
# differenze volute (il perché accanto): non fanno diventare rosso il confronto
ATTESE = {
    'kit-check.py': 'col kit unico non cerca il kit nuovo nella casa: lo fa il guscio',
    'installa-kit.py': 'dice che non c\'è niente da installare', 'passa-al-kit-unico.py': 'è già passato',
    'ponte-riassunto.py': 'conta i file in git: quelli del kit non ci sono più', 'registro.py': 'idem, e le prove del kit non viaggiano',
    'cerca-regola.py': 'gli aiutanti stanno in ~/.claude/agents', 'file-snelli.py': 'l\'avviso «file del kit» lo dà attiva.py, al messaggio dopo',
    'pacco.py': 'rifiuta i collegamenti e lo dice', 'ricerche a mano': 'grep -r, rg e git grep non vedono i file del kit; un worktree non li ha'}


def scrivi(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(t)


def leggi(p):
    try:
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def casa(l): return f'{T}/{l}'
def prog(l): return f'{T}/{l}/progetto'


def ambiente(l, var=True):
    e = {'HOME': casa(l), 'PATH': f'{T}/bin:' + os.environ['PATH'], 'TMPDIR': f'{casa(l)}/tmp', 'LANG': 'C.UTF-8', 'TZ': 'UTC',
         'KIT_FONTE': f'file://{T}/fonte', 'KIT_URL': f'file://{T}/pubblico', 'GIT_CONFIG_GLOBAL': f'{T}/gitconfig',
         'GIT_CONFIG_NOSYSTEM': '1', 'https_proxy': 'http://127.0.0.1:9', 'http_proxy': 'http://127.0.0.1:9',
         'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_01FintoFintoFinto', 'CLAUDE_CODE_SESSION_ID': SID}
    return dict(e, CLAUDE_PROJECT_DIR=prog(l)) if var else e


def lancia(cmd, l, dentro=None, ingresso='', var=True, tempo=60):
    try:
        r = subprocess.run(cmd, shell=isinstance(cmd, str), executable='/bin/bash' if isinstance(cmd, str) else None, cwd=dentro or prog(l),
                           env=ambiente(l, var), input=ingresso, capture_output=True, text=True, errors='replace', timeout=tempo)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return 'TEMPO', '', ''


def git(l, *a):
    rc, o, e = lancia(['git', *a], l)
    assert rc == 0, (a, o, e)
    return o


# ── i due progetti ──
def prepara():
    scrivi(f'{T}/gitconfig', '[user]\nname=x\nemail=x@example.invalid\n[init]\ndefaultBranch=main\n[safe]\ndirectory=*\n')
    scrivi(f'{T}/bin/gh', '#!/bin/sh\necho "gh finto: niente rete" >&2\nexit 1\n')
    os.chmod(f'{T}/bin/gh', 0o755)
    r = subprocess.run([sys.executable, '-I', KIT + '/casa/guscio/impacchetta.py', f'{T}/fonte'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for l in LATI:
        os.makedirs(casa(l) + '/tmp')
        p = prog(l)
        r = subprocess.run([sys.executable, '-I', KIT + '/tools/manifesto-kit.py', '--progetto-finto', p], cwd=KIT, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        subprocess.run(['git', 'init', '-q', '--bare', f'{casa(l)}/origine.git'], check=True)
        git(l, 'remote', 'set-url', 'origin', f'{casa(l)}/origine.git')        # MAI l'indirizzo di GitHub
        righe = []
        for r in leggi(KIT + '/casa/elenco.txt').splitlines():
            if r.startswith('uguale'):
                f = r.split(None, 1)[1]
                h = hashlib.sha256(open(f'{p}/{f}', 'rb').read()).hexdigest()[:16]
                righe.append(f'{h}  {h}  {f}\n')
        scrivi(p + '/docs/kit-progetto/INSTALLATO.txt', ''.join(righe))
        scrivi(p + '/package.json', '{"name":"finto","scripts":{"test":"echo prove"}}\n')
        scrivi(p + '/app/src/conto.js', 'export const conto = (a, b) => a + b;\n')
        scrivi(p + '/tests/conto.spec.js', '// prova\n')
        scrivi(p + '/docs/NOTA-DEL-PROGETTO.md', 'nota\n')
        scrivi(p + '/docs/lavori-in-corso/C1-bottone.md', '# C1 bottone\n\n**Dove sono**: inizio\n\n## Diario\n- 01/12 12:00 inizio\n')
        scrivi(p + '/docs/richieste/2026-12-01FintoFintoF.md', '# richieste\n')
        scrivi(p + '/docs/domande/B1.txt', 'DOMANDA B1 — colore?\n1. blu\n2. rosso\n')
        scrivi(p + '/.claude/ramo-di-lavoro.txt', 'main\n')
        scrivi(p + '/.claude/progetto.json', json.dumps({'difese': [{'id': 'D1', 'schema': 'vietatissimo', 'messaggio': 'no', 'blocca': ['vietatissimo x'], 'passa': ['ls']}]}))
        scrivi(p + '/foto.png', 'x')
        scrivi(p + '/.gitignore', '__pycache__/\n')
        t = leggi(p + '/.claude/hooks/nastro-check.py')            # un controllo del kit con una riga del progetto: deve vincere lui
        i = t.index('import ')
        scrivi(p + '/.claude/hooks/nastro-check.py', t[:i] + "import sys; print('riga del progetto', file=sys.stderr)\n" + t[i:])
        git(l, 'checkout', '-q', '-B', 'main')
        git(l, 'add', '-A')
        git(l, 'commit', '-qm', 'uno')
        git(l, 'push', '-q', '-u', 'origin', 'main')
        reg = f'{casa(l)}/.claude/projects/' + re.sub(r'[^A-Za-z0-9]', '-', p) + f'/{SID}.jsonl'
        ora = time.time()
        q = lambda s: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(ora - s))
        base = {'sessionId': SID, 'cwd': p, 'version': '2.1.0', 'isSidechain': False}
        uso = {'input_tokens': 10, 'cache_read_input_tokens': 50000, 'cache_creation_input_tokens': 1000, 'output_tokens': 300}
        voci = [{'type': 'user', 'timestamp': q(300), 'message': {'role': 'user', 'content': 'sistema il bottone e dimmi quando hai fatto'}},
                {'type': 'assistant', 'timestamp': q(200), 'message': {'id': 'm1', 'model': 'claude-opus-5-6', 'role': 'assistant', 'usage': uso, 'content': [
                    {'type': 'tool_use', 'id': 't1', 'name': 'Edit', 'input': {'file_path': p + '/app/src/conto.js', 'old_string': 'a', 'new_string': 'b'}},
                    {'type': 'tool_use', 'id': 't2', 'name': 'mcp__claude-code-remote__set_session_title', 'input': {'title': '🧪 🟢 Main r1 · bottone'}}]}},
                {'type': 'user', 'timestamp': q(190), 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'content': 'ok'}]}},
                {'type': 'assistant', 'timestamp': q(100), 'message': {'id': 'm2', 'model': 'claude-opus-5-6', 'role': 'assistant', 'usage': uso, 'content': [{'type': 'text', 'text': FINALE}]}}]
        scrivi(reg, ''.join(json.dumps({**v, **base, 'uuid': f'u{i}', 'parentUuid': f'u{i-1}' if i else None}, ensure_ascii=False) + '\n' for i, v in enumerate(voci)))
        REG[l] = reg
    # il passaggio, come lo farà un progetto vero; di là un commit vuoto, così le due storie sono lunghe uguali
    rc, o, e = lancia([sys.executable, '-I', 'tools/passa-al-kit-unico.py'], 'unico', var=False, tempo=120)
    assert rc == 0, o + e
    print(o.strip())
    git('unico', 'commit', '-qm', 'due')
    git('copie', 'commit', '-q', '--allow-empty', '-m', 'due')
    for l in LATI:
        git(l, 'push', '-q')


FINALE = ('Ho fatto: il bottone adesso funziona. Ti mando la foto domani. Vuoi il colore blu o rosso? Poi il refactoring del '
          'deployment sul backend, commit abc1234 della PR.')
DOMANDA = """❓ DOMANDE
**DOMANDA**
- 📌 **Di cosa parliamo:** il tasto «Salva» nella pagina del conto; serve sapere adesso il colore, sennò la pagina resta ferma.
- 🤔 **Cosa cambia:** solo il colore del tasto.

**1** · Blu: si legge meglio ⭐
**2** · Rosso: si nota di più

✅ **Consiglio: 1**, perché si legge meglio.
"""
REG = {}


# ── fotografia di ciò che cambia ──
def pulisci(t, l):
    t = t.replace(casa(l), '<T>').replace(f'repos/{l}/', 'repos/<L>/').replace(re.sub(r'[^A-Za-z0-9]', '-', casa(l)), '<T>')
    t = re.sub(r'(<T>/\.kit-ynoy/(?:corrente|kit-[\w-]+)|\$HOME/\.kit-ynoy/corrente)/', '<T>/progetto/', t)
    t = re.sub(r'\d{4}-\d\d-\d\d[T ]\d\d:\d\d(:\d\d)?(\.\d+)?(Z|\+\d\d:\d\d)?|\d\d/\d\d( |/\d{4} )?\d\d:\d\d(:\d\d)?|\b\d\d:\d\d(:\d\d)?\b', '<ORA>', t)
    t = re.sub(r'\b\d{9,}\.\d+\b|\b(?=[0-9a-f]*\d)[0-9a-f]{7,64}\b', '<H>', t)
    t = re.sub(r'\b\d+[.,]\d+ ?(s|ms|secondi)\b|"(ms|secondi|pid|mtime|ino)": ?[\d.]+', '<MS>', t)
    t = re.sub(r' · kit-aggiorna \([^)]*\)[^·\n]*', '', t)                   # nel kit unico quel controllo non c'è: voluto
    return re.sub(r'(tmp|installa-kit-|prevolo-)[a-z0-9_]{8}\b', '<TMP>', t)


def foto(l):
    """{percorso: segno} dei file veri del progetto (con .git, senza gli oggetti) e della casa; a parte quelli del kit unico."""
    fuori, kit = {}, {}
    for cima, cart, nomi in os.walk(casa(l)):
        rel = os.path.relpath(cima, casa(l))
        cart[:] = [c for c in cart if not (rel.endswith('.git') and c in ('objects', 'hooks'))]
        for n in nomi:
            p = os.path.join(cima, n)
            if os.path.islink(p):
                continue
            r = os.path.relpath(p, casa(l))
            try:
                st = os.stat(p)
            except OSError:
                continue
            if r.startswith('.kit-ynoy/kit-'):
                kit[r.split('/', 2)[2]] = st.st_mtime_ns
            elif '__pycache__' not in r and not r.endswith(('/index', '.jsonl')) or r.endswith('riassunti.jsonl'):
                fuori[r] = (st.st_mtime_ns, st.st_size, p)
    return fuori, kit


def cambi(prima, dopo, l):
    out = {}
    for r in set(prima) | set(dopo):
        if prima.get(r, (0, 0))[:2] != dopo.get(r, (0, 0))[:2]:
            nome = re.sub(r'\d{6,}(-[0-9a-f]+)*', '<N>', pulisci(r, l))
            out[nome] = pulisci(leggi(dopo[r][2])[:200000], l) if r in dopo else '(tolto)'
    return {k: v for k, v in out.items() if not k.endswith(('/scorta-index', '-guardati', '/scorta-spinta', '/info/exclude', '/COMMIT_EDITMSG', '/FETCH_HEAD', '/ORIG_HEAD')) and '/logs/' not in k and '/refs/' not in k}


ESITI, KIT_SCRITTI, PRIMA = [], {}, {}


def passo(nome, chi, comandi, ingressi=None, dentro='', var=True, tempo=60):
    """Lo stesso passo nei due progetti, insieme; segna le differenze."""
    if O.solo and O.solo not in nome:
        return
    def uno(l):
        ing = (ingressi or {}).get(l, '')
        rc, o, e = lancia(comandi[l], l, os.path.join(prog(l), dentro), ing, var, tempo)
        return rc, pulisci(o, l), pulisci(e, l)
    with cf.ThreadPoolExecutor(2) as x:
        r = dict(zip(LATI, x.map(uno, LATI)))
    delta = {}
    for l in LATI:
        f, k = foto(l)
        delta[l] = cambi(PRIMA[l][0], f, l)
        for n in sorted(n for n in k if PRIMA[l][1].get(n) != k[n]):
            if '__pycache__' not in n:                     # i .pyc del kit stanno nella cartella di quel kit: innocui
                KIT_SCRITTI.setdefault(n, nome)
        PRIMA[l] = (f, k)
    d = []
    for i, cosa in enumerate(('codice', 'uscita', 'errori')):
        a, b = r['copie'][i], r['unico'][i]
        if a != b:
            d.append((cosa, a, b))
    for f in sorted(set(delta['copie']) | set(delta['unico'])):
        a, b = delta['copie'].get(f, '(non toccato)'), delta['unico'].get(f, '(non toccato)')
        if a != b:
            d.append((f'file {f}', a, b))
    ESITI.append((chi, nome, d, r))


def corto(a, b):
    if O.lungo or not (isinstance(a, str) and isinstance(b, str)):
        return f'      COPIE: {a}\n      UNICO: {b}'
    righe = [x[:330] for x in difflib.unified_diff(a.splitlines(), b.splitlines(), 'copie', 'unico', lineterm='', n=0)][2:9]
    return '\n'.join('      ' + x for x in righe)


# ── gli eventi ──
def tabella(l):
    """{(evento, matcher, hook, argomento): comando} di ciò che Claude Code lancerebbe: impostazioni del progetto più quelle dell'utente."""
    out = {}
    for p in (prog(l) + '/.claude/settings.json', casa(l) + '/.claude/settings.json'):
        for ev, gruppi in (json.loads(leggi(p) or '{}').get('hooks') or {}).items():
            for g in gruppi:
                for h in g['hooks']:
                    m = re.search(r'\.claude/hooks/([\w-]+)\.py"', h['command'])
                    if not m:
                        continue
                    coda = re.search(r'(?:"\$[fK]"|\.py") +([a-z][\w-]*)', h['command'])
                    out[(ev, g.get('matcher', ''), m.group(1), coda.group(1) if coda else '')] = h['command']
    return out


def strum(nome, **k):
    return {'tool_name': nome, 'tool_input': k, 'tool_response': {'stdout': 'ok', 'stderr': ''}}


def eventi(P):
    kit = P + '/.claude/hooks/lingua-check.py'
    pre = [strum('Bash', command=c) for c in (
        'ls -la', 'vietatissimo x', 'npx vitest run', 'git add -A && git commit -qm x && git push', 'python3 -I tools/registro.py misura')]
    pre += [strum('Write', file_path=P + '/docs/ALTRO.md', content='x'), strum('Edit', file_path=P + '/app/src/conto.js', old_string='a', new_string='b'),
            strum('Edit', file_path=kit, old_string='a', new_string='b'), strum('Write', file_path=P + '/docs/PREFERENZE-CLAUDE.md', content='x'),
            strum('Read', file_path=P + '/foto.png'), strum('SendUserFile', files=[P + '/foto.png']), strum('Workflow', script='x', name='giro'),
            strum('Agent', prompt='cerca una cosa', description='cerca', subagent_type='general-purpose', model='opus'),
            strum('mcp__claude-code-remote__set_session_title', title='bottone'), strum('mcp__claude-code-remote__create_session', title='bottone', initial_message='ciao'),
            strum('mcp__claude-code-remote__request_credential', name='X'), strum('Artifact', file_path='x.html')]
    return {'SessionStart': [{'source': s} for s in ('startup', 'compact', 'resume')],
            'UserPromptSubmit': [{'prompt': 'sistema il bottone'}, {'prompt': 'b1 2'}],
            'PreToolUse': pre,
            'PostToolUse': [strum('Bash', command='git commit -qm x'), strum('Edit', file_path=P + '/app/src/conto.js', old_string='a', new_string='b'),
                            strum('Edit', file_path=kit, old_string='a', new_string='b'), strum('Edit', file_path=P + '/tools/allineamenti.mjs', old_string='a', new_string='b'),
                            strum('Write', file_path=P + '/docs/lavori-in-corso/C1-bottone.md', content='x'), strum('mcp__claude-code-remote__set_session_title', title='x')],
            'Stop': [{'last_assistant_message': FINALE, 'stop_hook_active': False}, {'last_assistant_message': 'Fatto.', 'stop_hook_active': False}],
            'PreCompact': [{'trigger': 'auto'}], 'PostModelSwitch': [{'model': 'claude-opus-5-6', 'previous_model': 'claude-fable-5'}]}


def ingresso(l, ev, e):
    return json.dumps({'session_id': SID, 'transcript_path': REG[l], 'cwd': prog(l), 'hook_event_name': ev, **e})


def hook():
    tab = {l: tabella(l) for l in LATI}
    for k in sorted(set(tab['copie']) ^ set(tab['unico'])):
        if k[2] not in ('kit-aggiorna', 'kit-sentinella'):
            ESITI.append((k[2] + '.py', f'tabella {k}', [('riga', k in tab['copie'], k in tab['unico'])], None))
    ev_l = {l: eventi(prog(l)) for l in LATI}
    for ev in ('SessionStart', 'UserPromptSubmit', 'PreToolUse', 'PostToolUse', 'PreCompact', 'Stop', 'PostModelSwitch'):
        for i, e in enumerate(ev_l['copie'][ev]):
            cosa = e.get('source') or (ev in ('PreToolUse', 'PostToolUse') and e['tool_name']) or ''
            for k in [k for k in tab['copie'] if k[0] == ev and k in tab['unico'] and (not k[1] or re.fullmatch(k[1], cosa))]:
                passo(f'{ev} {k[2]} {k[3]} [{i} {cosa} {str(e.get("tool_input", e))[:90].replace(casa("copie"), "")}]', k[2] + '.py',
                      {l: tab[l][k] for l in LATI}, {l: ingresso(l, ev, ev_l[l][ev][i]) for l in LATI})


def hook_a_mano():
    """Senza CLAUDE_PROJECT_DIR e da una sottocartella, come li lancia una chat a mano col percorso del progetto."""
    argomenti = {'avvio-check': [[], ['--aspettano']], 'promesse': [['--aperte']], 'aperte': [['lista'], ['buchi']], 'spreco-token': [[], ['stato']],
                 'ponte-riassunto': [['ripresa', 'Main'], ['stato']], 'soglia-riassunto': [[], ['compact']], 'scorta': [['msg'], ['stop']], 'da-solo': [['stop'], ['prompt']]}
    for n in sorted(os.listdir(prog('unico') + '/.claude/hooks')):
        if n.endswith('.py'):
            for arg in argomenti.get(n[:-3], [[]]):
                passo(f'a mano {n} {" ".join(arg)}', n, {l: [sys.executable, '-I', '../../.claude/hooks/' + n, *arg] for l in LATI},
                      {l: ingresso(l, 'Stop', eventi(prog(l))['Stop'][0]) for l in LATI}, dentro='app/src', var=False)


def strumenti():
    py = lambda f, *a: [f, *a]
    tit = '🧪 🟢 Main r1 · bottone'
    S = [py('archivio-messaggi.py'), py('cerca-chat.py', 'bottone'), py('cerca-chat.py', '--riassunti'), py('cerca-regola.py', 'doppioni', 'orfani'), py('cerca-regola.py', 'cercatore'),
         py('controlli-rotti.py'), py('domanda.py', '{T}/domanda.txt', '--guarda'), py('domanda.py', '{T}/storta.txt', '--guarda'), py('domanda.py', '{T}/domanda.txt', '--titolo', tit),
         py('fine-turno.py', '--titolo', tit), py('gemello-token.py'), py('giri-fermi.py', '--senza-guasti'),
         py('installa-kit.py', '--serve'), py('installa-kit.py', '--prova'), py('lavoro.py', 'riga', 'C1', 'provato'), py('lavoro.py', 'punto', 'C1', 'a metà, poi la foto'),
         py('lavoro.py', 'salvato'), py('lavoro.py', 'firma', 'titolo'), py('lavoro.py', 'impronta'), py('numero-scheda.py', '--guarda'), py('numero-scheda.py'),
         py('pacco.py', 'fai', 'app/src/conto.js', 'docs/kit-progetto/VERSIONE', 'tools/pacco.py', '--uscita', '{T}/pacco'), py('pacco.py', 'fai', '.claude/skills', '--uscita', '{T}/pacco2'),
         py('prevolo.py', '--elenco'), py('prevolo.py', '{T}/bozza.txt'), py('pulisci-scorte.py'), py('pulizia-kit.py'),
         py('registro.py', 'misura', '--json'), py('registro.py', 'pagella'), py('registro.py', 'porta'), py('registro.py', 'bolletta'),
         py('richieste.py', 'mancano'), py('richieste.py', 'conto', '--intero'), py('richieste.py', 'verifica'), py('richieste.py', 'prossima'),
         py('riproponi.py', '--titolo', tit, '--guarda'), py('scarica-kit.py', '--versione'), py('scarica-kit.py', '--cambiati', '--cartella', '{T}/kit-nuovo'),
         py('scegli-giro.py', 'completo', '--minuti', '{T}/minuti.json'), py('scegli-giro.py', 'completo'), py('titolo.py', '🟢', 'bottone'),
         py('confronta-foto.py', '{T}/a.png', '{T}/b.png'), py('taglia-foto.py', '{T}/a.png', '{T}/tagli'), py('unisci-json.py', '{T}/o.json', '{T}/a.json', '{T}/b.json'),
         py('test-guardia.py', '--difese'), py('passa-al-kit-unico.py', '--prova'), py('tutte-le-prove.py', '--pulisci')]
    for l in LATI:
        scrivi(f'{casa(l)}/domanda.txt', DOMANDA)
        scrivi(f'{casa(l)}/storta.txt', 'DOMANDA — quale colore per il bottone?\nDimmi tu.\n')
        scrivi(f'{casa(l)}/bozza.txt', FINALE)
        scrivi(f'{casa(l)}/minuti.json', json.dumps({'blacksmith_totale': 3000, 'blacksmith': 100, 'github': 100, 'github_totale': 2000, 'riserva': 200, 'giorni': 5, 'usati': 100, 'totale': 2000}))
        for n, j in (('o', {'a': 1}), ('a', {'a': 1, 'b': 2}), ('b', {'a': 1, 'c': 3})):
            scrivi(f'{casa(l)}/{n}.json', json.dumps(j))
        lancia([sys.executable, '-c', 'from PIL import Image as I\nimport sys\nI.new("RGB",(300,2500),"red").save(sys.argv[1]);i=I.new("RGB",(300,2500),"red");i.paste("blue",(50,50,90,90));i.save(sys.argv[2])',
                f'{casa(l)}/a.png', f'{casa(l)}/b.png'], l)
        PRIMA[l] = foto(l)
    for dentro, su in (('', 'tools/'), ('app/src', '../../tools/')):
        dove = 'sotto' if dentro else 'radice'
        for f, *a in S:
            if dentro and a[:1] in (['riga'], ['punto'], ['--pulisci']):
                continue
            passo(f'{dove} {f} {" ".join(a)[:60]}', f, {l: [sys.executable, '-I', su + f, *[x.replace('{T}', casa(l)) for x in a]] for l in LATI}, dentro=dentro, var=False)
        passo(f'{dove} conta-minuti.py', 'conta-minuti.py', {l: [sys.executable, '-I', su.replace('tools/', '.claude/') + 'conta-minuti.py', '--json'] for l in LATI}, dentro=dentro, var=False)
        passo(f'{dove} allineamenti.mjs', 'allineamenti.mjs', {l: ['node', su + 'allineamenti.mjs'] for l in LATI}, dentro=dentro, var=False)


def kit_nuovo():
    """Esce un kit con un file cambiato ma lungo uguale: gli strumenti che lo caricano devono usare quello nuovo (non il .pyc di prima)."""
    g, copia = 'tools/gemello-token.py', f'{T}/kit2'
    vecchio, conto = "'claude-opus-5-6': (4.0, 20.0", [sys.executable, '-I', 'tools/registro.py', 'misura', '--json']
    subprocess.run(['git', 'clone', '-q', KIT, copia], check=True)
    for f in subprocess.run(['git', '-C', KIT, 'diff', '--name-only', 'HEAD'], capture_output=True, text=True).stdout.split():      # anche le correzioni non ancora salvate
        scrivi(f'{copia}/{f}', leggi(f'{KIT}/{f}'))
    nuovo = leggi(f'{KIT}/{g}').replace(vecchio, vecchio.replace('20.0', '90.0'))
    scrivi(f'{copia}/{g}', nuovo)
    subprocess.run([sys.executable, '-I', copia + '/casa/guscio/impacchetta.py', f'{T}/fonte', '--numero', '9001'], check=True, capture_output=True)
    for l in LATI:
        lancia(conto, l, var=False)                          # qui nasce il .pyc del kit di prima
    scrivi(prog('copie') + '/' + g, nuovo)
    scrivi(casa('unico') + '/.kit-ynoy/guardato', '0 0')
    lancia([sys.executable, '-I', casa('unico') + '/.kit-ynoy/guscio.py', 'UserPromptSubmit'], 'unico', ingresso='{}')
    PRIMA['unico'] = foto('unico')
    r = [re.search(r'spesa_chat_usd": ([\d.]+)', lancia(conto, l, var=False)[1]) for l in LATI]
    r = [x and x.group(1) for x in r]
    ESITI.append(('kit nuovo a chat aperta', 'kit nuovo, dopo: spesa coi prezzi nuovi', [('spesa', *r)] if r[0] != r[1] else [], None))


def controllo_rotto():
    """Un controllo del kit che Python non legge più: controlli-rotti.py deve dirlo anche col kit unico."""
    for p in (prog('copie'), casa('unico') + '/.kit-ynoy/corrente'):
        scrivi(p + '/.claude/hooks/uscite-corte.py', 'def (\n')
    PRIMA.update({l: foto(l) for l in LATI})
    passo('un controllo rotto', 'controlli-rotti.py', {l: [sys.executable, '-I', 'tools/controlli-rotti.py'] for l in LATI}, var=False)


def ricerche():
    """Le ricerche che le guide dicono di fare a mano: nel kit unico i collegamenti sono nascosti a git e non si seguono."""
    for c in ("grep -ril 'doppioni' docs/ .claude/ | sort", "rg -l doppioni .claude docs | sort", "git grep -l doppioni | sort", 'find .claude/hooks -name "*.py" -type f | sort | head -3',
              'git worktree add -q --detach ../albero HEAD && cd ../albero && python3 -I tools/lavoro.py impronta | tr -d "0-9a-f"; ls .claude/hooks | wc -l'):
        passo('ricerca ' + c[:60], 'ricerche a mano', {l: c for l in LATI}, var=False)


def main():
    a = time.time()
    print('Cartella:', T)
    prepara()
    for l in LATI:
        PRIMA[l] = foto(l)
    print(f'pronti in {time.time() - a:.0f} s')
    for f in (hook, strumenti, hook_a_mano, kit_nuovo, controllo_rotto, ricerche):
        f()
        print(f'{f.__name__}: {len(ESITI)} passi, {time.time() - a:.0f} s', flush=True)
    chi = {}
    for c, nome, d, r in ESITI:
        chi.setdefault(c, []).append((nome, d))
        if d:
            print(f'\nDIVERSO · {nome}')
            for cosa, x, y in d:
                print(f'   {cosa}:\n{corto(x, y)}')
    diversi = sorted(c for c, v in chi.items() if any(d for _, d in v))
    rossi = [c for c in diversi if c not in ATTESE]
    print('\nUGUALI', len(chi) - len(diversi), '·', ' '.join(sorted(c for c in chi if c not in diversi)))
    print('DIVERSI ATTESI', ' · '.join(f'{c} ({ATTESE[c]})' for c in diversi if c in ATTESE))
    print('DIVERSI', len(rossi), '·', ' '.join(rossi))
    print('SCRITTI NEL KIT', len(KIT_SCRITTI), '·', '; '.join(f'{k} ({v})' for k, v in KIT_SCRITTI.items())[:3000])
    scrivi(f'{T}/esiti.json', json.dumps(ESITI, ensure_ascii=False, indent=1))
    print(f'{time.time() - a:.0f} s · {T}')
    return 1 if rossi or KIT_SCRITTI else 0


if __name__ == '__main__':
    sys.exit(main())
