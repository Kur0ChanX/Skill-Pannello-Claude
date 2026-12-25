#!/usr/bin/env python3
"""La parte del kit unico che viaggia CON il kit (C26): la lancia `guscio.py`, mai a mano.

    attiva.py prova       il kit è intero? (sintassi, tabella, guardia) · uscita 1 = kit da non accendere
    attiva.py accendi     controlli, divieti e aiutanti nelle impostazioni dell'utente (~/.claude)
    attiva.py evento <evento> <primo|dopo> <nuovo|uguale>   nel progetto della chat: collegamenti ai file del kit

Un progetto è PRONTO quando ha `.claude/kit-unico.json` (salvato in git). Senza quel segnale non tocco niente: i
controlli dell'utente si fanno da parte e il progetto lavora con le sue copie, come prima. Tornare indietro = togliere
il segnale. In un progetto pronto i file del kit sono collegamenti a ~/.kit-ynoy/corrente, nascosti a git
(`.git/info/exclude`): percorsi uguali a sempre, niente da installare, niente da salvare."""
import hashlib, json, os, re, subprocess, sys, tempfile, time

KIT = os.path.dirname(os.path.abspath(__file__))
UTENTE = os.path.join(os.path.expanduser('~'), '.claude')
CASA = os.path.join(os.path.expanduser('~'), '.kit-ynoy')
COR = os.path.join(CASA, 'corrente')
SEGNALE = '.claude/kit-unico.json'
# le regole sono una COPIA vera, non un collegamento: Claude Code non carica da solo un file che sta fuori dal progetto
# (memory.md, «external import»: vuole un sì a mano). Il CLAUDE.md del progetto le importa con «@» come sempre
REGOLE = 'docs/kit-progetto/REGOLE.md'
# anche gli strumenti in JavaScript sono copie: Node segue il collegamento fino al file vero, da lì non trova le librerie del
# progetto, e `import.meta.url === argv[1]` diventa falso (allineamenti.mjs usciva «0» senza misurare niente, 26/12)
A_COPIA = re.compile(re.escape(REGOLE) + r'$|.*\.(mjs|cjs|js)$')
INIZIO, FINE = '# kit unico: inizio (lo scrive attiva.py)', '# kit unico: fine'
MIO = '.kit-ynoy/corrente/'


def leggi(p, senno=''):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read()
    except (OSError, ValueError):
        return senno


def scrivi(p, testo):
    if leggi(p, None) == testo:
        return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    t = f'{p}.{os.getpid()}.nuovo'
    with open(t, 'w', encoding='utf-8') as f:
        f.write(testo)
    os.replace(t, p)
    return True


def dati(nome):
    return json.loads(leggi(os.path.join(KIT, 'unico', nome)))


# ── prova ──
def prova():
    guai, elenco = [], dati('collegamenti.json')
    for c in elenco:
        p = os.path.join(KIT, c)
        if not os.path.exists(p):
            guai.append(f'manca {c}')
        elif c.endswith('.py'):
            try:
                compile(leggi(p), c, 'exec')
            except (SyntaxError, ValueError) as e:
                guai.append(f'{c}: {e}')
    for ev, gruppi in dati('impostazioni.json')['hooks'].items():
        for g in gruppi:
            for h in g['hooks']:
                for f in re.findall(re.escape(MIO) + r'([\w./-]+\.py)', h['command']):
                    if not os.path.isfile(os.path.join(KIT, f)):
                        guai.append(f'{ev}: manca {f}')
    if not guai:
        with tempfile.TemporaryDirectory() as finto:
            for comando, atteso in (('git push --force', True), ('ls', False)):
                r = subprocess.run([sys.executable, os.path.join(KIT, '.claude/hooks/guardia.py')], capture_output=True, text=True,
                                   timeout=20, env=dict(os.environ, CLAUDE_PROJECT_DIR=finto), cwd=finto,
                                   input=json.dumps({'hook_event_name': 'PreToolUse', 'tool_name': 'Bash',
                                                     'tool_input': {'command': comando}, 'cwd': finto}))
                if r.returncode or ('"deny"' in r.stdout) != atteso:
                    guai.append(f'la guardia sbaglia su «{comando}»')
    print('\n'.join(guai[:10]) or 'prova lampo: bene')
    return 1 if guai else 0


# ── accendi ──
def accendi():
    p = os.path.join(UTENTE, 'settings.json')
    prima = leggi(p) or '{}'
    ora, nuove = json.loads(prima), dati('impostazioni.json')
    ricordo = os.path.join(CASA, 'messe.json')
    messe = json.loads(leggi(ricordo) or '{}')
    # via i miei di ieri, poi i miei di oggi: ciò che non è mio non si tocca
    ganci = ora.setdefault('hooks', {})
    for ev in list(ganci):
        for g in ganci[ev]:
            g['hooks'] = [h for h in g.get('hooks', []) if MIO not in h.get('command', '')]
        ganci[ev] = [g for g in ganci[ev] if g['hooks']]
        if not ganci[ev]:
            del ganci[ev]
    for ev, gruppi in nuove['hooks'].items():
        ganci.setdefault(ev, []).extend(gruppi)
    deny = ora.setdefault('permissions', {}).setdefault('deny', [])
    deny[:] = [x for x in deny if x not in messe.get('deny', [])]
    mie = [x for x in nuove['deny'] if x not in deny]
    deny.extend(mie)
    altre = {}
    for k, v in nuove['altre'].items():
        if k not in ora or k in messe.get('altre', {}) and ora[k] == messe['altre'][k]:
            ora[k] = altre[k] = v
    for k, v in messe.get('altre', {}).items():
        if k not in nuove['altre'] and ora.get(k) == v:
            del ora[k]
    if ora != json.loads(prima):
        scrivi(p, json.dumps(ora, ensure_ascii=False, indent=1))
    # gli aiutanti si copiano qui: nel progetto, come collegamenti, Claude Code non li vede (provato il 25/12)
    da = os.path.join(KIT, '.claude/agents')
    aiutanti = sorted(os.listdir(da)) if os.path.isdir(da) else []
    miei = messe.get('aiutanti', [])
    aiutanti = [n for n in aiutanti if n in miei or leggi(os.path.join(UTENTE, 'agents', n), None) in (None, leggi(os.path.join(da, n)))]
    for n in aiutanti:                                   # uno dell'utente con lo stesso nome resta il suo
        scrivi(os.path.join(UTENTE, 'agents', n), leggi(os.path.join(da, n)))
    for n in set(miei) - set(aiutanti):
        if os.path.exists(os.path.join(UTENTE, 'agents', n)):
            os.unlink(os.path.join(UTENTE, 'agents', n))
    scrivi(ricordo, json.dumps({'deny': mie, 'altre': altre, 'aiutanti': aiutanti}, ensure_ascii=False))
    # anche il guscio si aggiorna col kit: la copia salvata nei progetti può restare quella del primo giorno
    if leggi(os.path.join(KIT, 'unico/guscio.py')):
        scrivi(os.path.join(CASA, 'guscio.py'), leggi(os.path.join(KIT, 'unico/guscio.py')))
    return 0


# ── progetto ──
def git(progetto, *a):
    r = subprocess.run(['git', '-C', progetto, *a], capture_output=True, text=True, timeout=10)
    return r.stdout.strip() if r.returncode == 0 else ''


def mio(p):
    """Un collegamento del kit, anche se l'ha messo un'altra casa (altro utente, cartella copiata): si riconosce dal
    percorso, sennò git lo vedrebbe come un file del progetto."""
    return os.path.islink(p) and '/' + MIO in os.readlink(p)


def salvate(progetto, elenco):
    """Le copie che il progetto ha salvato in git: sono sue."""
    return set(git(progetto, 'ls-files', '--', *[c for c in elenco if A_COPIA.match(c)]).split('\n'))


def toccato(p):
    """I file del kit hanno la data a zero: una data vera vuol dire che qualcuno lo ha cambiato."""
    try:
        return os.stat(p).st_mtime > 1
    except OSError:
        return False


def cambiati(progetto, messi):
    """File del kit cambiati in questa chat (non ancora detti): la modifica non finisce in git e sparisce al kit dopo."""
    impronte = dict(reversed(r.split('  ')[1:]) for r in leggi(os.path.join(KIT, 'docs/kit-progetto/INSTALLATO.txt')).splitlines())
    ricordo = os.path.join(CASA, 'cambiati.json')
    detti = json.loads(leggi(ricordo) or '{}')
    ora = {}
    for c in messi:
        p = os.path.join(progetto if A_COPIA.match(c) else COR, c)
        if c in impronte and toccato(p):
            with open(p, 'rb') as f:
                h = hashlib.sha256(f.read()).hexdigest()[:16]
            if h != impronte[c]:
                ora[p] = h
    nuovi = [os.path.relpath(p, progetto if p.startswith(progetto + os.sep) else COR) for p, h in ora.items() if p not in detti]
    if nuovi:
        scrivi(ricordo, json.dumps({**detti, **ora}))
    return nuovi


def collega(progetto, nuovo=False):
    """→ (percorsi che il progetto tiene per conto suo, percorsi del kit). Con lo stesso nome vince il file del progetto."""
    esclusi = git(progetto, 'rev-parse', '--git-path', 'info/exclude')
    if not esclusi:
        return [], []
    esclusi = os.path.join(progetto, esclusi)
    elenco, suoi, messi = dati('collegamenti.json'), [], []
    testo = leggi(esclusi)
    blocco = re.compile(re.escape(INIZIO) + r'\n(.*?)' + re.escape(FINE) + r'\n?', re.S)
    vecchi = [x[1:] for x in (blocco.search(testo).group(1).split('\n') if blocco.search(testo) else []) if x.startswith('/')]
    sue = salvate(progetto, set(elenco) | set(vecchi))
    copia_mia = lambda c: bool(A_COPIA.match(c)) and c in vecchi and c not in sue
    # prima li nascondo a git, poi li creo: un salvataggio che parte in mezzo non li vede mai
    for c in elenco:
        p = os.path.join(progetto, c)
        (messi if mio(p) or not os.path.lexists(p) or copia_mia(c) else suoi).append(c)
    blocco_nuovo = INIZIO + '\n' + ''.join(f'/{c}\n' for c in messi) + '__pycache__/\n' + FINE + '\n'
    resto = blocco.sub('', testo)
    scrivi(esclusi, resto + ('' if not resto or resto.endswith('\n') else '\n') + blocco_nuovo)
    for c in vecchi:
        p = os.path.join(progetto, c)
        if c not in messi and (mio(p) or copia_mia(c) and os.path.isfile(p)):
            os.unlink(p)
    for c in messi:
        p, meta = os.path.join(progetto, c), os.path.join(COR, c)
        if A_COPIA.match(c):
            if (nuovo or not toccato(p)) and scrivi(p, leggi(meta)):
                os.utime(p, (0, 0))
            continue
        if mio(p) and os.readlink(p) == meta:
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        t = f'{p}.{os.getpid()}.nuovo'
        os.symlink(meta, t)
        os.replace(t, p)
    return suoi, messi


def aggiorna_veri(progetto, file):
    """I file che servono ai lavori automatici su GitHub (lì il kit unico non c'è) restano veri: li tengo pari al kit, solo
    se nessuno ci sta lavorando sopra."""
    fatti = []
    for c in file:
        p, nuovo = os.path.join(progetto, c), leggi(os.path.join(KIT, c), None)
        if nuovo is not None and leggi(p) != nuovo and not git(progetto, 'status', '--porcelain', '--', c):
            scrivi(p, nuovo)
            fatti.append(c)
    return fatti


def scollega(progetto):
    """Il segnale non c'è (più): via i miei collegamenti, il progetto torna com'era in git."""
    esclusi = git(progetto, 'rev-parse', '--git-path', 'info/exclude')
    testo = leggi(os.path.join(progetto, esclusi)) if esclusi else ''
    if INIZIO not in testo:
        return
    a, b = testo.split(INIZIO, 1)
    dentro, dopo = b.split(FINE, 1)
    messi = [c[1:] for c in dentro.split('\n') if c.startswith('/')]
    sue = salvate(progetto, messi)
    for c in messi:
        p = os.path.join(progetto, c)
        if mio(p) or A_COPIA.match(c) and c not in sue and os.path.isfile(p):
            os.unlink(p)
    scrivi(os.path.join(progetto, esclusi), a + dopo.lstrip('\n'))


def primo_avvio(ingresso):
    """Prima volta in questa chat (guscio del progetto): Claude Code non aveva ancora i controlli d'avvio: li lancio io."""
    try:
        origine = json.loads(ingresso or '{}').get('source', 'startup')
    except ValueError:
        origine = 'startup'
    # tutti insieme, come fa Claude Code: in fila, in un progetto grande, supererebbero il tempo del guscio e si perderebbe tutto
    fuori, partiti, inizio = [], [], time.time()
    for g in dati('impostazioni.json')['hooks'].get('SessionStart', []):
        if g.get('matcher') and not re.fullmatch(g['matcher'], origine):
            continue
        for h in g['hooks']:
            dentro, uscita = tempfile.TemporaryFile('w+'), tempfile.TemporaryFile('w+', errors='replace')
            dentro.write(ingresso)
            dentro.seek(0)
            partiti.append((h, uscita, subprocess.Popen(h['command'], shell=True, stdin=dentro, stdout=uscita, stderr=subprocess.DEVNULL)))
    for h, uscita, p in partiti:
        try:
            p.wait(max(0.1, inizio + min(h.get('timeout', 20), 40) - time.time()))
        except subprocess.TimeoutExpired:
            p.kill()
            fuori.append('⚠️ Un controllo d\'avvio non ha finito in tempo: ' + h['command'][-60:])
            continue
        uscita.seek(0)
        testo = uscita.read().strip()
        if testo.startswith('{'):
            try:
                testo = json.loads(testo).get('hookSpecificOutput', {}).get('additionalContext', '')
            except ValueError:
                pass
        if testo:
            fuori.append(testo)
    return fuori


def evento(ev, primo, nuovo):
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    if not os.path.isfile(os.path.join(progetto, SEGNALE)):
        scollega(progetto)
        # chat con più progetti: i controlli di un progetto lì non partono (tranne la guardia), ma i suoi file sì
        try:
            sotto = sorted(d.path for d in os.scandir(progetto) if d.is_dir() and os.path.isfile(os.path.join(d.path, SEGNALE)))
        except OSError:
            sotto = []
        for p in sotto:
            collega(p)
        if sotto and ev == 'SessionStart':
            print('Chat con più progetti col kit unico: qui è accesa solo la guardia. Prima di lavorare in uno leggi le sue regole: '
                  + ', '.join(os.path.join(os.path.basename(p), REGOLE) for p in sotto))
        return 0
    regole = os.path.join(progetto, REGOLE)
    cerano = os.path.exists(regole)
    suoi, messi = collega(progetto, nuovo == 'nuovo')
    dire = []
    mie = cambiati(progetto, messi)
    if mie:
        dire.append(f'Hai cambiato {len(mie)} file del kit ({", ".join(mie[:5])}): non finisce in git e al prossimo kit sparisce. Solo per questo '
                    'progetto → fanne un file suo: `cp --remove-destination "$(readlink -f FILE)" FILE` se è un collegamento, poi `git add -f FILE`. '
                    'Per tutti → proposta per il kit (skill chat-parallela).')
    if ev == 'SessionStart':
        notte = json.loads(leggi(os.path.join(progetto, SEGNALE)) or '{}').get('restano', [])
        nuovi = aggiorna_veri(progetto, [c for c in suoi if c in notte])
        suoi = [c for c in suoi if c not in notte]
        if nuovi:
            dire.append(f'Ho messo alla versione del kit {len(nuovi)} file veri del progetto (li usano i lavori automatici su GitHub): '
                        f'{", ".join(nuovi)}. Salvali col prossimo commit.')
    if not cerano:
        dire.append('I file del kit sono comparsi adesso: leggi subito docs/kit-progetto/REGOLE.md (sono le regole di lavoro).')
    if suoi and ev == 'SessionStart':
        dire.append(f'Il progetto ha {len(suoi)} file suoi al posto di quelli del kit (vincono loro, non si aggiornano): '
                    + ', '.join(suoi[:5]) + (' …' if len(suoi) > 5 else ''))
    if primo == 'primo' and ev == 'SessionStart':
        dire += primo_avvio(sys.stdin.read())
    print('\n'.join(dire))
    return 0


if __name__ == '__main__':
    cosa = sys.argv[1] if len(sys.argv) > 1 else ''
    sys.exit(prova() if cosa == 'prova' else accendi() if cosa == 'accendi' else evento(*sys.argv[2:5]) if cosa == 'evento' else 2)
